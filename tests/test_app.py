# -*- coding: utf-8 -*-
"""tests/test_app.py — HTTP 接口测试（app.py）

在随机端口起真实线程服务，覆盖所有路由：
  GET / 与缺页面、GET /api/samples、GET /api/history、
  POST /api/extract 正常与坏格式、404、OPTIONS 跨域，
  以及 create_server 的端口兜底。

用临时目录隔离 db / 页面 / 样例，不碰正式 notice.db。
"""

import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import db as db_mod
import app as app_mod


class AppTestCase(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)

        # 隔离数据：临时 db + 临时页面 + 临时样例
        self.db_path = root / "test.db"
        self.web_dir = root / "web"
        self.web_dir.mkdir()
        (self.web_dir / "index.html").write_text("<html>TEST PAGE</html>", encoding="utf-8")
        self.notice_dir = root / "notices"
        self.notice_dir.mkdir()
        (self.notice_dir / "s1.txt").write_text(
            "关于A赛的通知\n参赛团队须于2026年11月15日17:00前提交报名表。", encoding="utf-8")

        self.patches = [
            mock.patch.object(db_mod, "DB_PATH", self.db_path),
            mock.patch.object(app_mod, "WEB_DIR", self.web_dir),
            mock.patch.object(app_mod, "NOTICE_DIR", self.notice_dir),
        ]
        for p in self.patches:
            p.start()
            self.addCleanup(p.stop)

        # 端口 0 = 让系统分配空闲端口，避免和别的服务冲突
        self.server, port = app_mod.create_server(0)
        self.assertIsNotNone(self.server, "测试服务启动失败")
        self.port = self.server.server_address[1]
        self.base = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self._shutdown)

    def _shutdown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        self.tmp.cleanup()

    def _get(self, path):
        with urllib.request.urlopen(self.base + path, timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def _post(self, path, obj):
        data = json.dumps(obj).encode("utf-8")
        req = urllib.request.Request(
            self.base + path, data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    def test_get_root_returns_page(self):
        status, body = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("TEST PAGE", body)

    def test_get_root_missing_page_returns_500(self):
        # 移走页面文件，模拟 web 文件夹被改名
        (self.web_dir / "index.html").unlink()
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/")
        self.assertEqual(ctx.exception.code, 500)
        body = json.loads(ctx.exception.read().decode("utf-8"))
        self.assertIn("缺失", body["error"])

    def test_get_samples(self):
        status, body = self._get("/api/samples")
        self.assertEqual(status, 200)
        notices = json.loads(body)["notices"]
        self.assertEqual(len(notices), 1)
        self.assertEqual(notices[0]["name"], "s1.txt")

    def test_get_history_empty(self):
        status, body = self._get("/api/history")
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(data["items"], [])
        self.assertEqual(data["conflicts"], [])

    def test_post_extract_ok(self):
        status, data = self._post("/api/extract", {
            "notices": [{"name": "t.txt", "text": "参赛团队须于2026年11月15日17:00前提交报名表。"}]
        })
        self.assertEqual(status, 200)
        self.assertEqual(len(data["items"]), 1)
        self.assertEqual(data["items"][0]["deadline"]["value"], "2026-11-15 17:00")
        self.assertEqual(len(data["db_notice_ids"]), 1)
        # 再查 history 应能读回刚入库的数据
        _, hist = self._get("/api/history")
        self.assertEqual(len(json.loads(hist)["items"]), 1)

    def test_post_extract_bad_format(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._post("/api/extract", {"wrong": "shape"})
        self.assertEqual(ctx.exception.code, 400)

    def test_post_extract_empty_notices(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._post("/api/extract", {"notices": []})
        self.assertEqual(ctx.exception.code, 400)

    def test_404_unknown_route(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/api/nope")
        self.assertEqual(ctx.exception.code, 404)

    def test_options_cors(self):
        req = urllib.request.Request(self.base + "/api/extract", method="OPTIONS")
        with urllib.request.urlopen(req, timeout=5) as r:
            self.assertEqual(r.status, 204)
            self.assertEqual(r.headers.get("Access-Control-Allow-Origin"), "*")

    def test_check_page(self):
        self.assertTrue(app_mod.check_page())
        (self.web_dir / "index.html").unlink()
        self.assertFalse(app_mod.check_page())

    def test_create_server_fallback_on_busy_port(self):
        # 先用一个空闲端口占住，再让 create_server 从它开始——应自动换到备选端口
        import socket
        probe = socket.socket()
        probe.bind(("127.0.0.1", 0))
        busy_port = probe.getsockname()[1]
        probe.listen(1)  # 占住，不 accept，确保后续绑定会失败
        try:
            server, port = app_mod.create_server(busy_port)
            self.assertIsNotNone(server)
            self.assertNotEqual(port, busy_port)  # 确实换了端口
            self.assertIn(port, app_mod.FALLBACK_PORTS)
            server.server_close()
        finally:
            probe.close()


if __name__ == "__main__":
    unittest.main()
