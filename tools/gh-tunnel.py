# -*- coding: utf-8 -*-
"""
gh-tunnel.py — 本机 HTTPS 隧道助手（应急用）
=============================================

背景：校园网/某些运营商下，github.com 的 DNS 会返回一个连不通的 IP
（如 20.205.243.166），而 GitHub 其他 IP（如 140.82.113.3）是通的。
改 hosts 需要管理员权限，这个脚本用「本地代理 + 固定出口 IP」绕过，
不需要任何系统权限。

用法：
    python tools/gh-tunnel.py            # 启动，占用 127.0.0.1:8899
    # 另开终端执行 git 操作时指定代理：
    git -c http.proxy=http://127.0.0.1:8899 fetch origin
    git -c http.proxy=http://127.0.0.1:8899 push

注意：这只是应急通道，网络上能正常访问 GitHub 时不要用它。
"""

import select
import socket
import sys
import threading

LISTEN = ("127.0.0.1", 8899)

# 把不通的域名映射到能通的 IP（GitHub 美国节点，实测可用）
TARGETS = {
    "github.com": "140.82.113.3",
    "codeload.github.com": "140.82.113.3",
    "api.github.com": "140.82.113.6",
    "gist.github.com": "140.82.113.3",
}
FALLBACK_PORT = 443


def pipe(a, b):
    """双向转发字节流，直到任一端关闭"""
    try:
        while True:
            r, _, _ = select.select([a, b], [], [], 120)
            if not r:
                break
            for s in r:
                data = s.recv(65536)
                if not data:
                    return
                (b if s is a else a).sendall(data)
    except Exception:
        pass


def handle(conn):
    upstream = None
    try:
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = conn.recv(4096)
            if not chunk:
                return
            buf += chunk

        first = buf.split(b"\r\n")[0].decode("latin-1")
        parts = first.split()
        if len(parts) < 2 or parts[0].upper() != "CONNECT":
            conn.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n")
            return

        host = parts[1].split(":")[0]
        ip = TARGETS.get(host, host)
        print(f"  → {host} 走 {ip}", flush=True)

        upstream = socket.create_connection((ip, FALLBACK_PORT), timeout=20)
        conn.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        pipe(conn, upstream)
    except Exception as exc:
        print(f"  ! 连接失败: {exc}", flush=True)
    finally:
        for s in (conn, upstream):
            try:
                s and s.close()
            except Exception:
                pass


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(LISTEN)
    srv.listen(32)
    print(f"隧道已启动: http://{LISTEN[0]}:{LISTEN[1]}")
    print("用法示例: git -c http.proxy=http://127.0.0.1:8899 fetch origin")
    print("按 Ctrl+C 停止")
    try:
        while True:
            conn, _ = srv.accept()
            threading.Thread(target=handle, args=(conn,), daemon=True).start()
    except KeyboardInterrupt:
        print("\n已停止")


if __name__ == "__main__":
    main()
