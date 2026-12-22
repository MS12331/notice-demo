# -*- coding: utf-8 -*-
"""tests/test_extractor.py — 抽取器的第一批测试

运行：
    python -m unittest discover tests -v
全绿就说明你的改动没有破坏已有能力。
"""

import unittest

from extractor import extract_action_item


class TestDeadline(unittest.TestCase):
    """截止时间：带时刻要用原文时刻，不带时刻默认当天 23:59"""

    def test_with_time(self):
        r = extract_action_item("请于2026年11月15日17:00前提交材料。", "t.txt")
        self.assertEqual(r["deadline"]["value"], "2026-11-15 17:00")

    def test_without_time(self):
        r = extract_action_item("请于2026年11月15日前提交材料。", "t.txt")
        self.assertEqual(r["deadline"]["value"], "2026-11-15 23:59")

    def test_no_deadline(self):
        r = extract_action_item("本通知仅供参考，无需办理。", "t.txt")
        self.assertIsNone(r["deadline"])


class TestEvidence(unittest.TestCase):
    """原文依据：span 区间切出来的文字，必须和 quote 完全一致"""

    def test_span_matches_quote(self):
        text = "面向全体本科生，请于2026年11月15日17:00前提交《项目计划书》。"
        r = extract_action_item(text, "t.txt")
        ev = r["deadline"]["evidences"][0]
        self.assertEqual(text[ev["span_start"]:ev["span_end"]], ev["quote"])

    def test_evidence_not_empty(self):
        r = extract_action_item("请于2026年11月15日17:00前提交材料。", "t.txt")
        self.assertTrue(r["deadline"]["evidences"])


class TestStructure(unittest.TestCase):
    """结构：七个字段一个都不能少（哪怕为空也要是空列表）"""

    def test_all_keys_present(self):
        r = extract_action_item("随便一段话。", "t.txt")
        for key in ("source_file", "title", "audience", "tasks", "materials",
                    "deadline", "prerequisites", "entry_points"):
            self.assertIn(key, r)


class TestMaterials(unittest.TestCase):
    """材料抽取：后缀词典 + 向左扩展修饰词"""

    def test_extract_material(self):
        r = extract_action_item("提交《项目计划书》电子版。", "t.txt")
        names = [m["value"] for m in r["materials"]]
        self.assertIn("项目计划书", names)


if __name__ == "__main__":
    unittest.main()
