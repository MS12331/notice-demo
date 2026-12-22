# -*- coding: utf-8 -*-
"""tests/test_db.py — 持久层测试（db.py）

覆盖六表链路：建库 → 保存 → 回读一致 → 去重 → 级联删除 →
纯 SQL 冲突检测 → status / prepared 标记。

运行：python -m unittest discover tests -v
每个测试用临时 db 文件，不碰正式的 notice.db。
"""

import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db import get_conn, init_db, save_items, load_items, detect_conflicts_sql
from extractor import extract_action_item

TABLES = ("notice", "action_item", "material", "prerequisite", "evidence", "conflict")


class DbTestCase(unittest.TestCase):
    """公共夹具：临时目录 + 临时 db，测试后清理。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test.db"
        self.conn = get_conn(self.db_path)
        init_db(self.conn)

    def tearDown(self):
        self.conn.close()
        self.tmp.cleanup()

    def _make_notice(self):
        """构造一份带任务/材料/截止/入口的通知与抽取结果。"""
        text = (
            "关于三创赛校内选拔赛的通知\n"
            "面向全体本科生。\n"
            "参赛团队须于2026年11月15日17:00前提交《项目计划书》。\n"
            "须经指导教师签字同意。\n"
            "办公地点：教三楼812室。"
        )
        n = {"name": "t.txt", "text": text}
        it = extract_action_item(text, "t.txt")
        return n, it

    def test_init_db_creates_all_tables(self):
        for t in TABLES:
            row = self.conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (t,)
            ).fetchone()
            self.assertIsNotNone(row, f"表 {t} 未创建")

    def test_save_and_load_roundtrip(self):
        n, it = self._make_notice()
        ids = save_items(self.conn, [n], [it])
        self.assertEqual(len(ids), 1)
        loaded = load_items(self.conn, ids)
        self.assertEqual(len(loaded), 1)
        item = loaded[0]
        self.assertEqual(item["title"], it["title"])
        self.assertEqual(item["deadline"]["value"], "2026-11-15 17:00")
        self.assertTrue(item["tasks"])
        self.assertTrue(item["materials"])
        self.assertEqual(item["audience"][0]["value"], it["audience"][0]["value"])
        self.assertTrue(item["entry_points"])

    def test_evidence_span_matches_quote(self):
        n, it = self._make_notice()
        ids = save_items(self.conn, [n], [it])
        item = load_items(self.conn, ids)[0]
        evs = item["deadline"]["evidences"]
        self.assertTrue(evs)
        for ev in evs:
            self.assertEqual(item["raw_text"][ev["span_start"]:ev["span_end"]], ev["quote"])

    def test_every_field_value_has_evidence(self):
        """每条抽取结果都带原文依据，且 span 切片与 quote 一致。"""
        text = (
            "关于报送材料的通知\n"
            "面向全体本科生。\n"
            "请于2026年12月28日17:00前提交《项目计划书》和《申报表》。\n"
            "须经指导教师签字同意，方可提交。\n"
            "办公地点：教三楼812室。"
        )
        n = {"name": "t.txt", "text": text}
        it = extract_action_item(text, "t.txt")
        ids = save_items(self.conn, [n], [it])
        item = load_items(self.conn, ids)[0]
        fields = [("audience", item["audience"]), ("tasks", item["tasks"]),
                  ("materials", item["materials"]),
                  ("prerequisites", item["prerequisites"]),
                  ("entry_points", item["entry_points"])]
        for name, vals in fields:
            self.assertTrue(vals, f"{name} 未抽出")
            for v in vals:
                self.assertTrue(v["evidences"], f"{name} 的「{v['value']}」缺原文依据")
                for ev in v["evidences"]:
                    self.assertEqual(text[ev["span_start"]:ev["span_end"]], ev["quote"])
        self.assertTrue(item["deadline"]["evidences"])

    def test_dedup_no_growth(self):
        n, it = self._make_notice()
        save_items(self.conn, [n], [it])
        save_items(self.conn, [n], [it])  # 再导一次
        self.assertEqual(self.conn.execute("SELECT COUNT(*) c FROM notice").fetchone()["c"], 1)

    def test_cascade_delete(self):
        n, it = self._make_notice()
        ids = save_items(self.conn, [n], [it])
        nid = ids[0]
        for t in ("action_item", "material", "prerequisite", "evidence"):
            self.assertGreater(self.conn.execute(f"SELECT COUNT(*) c FROM {t}").fetchone()["c"], 0)
        self.conn.execute("DELETE FROM notice WHERE id=?", (nid,))
        self.conn.commit()
        for t in ("action_item", "material", "prerequisite", "evidence"):
            self.assertEqual(self.conn.execute(f"SELECT COUNT(*) c FROM {t}").fetchone()["c"], 0,
                             f"{t} 未级联删除")

    def test_conflict_same_day_cross_notice(self):
        t1 = "关于A赛的通知\n请于2026年11月15日17:00前提交报名表。"
        t2 = "关于B赛的通知\n请于2026年11月15日前提交作品。"
        notices = [{"name": "a.txt", "text": t1}, {"name": "b.txt", "text": t2}]
        items = [extract_action_item(n["text"], n["name"]) for n in notices]
        ids = save_items(self.conn, notices, items)
        conflicts = detect_conflicts_sql(self.conn, ids)
        self.assertTrue(any(c["type"] == "同日截止" for c in conflicts))
        # conflict 表登记了同日截止的两两组合
        self.assertGreater(self.conn.execute("SELECT COUNT(*) c FROM conflict").fetchone()["c"], 0)

    def test_conflict_none_for_single_notice(self):
        t1 = "关于A赛的通知\n请于2026年11月15日17:00前提交报名表。"
        n = {"name": "a.txt", "text": t1}
        it = extract_action_item(t1, "a.txt")
        ids = save_items(self.conn, [n], [it])
        conflicts = detect_conflicts_sql(self.conn, ids)
        self.assertEqual(conflicts, [])  # 单份通知不算跨通知冲突

    def test_status_and_prepared_flags(self):
        n, it = self._make_notice()
        save_items(self.conn, [n], [it])
        item_id = self.conn.execute("SELECT id FROM action_item LIMIT 1").fetchone()["id"]
        self.conn.execute("UPDATE action_item SET status='已完成' WHERE id=?", (item_id,))
        self.conn.execute("UPDATE material SET prepared=1 WHERE action_item_id=?", (item_id,))
        self.conn.commit()
        self.assertEqual(self.conn.execute(
            "SELECT status FROM action_item WHERE id=?", (item_id,)).fetchone()["status"], "已完成")
        self.assertEqual(self.conn.execute(
            "SELECT prepared FROM material WHERE action_item_id=?", (item_id,)).fetchone()["prepared"], 1)


if __name__ == "__main__":
    unittest.main()
