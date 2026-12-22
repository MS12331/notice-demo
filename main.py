# -*- coding: utf-8 -*-
"""
main.py — 入口
===============

用法：python main.py [通知目录]
默认读取 ./notices 下所有 .txt 通知文件，输出：
  1. 控制台的行动清单 + 冲突报告
  2. action_items.json —— 带全部原文依据，可直接供前端页面使用

三个文件的分工（对应你负责的「系统整合」）：
  extractor.py  抽取（规则版，未来换成 LLM 的接缝在这里）
  main.py       读取 → 冲突检测 → 输出（把各模块串起来）
  notices/      测试通知样例
"""

import json
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

from extractor import extract_action_item

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(__file__).resolve().parent


# ---------- 读取与解析 ----------

def load_notices(notice_dir):
    items = []
    for p in sorted(notice_dir.glob("*.txt")):
        text = p.read_text(encoding="utf-8")
        items.append(extract_action_item(text, source_file=p.name))
    return items


# ---------- 第 7 字段：多通知之间的时间冲突 ----------

def deadline_dt(item):
    if not item["deadline"]:
        return None
    return datetime.strptime(item["deadline"]["value"], "%Y-%m-%d %H:%M")


def detect_conflicts(items):
    """纯规则、确定性 —— 不依赖任何模型，这是答辩时回应
    「AI 不可靠」质疑的护身符：抽取交给 AI，冲突交给规则。"""
    by_date = defaultdict(list)
    for it in items:
        dt = deadline_dt(it)
        if dt:
            by_date[dt.date().isoformat()].append(it["title"])

    conflicts = []
    dates = sorted(by_date)

    # 同一天有 >= 2 个任务截止
    for d in dates:
        if len(by_date[d]) >= 2:
            conflicts.append({
                "type": "同日截止",
                "date": d,
                "items": by_date[d],
                "advice": "同一天有多个任务截止，注意材料准备顺序与时间分配",
            })

    # 两个截止日相隔 <= 3 天
    for d1, d2 in zip(dates, dates[1:]):
        gap = (date.fromisoformat(d2) - date.fromisoformat(d1)).days
        if 0 < gap <= 3:
            conflicts.append({
                "type": "截止密集",
                "date": f"{d1} ~ {d2}（相隔 {gap} 天）",
                "items": by_date[d1] + by_date[d2],
                "advice": "两个截止日相隔很近，材料准备时间紧张",
            })
    return conflicts


# ---------- 控制台报告 ----------

def quote_of(field_dict, limit=44):
    if not field_dict["evidences"]:
        return ""
    q = field_dict["evidences"][0]["quote"]
    return q if len(q) <= limit else q[:limit] + "…"


def print_report(items, conflicts):
    W = 62
    print("=" * W)
    print(" 校园通知 → 行动项 · 提取结果")
    print("=" * W)

    for i, it in enumerate(items, 1):
        print(f"\n[{i}] {it['title']}")
        print(f"    来源: {it['source_file']}")

        if it["audience"]:
            aud = it["audience"][0]
            print(f"    适用对象: {aud['value']}")
            print(f"        依据: “{quote_of(aud)}”")

        if it["deadline"]:
            dl = it["deadline"]
            print(f"    截止时间: {dl['value']}")
            print(f"        依据: “{quote_of(dl)}”")

        if it["tasks"]:
            print("    需要完成的任务:")
            for t in it["tasks"]:
                print(f"      - {t['value']}")
                print(f"        依据: “{quote_of(t)}”")

        if it["materials"]:
            names = "、".join(m["value"] for m in it["materials"])
            print(f"    所需材料: {names}")
            print(f"        依据: “{quote_of(it['materials'][0])}”")

        if it["prerequisites"]:
            print("    前置条件:")
            for p in it["prerequisites"]:
                print(f"      - {p['value']}")

        if it["entry_points"]:
            print("    办理入口:")
            for e in it["entry_points"]:
                print(f"      - {e['value']}")

    print("\n" + "=" * W)
    print(" 冲突检测（第 7 字段：多通知之间的时间冲突）")
    print("=" * W)
    if not conflicts:
        print("  未发现截止日期冲突。")
    for c in conflicts:
        print(f"\n  ⚠ [{c['type']}] {c['date']}")
        for name in c["items"]:
            print(f"      - {name}")
        print(f"      建议: {c['advice']}")


def main():
    notice_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "notices"
    if not notice_dir.is_dir():
        print(f"通知目录不存在: {notice_dir}")
        return

    items = load_notices(notice_dir)
    if not items:
        print(f"在 {notice_dir} 下没有找到 .txt 通知文件")
        return

    conflicts = detect_conflicts(items)
    print_report(items, conflicts)

    out = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "action_items": items,
        "conflicts": conflicts,
    }
    out_file = BASE / "action_items.json"
    out_file.write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\n已导出: {out_file.name}（含全部原文依据，可直接供前端使用）")


if __name__ == "__main__":
    main()
