# -*- coding: utf-8 -*-
"""
app.py — Web 服务（零依赖，Python 标准库）
================================================

用法：python app.py [端口]     # 默认 8000
然后浏览器打开 http://localhost:8000

部署：平台注入 PORT 环境变量时自动绑定 0.0.0.0 并监听该端口（公网部署要求）。

职责（系统整合的最小闭环）：
  GET  /              → 前端页面 web/index.html
  GET  /api/samples   → 内置的三份示例通知
  GET  /api/history   → 数据库里的全部历史记录（含冲突）
  POST /api/extract   → 解析通知 → 入库 → 从数据库读回返回

数据链路：页面 → /api/extract → extractor 抽取 → db 六表入库
         → SQL 读回 + 纯 SQL 冲突检测 → 页面渲染。
解析结果持久化在 notice.db（SQLite），重启不丢。

不引入 FastAPI/Flask，答辩现场任何装了 Python 的电脑都能跑。
"""

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from extractor import extract_action_item
from db import get_conn, init_db, save_items, load_items, detect_conflicts_sql

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(__file__).resolve().parent
WEB_DIR = BASE / "web"
NOTICE_DIR = BASE / "notices"


class Handler(BaseHTTPRequestHandler):

    # ---------- 工具 ----------

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        # 允许预览面板/其他本地页面跨域调用本接口
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def _send_json(self, code, obj):
        self._send(code, json.dumps(obj, ensure_ascii=False))

    # ---------- 路由 ----------

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            page = WEB_DIR / "index.html"
            # 页面可能被改名/误删：给明确错误，而不是抛 FileNotFoundError 堆栈
            if not page.is_file():
                self._send_json(500, {"error": "前端页面 web/index.html 缺失，请恢复该文件"})
                return
            self._send(200, page.read_bytes(), "text/html; charset=utf-8")
        elif path == "/api/samples":
            notices = [
                {"name": p.name, "text": p.read_text(encoding="utf-8")}
                for p in sorted(NOTICE_DIR.glob("*.txt"))
            ]
            self._send_json(200, {"notices": notices})
        elif path == "/api/history":
            conn = get_conn()
            try:
                init_db(conn)
                items = load_items(conn)
                conflicts = detect_conflicts_sql(conn)
            finally:
                conn.close()
            self._send_json(200, {"items": items, "conflicts": conflicts})
        else:
            self._send_json(404, {"error": "not found"})

    def do_POST(self):
        if urlparse(self.path).path != "/api/extract":
            self._send_json(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            notices = payload["notices"]
            if not isinstance(notices, list) or not notices:
                raise ValueError
        except Exception:
            self._send_json(400, {"error": "请求格式：{notices: [{name, text}...]}"})
            return

        items = [
            extract_action_item(n["text"], source_file=n.get("name", ""))
            for n in notices
        ]

        # 入库 → 从数据库读回 → 纯 SQL 冲突检测（页面数据以数据库为准）
        conn = get_conn()
        try:
            init_db(conn)
            ids = save_items(conn, notices, items)
            loaded = load_items(conn, ids)
            conflicts = detect_conflicts_sql(conn, ids)
        finally:
            conn.close()
        self._send_json(200, {"items": loaded, "conflicts": conflicts,
                              "db_notice_ids": ids})

    def log_message(self, *args):
        pass  # 安静模式，不刷屏


# ---------- 启动兜底（路径与端口异常处理） ----------

# 端口被占用时的候选端口：先试用户指定的，再依次试这些
FALLBACK_PORTS = (8321, 8322, 8323)


def create_server(preferred_port=8000, host="127.0.0.1", fallback_ports=FALLBACK_PORTS):
    """创建服务，端口被占用时自动换下一个。

    返回 (server, port)；所有候选端口都被占用时返回 (None, None)。
    捕获 OSError（端口占用的实际异常类型），这是学习路线的练习要求。
    部署时传 fallback_ports=()，只用平台注入的 PORT，避免换到未暴露的端口。
    """
    for port in (preferred_port,) + tuple(
            p for p in fallback_ports if p != preferred_port):
        try:
            server = ThreadingHTTPServer((host, port), Handler)
            # 用实际绑定端口：port=0 时由系统分配，返回值才是真端口
            return server, server.server_address[1]
        except OSError:
            print(f"端口 {port} 已被占用，尝试下一个…")
    return None, None


def check_page():
    """检查前端页面是否就位，缺失时返回 False（不抛异常）。"""
    return (WEB_DIR / "index.html").is_file()


def main():
    # 启动前先检查页面文件：缺失给人话，不让它带着坏状态启动
    if not check_page():
        print(f"错误：找不到前端页面 {WEB_DIR / 'index.html'}")
        print("请把 web 文件夹放回项目目录（可能是改名或误删了），再重新运行。")
        return

    # 部署平台（如 WorkBuddy Sites）注入 PORT 并要求绑定 0.0.0.0 才能外网访问
    deploy_port = os.environ.get("PORT")
    if deploy_port:
        host = "0.0.0.0"
        preferred = int(deploy_port)
        fallbacks = ()  # 平台只暴露 PORT 一个端口，不能换到别的
    else:
        host = "127.0.0.1"
        preferred = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
        fallbacks = FALLBACK_PORTS

    server, port = create_server(preferred, host, fallbacks)
    if server is None:
        print(f"错误：端口 {preferred} 及备选端口 {list(fallbacks)} 都被占用。")
        print("请关掉占用端口的程序，或换个端口：python app.py 9000")
        return

    print(f"校园通知行动项系统已启动: http://{host}:{port}")
    print("按 Ctrl+C 停止")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
