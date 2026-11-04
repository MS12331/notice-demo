# -*- coding: utf-8 -*-
"""
app.py — 本地 Web 服务（零依赖，Python 标准库）
================================================

用法：python app.py [端口]     # 默认 8000
然后浏览器打开 http://localhost:8000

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
            self._send(200, (WEB_DIR / "index.html").read_bytes(),
                       "text/html; charset=utf-8")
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


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"校园通知行动项系统已启动: http://localhost:{port}")
    print("按 Ctrl+C 停止")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")


if __name__ == "__main__":
    main()
