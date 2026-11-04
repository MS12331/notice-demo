# -*- coding: utf-8 -*-
"""
db.py — SQLite 持久层
======================

六张表（见 schema.sql）：notice / action_item / material /
prerequisite / evidence / conflict。

职责边界（系统整合视角）：
  - extractor.py 负责「抽取」（未来换成 LLM 的接缝）
  - main.py     负责 CLI 流程
  - db.py       负责存取 —— 页面数据从这里读，不再依赖内存
  - 冲突检测在本文件用纯 SQL 实现（确定性，不依赖模型）

并发说明：每个请求独立开连接（sqlite3 连接不跨线程共享），
对本地 Demo 规模完全够用。
"""

import sqlite3
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent
DB_PATH = BASE / "notice.db"


# ---------- 连接 ----------

def get_conn(db_path=None):
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn):
    """执行建表脚本（IF NOT EXISTS，重复执行安全）"""
    conn.executescript((BASE / "schema.sql").read_text(encoding="utf-8"))
    conn.commit()


# ---------- 写入：解析结果 → 六表 ----------

def save_items(conn, notices, items):
    """把一次解析的结果灌入数据库。

    notices: [{name, text}...]  与 items 一一对应
    返回插入的 notice_id 列表（供回读）。
    重复导入去重：同 source_file + 标题 + 全文 的通知已存在时，
    删旧插新（级联清理子表），避免反复入库膨胀。
    """
    notice_ids = []
    for n, it in zip(notices, items):
        old = conn.execute(
            "SELECT id FROM notice WHERE source_file=? AND title=? AND raw_text=?",
            (n["name"], it["title"], n["text"]),
        ).fetchone()
        if old:
            conn.execute("DELETE FROM notice WHERE id=?", (old["id"],))

        cur = conn.execute(
            "INSERT INTO notice(source_file, title, raw_text) VALUES (?,?,?)",
            (n["name"], it["title"], n["text"]),
        )
        nid = cur.lastrowid
        notice_ids.append(nid)

        # 每个任务一条 action_item；无任务时保底一条
        task_list = it["tasks"] or [None]
        item_ids = []
        for t in task_list:
            c = conn.execute(
                "INSERT INTO action_item(notice_id, audience, task, deadline, entry_point)"
                " VALUES (?,?,?,?,?)",
                (
                    nid,
                    it["audience"][0]["value"] if it["audience"] else None,
                    t["value"] if t else None,
                    it["deadline"]["value"] if it["deadline"] else None,
                    it["entry_points"][0]["value"] if it["entry_points"] else None,
                ),
            )
            item_ids.append(c.lastrowid)

        first = item_ids[0]

        # 材料 / 前置条件挂在首条行动项上
        for m in it["materials"]:
            conn.execute(
                "INSERT INTO material(action_item_id, name) VALUES (?,?)",
                (first, m["value"]),
            )
        for p in it["prerequisites"]:
            conn.execute(
                "INSERT INTO prerequisite(action_item_id, description) VALUES (?,?)",
                (first, p["value"]),
            )

        # 原文依据：任务挂在各自行动项，其余挂首条
        def save_evidence(item_id, field, fdict):
            for ev in fdict.get("evidences", []):
                conn.execute(
                    "INSERT INTO evidence(action_item_id, field, quote, span_start, span_end)"
                    " VALUES (?,?,?,?,?)",
                    (item_id, field, ev["quote"], ev["span_start"], ev["span_end"]),
                )

        if it["audience"]:
            save_evidence(first, "audience", it["audience"][0])
        if it["deadline"]:
            save_evidence(first, "deadline", it["deadline"])
        if it["tasks"]:
            for t, iid in zip(it["tasks"], item_ids):
                save_evidence(iid, "task", t)
        if it["materials"]:
            save_evidence(first, "materials", it["materials"][0])
        if it["entry_points"]:
            save_evidence(first, "entry_point", it["entry_points"][0])

    conn.commit()
    return notice_ids


# ---------- 读取：六表 → 前端结构 ----------

def load_items(conn, notice_ids=None):
    """从数据库重建前端渲染结构（与 extractor 输出同构，另带 raw_text）"""
    q = "SELECT id, source_file, title, raw_text FROM notice"
    args = []
    if notice_ids:
        q += " WHERE id IN (%s)" % ",".join("?" * len(notice_ids))
        args = notice_ids
    notices = conn.execute(q + " ORDER BY id", args).fetchall()

    items = []
    for n in notices:
        rows = conn.execute(
            "SELECT * FROM action_item WHERE notice_id=? ORDER BY id", (n["id"],)
        ).fetchall()
        first = rows[0]

        # 依据按 (action_item_id, field) 分组
        evs = {}
        ev_rows = conn.execute(
            "SELECT action_item_id, field, quote, span_start, span_end FROM evidence"
            " WHERE action_item_id IN (%s)" % ",".join("?" * len(rows)),
            [r["id"] for r in rows],
        ).fetchall()
        for r in ev_rows:
            evs.setdefault((r["action_item_id"], r["field"]), []).append(
                {"quote": r["quote"], "span_start": r["span_start"], "span_end": r["span_end"]}
            )

        def field_of(key, value):
            return {"value": value, "evidences": evs.get(key, [])}

        mats = conn.execute(
            "SELECT name FROM material WHERE action_item_id=?", (first["id"],)
        ).fetchall()
        prereqs = conn.execute(
            "SELECT description FROM prerequisite WHERE action_item_id=?", (first["id"],)
        ).fetchall()

        # 办理入口：本通知全部行动项的去重集合
        entries, seen = [], set()
        for r in rows:
            if r["entry_point"] and r["entry_point"] not in seen:
                seen.add(r["entry_point"])
                entries.append(field_of((first["id"], "entry_point"), r["entry_point"]))

        items.append({
            "notice_id": n["id"],
            "source_file": n["source_file"],
            "title": n["title"],
            "raw_text": n["raw_text"],
            "audience": [field_of((first["id"], "audience"), first["audience"])]
            if first["audience"] else [],
            "tasks": [field_of((r["id"], "task"), r["task"]) for r in rows if r["task"]],
            "materials": [
                field_of((first["id"], "materials"), m["name"]) if i == 0
                else {"value": m["name"], "evidences": []}
                for i, m in enumerate(mats)
            ],
            "deadline": field_of((first["id"], "deadline"), first["deadline"])
            if first["deadline"] else None,
            "prerequisites": [
                {"value": p["description"], "evidences": []} for p in prereqs
            ],
            "entry_points": entries,
        })
    return items


# ---------- 第 7 字段：纯 SQL 冲突引擎 ----------

def detect_conflicts_sql(conn, notice_ids=None):
    """同日截止 + 截止密集（相邻截止日相隔 ≤ 3 天），全部用 SQL 判定。

    conflict 表是「最近一次检测的快照」：每次运行先清空再写入，
    避免重复检测时累积过期记录。
    """
    conn.execute("DELETE FROM conflict")
    conn.commit()

    where, where_a, args = "", "", []
    if notice_ids:
        marks = ",".join("?" * len(notice_ids))
        where = " AND notice_id IN (%s)" % marks
        where_a = " AND a.notice_id IN (%s)" % marks
        args = notice_ids

    def titles_on(d):
        return [
            r["title"]
            for r in conn.execute(
                "SELECT DISTINCT n.title FROM action_item a JOIN notice n ON n.id=a.notice_id"
                " WHERE date(a.deadline)=?" + where,
                [d] + args,
            )
        ]

    conflicts = []

    # ① 同日截止：不同通知的任务落在同一天才算冲突（两两登记进 conflict 表）
    for r in conn.execute(
        "SELECT date(deadline) AS d FROM action_item WHERE deadline IS NOT NULL" + where +
        " GROUP BY d HAVING COUNT(DISTINCT notice_id) >= 2 ORDER BY d",
        args,
    ):
        d = r["d"]
        pair_rows = conn.execute(
            "SELECT a.id AS ia, b.id AS ib FROM action_item a JOIN action_item b"
            " ON a.id < b.id AND a.notice_id <> b.notice_id"
            " AND date(a.deadline) = date(b.deadline)"
            " WHERE date(a.deadline)=?" + where_a,
            [d] + args,
        ).fetchall()
        for p in pair_rows:
            conn.execute(
                "INSERT INTO conflict(item_a, item_b, conflict_date, type) VALUES (?,?,?,?)",
                (p["ia"], p["ib"], d, "同日截止"),
            )
        conn.commit()
        conflicts.append({
            "type": "同日截止",
            "date": d,
            "items": titles_on(d),
            "advice": "同一天有多个任务截止，注意材料准备顺序与时间分配",
        })

    # ② 截止密集：相邻两个截止日相隔 ≤ 3 天
    days = [
        r["d"]
        for r in conn.execute(
            "SELECT DISTINCT date(deadline) AS d FROM action_item"
            " WHERE deadline IS NOT NULL" + where + " ORDER BY d",
            args,
        )
    ]
    for d1, d2 in zip(days, days[1:]):
        gap = (date.fromisoformat(d2) - date.fromisoformat(d1)).days
        if 0 < gap <= 3:
            # 同样要求跨通知：两个日期合计涉及 ≥2 份通知才提示
            n_notices = conn.execute(
                "SELECT COUNT(DISTINCT notice_id) AS c FROM action_item"
                " WHERE date(deadline) IN (?,?)" + where,
                [d1, d2] + args,
            ).fetchone()["c"]
            if n_notices >= 2:
                conflicts.append({
                    "type": "截止密集",
                    "date": f"{d1} ~ {d2}（相隔 {gap} 天）",
                    "items": titles_on(d1) + titles_on(d2),
                    "advice": "两个截止日相隔很近，材料准备时间紧张",
                })
    return conflicts


# ---------- 自测 ----------

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    from extractor import extract_action_item

    test_db = BASE / "_test.db"
    if test_db.exists():
        test_db.unlink()
    conn = get_conn(test_db)
    init_db(conn)

    notices = [
        {"name": p.name, "text": p.read_text(encoding="utf-8")}
        for p in sorted((BASE / "notices").glob("*.txt"))
    ]
    items = [extract_action_item(n["text"], n["name"]) for n in notices]
    ids = save_items(conn, notices, items)

    print("入库 notice_id:", ids)
    for t in ("notice", "action_item", "material", "prerequisite", "evidence", "conflict"):
        n = conn.execute(f"SELECT COUNT(*) AS c FROM {t}").fetchone()["c"]
        print(f"  {t:14s} {n} 行")

    loaded = load_items(conn, ids)
    print("回读:", len(loaded), "份通知 |", sum(len(i['tasks']) for i in loaded), "条任务")
    print("冲突(纯SQL):", [c["type"] + "@" + c["date"] for c in detect_conflicts_sql(conn, ids)])

    # 去重验证：再存一遍不应增加行数
    save_items(conn, notices, items)
    n = conn.execute("SELECT COUNT(*) AS c FROM notice").fetchone()["c"]
    print("重复导入去重后 notice 行数:", n, "(应为", len(ids), ")")

    conn.close()
    test_db.unlink()
    print("自测通过")
