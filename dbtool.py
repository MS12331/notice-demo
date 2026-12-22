# -*- coding: utf-8 -*-
"""
dbtool.py — 数据库操作台（给日常使用，不是给程序调用）
=======================================================

不用记 SQL，也不依赖任何数据库软件，一条命令搞定常见操作。

用法：
  python dbtool.py                 查看帮助
  python dbtool.py list            全部行动项（按截止时间排序）
  python dbtool.py week            未来 7 天内截止的
  python dbtool.py conflicts       查看冲突（纯 SQL 重新检测）
  python dbtool.py notices         已入库的通知列表
  python dbtool.py stats           六张表各有多少行
  python dbtool.py done 3          把第 3 条行动项标记为已完成
  python dbtool.py undone 3        改回待处理
  python dbtool.py material 3      把第 3 条的材料全部标记为「已备齐」
  python dbtool.py material 3 reset  撤销上面的标记
  python dbtool.py sql "SELECT ..."  任意只读/读写查询

注意：id 是 action_item 表的 id（list 输出里的第一列）。
"""

import sys
import unicodedata
from datetime import date
from pathlib import Path

from db import get_conn, init_db, detect_conflicts_sql

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(__file__).resolve().parent


# ---------- 表格打印（中文按两个字符宽度对齐） ----------

def _w(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in str(s))


def _pad(s, n):
    s = str(s)
    return s + " " * max(0, n - _w(s))


def _cut(s, n):
    s = str(s).replace("\n", " ")
    return s if _w(s) <= n else s[: n - 1] + "…"


def print_table(rows, headers, widths):
    print("  ".join(_pad(h, w) for h, w in zip(headers, widths)))
    print("  ".join("-" * w for w in widths))
    for r in rows:
        cells = [_cut(c, w) if i < len(widths) - 1 else _cut(c, w)
                 for i, (c, w) in enumerate(zip(r, widths))]
        print("  ".join(_pad(c, w) for c, w in zip(cells, widths)))


LIST_SQL = """
SELECT a.id, COALESCE(a.deadline, '—'), a.status,
       (SELECT COUNT(*) FROM material m WHERE m.action_item_id=a.id AND m.prepared=1)
       || '/' ||
       (SELECT COUNT(*) FROM material m WHERE m.action_item_id=a.id) AS mats,
       a.task, n.title
FROM action_item a JOIN notice n ON n.id = a.notice_id
"""

HEADERS = ["ID", "截止时间", "状态", "材料", "任务", "来源通知"]
WIDTHS = [4, 17, 8, 6, 34, 22]


def cmd_list(conn, where="", empty_msg="（没有记录，先去页面解析一份通知）"):
    rows = conn.execute(LIST_SQL + where + " ORDER BY COALESCE(a.deadline,'9999')").fetchall()
    if not rows:
        print(empty_msg)
        return
    print_table([tuple(r) for r in rows], HEADERS, WIDTHS)
    print(f"\n共 {len(rows)} 条")


def cmd_week(conn):
    cmd_list(conn,
             " WHERE a.deadline IS NOT NULL AND date(a.deadline)"
             " BETWEEN date('now','localtime') AND date('now','localtime','+7 day')",
             "未来 7 天内没有截止任务（想看得更远：python dbtool.py sql \"...\"）")


def cmd_conflicts(conn):
    cs = detect_conflicts_sql(conn)
    if not cs:
        print("未发现冲突。")
        return
    for c in cs:
        print(f"\n[{c['type']}] {c['date']}")
        for t in c["items"]:
            print("   -", t)
        print("   建议:", c["advice"])


def cmd_notices(conn):
    rows = conn.execute(
        "SELECT id, title, source_file, substr(parsed_at,1,16) FROM notice ORDER BY id DESC"
    ).fetchall()
    if not rows:
        print("（库里还没有通知）")
        return
    print_table([tuple(r) for r in rows],
                ["ID", "标题", "来源", "解析时间"], [4, 40, 22, 17])


def cmd_stats(conn):
    for t in ("notice", "action_item", "material", "prerequisite", "evidence", "conflict"):
        n = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"  {_pad(t, 14)} {n} 行")


def cmd_done(conn, item_id, status="已完成"):
    cur = conn.execute("UPDATE action_item SET status=? WHERE id=?", (status, item_id))
    conn.commit()
    if cur.rowcount:
        print(f"行动项 {item_id} → {status}")
    else:
        print(f"没有 id={item_id} 的行动项（先跑 list 看看）")


def cmd_material(conn, item_id, reset=False):
    flag = 0 if reset else 1
    cur = conn.execute("UPDATE material SET prepared=? WHERE action_item_id=?", (flag, item_id))
    conn.commit()
    word = "未备齐" if reset else "已备齐"
    if cur.rowcount:
        print(f"行动项 {item_id} 的 {cur.rowcount} 项材料 → {word}")
    else:
        print(f"行动项 {item_id} 没有需要准备的材料")


def cmd_sql(conn, sql):
    cur = conn.execute(sql)
    if cur.description:
        rows = cur.fetchall()
        if not rows:
            print("（查询结果为空）")
            return
        cols = [d[0] for d in cur.description]
        widths = [max(_w(c), min(40, max(_w(r[i]) for r in rows))) for i, c in enumerate(cols)]
        print_table([[r[i] for i in range(len(cols))] for r in rows], cols, widths)
    else:
        conn.commit()
        print(f"执行完成，影响 {cur.rowcount} 行")


HELP = """数据库操作台 — 校园通知行动项系统

  python dbtool.py list              全部行动项
  python dbtool.py week              未来 7 天截止的
  python dbtool.py conflicts         冲突检测
  python dbtool.py notices           已入库通知
  python dbtool.py stats             六表行数
  python dbtool.py done <id>         标记已完成
  python dbtool.py undone <id>       改回待处理
  python dbtool.py material <id>     材料标记已备齐
  python dbtool.py sql "..."         任意 SQL

id 取自 list 输出的第一列。""".replace("python dbtool.py", "python dbtool.py")


def main():
    args = sys.argv[1:]
    conn = get_conn()
    init_db(conn)
    try:
        if not args or args[0] in ("help", "-h", "--help"):
            print(HELP)
        elif args[0] == "list":
            cmd_list(conn)
        elif args[0] == "week":
            cmd_week(conn)
        elif args[0] == "conflicts":
            cmd_conflicts(conn)
        elif args[0] == "notices":
            cmd_notices(conn)
        elif args[0] == "stats":
            cmd_stats(conn)
        elif args[0] == "done" and len(args) > 1:
            cmd_done(conn, int(args[1]))
        elif args[0] == "undone" and len(args) > 1:
            cmd_done(conn, int(args[1]), "待处理")
        elif args[0] == "material" and len(args) > 1:
            cmd_material(conn, int(args[1]), reset=len(args) > 2 and args[2] == "reset")
        elif args[0] == "sql" and len(args) > 1:
            cmd_sql(conn, args[1])
        else:
            print("参数不认识，跑 python dbtool.py 看帮助")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
