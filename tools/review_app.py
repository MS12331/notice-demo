# -*- coding: utf-8 -*-
"""
review_app.py — 抽取结果标注 / 审核台（Streamlit）
================================================

用途（本项目最缺的一环）：把抽取器的输出铺在人眼前，逐字段确认或修正，
每次点击都把「原文 + 字段 + 人工修正值」追加到 data/labels.csv。
标注数据就是评测集 —— 以后换 LLM 版抽取器时，用它算准确率。

运行：
    pip install streamlit                    # 只标注台需要，主网页仍零依赖
    streamlit run tools/review_app.py        # 在项目根目录下执行

验收（对照 docs/learning-plan.md 第 4 节）：
    浏览器能打开，标注若干字段后 data/labels.csv 出现对应行数。

职责边界（重要）：
    - extractor.py 负责单份通知的六个字段抽取，本工具标注的就是这六个字段；
    - 第 7 字段「跨通知时间冲突」由 db.py 的 SQL 引擎判定，不属于单份通知的标注对象，
      因此这里只做说明，不列为可标注项。
"""

import csv
import sys
from datetime import datetime
from pathlib import Path

# tools/ 下的脚本要 import 项目根目录的 extractor，先把根目录加进搜索路径
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))

from extractor import extract_action_item  # noqa: E402

NOTICE_DIR = BASE / "notices"
LABELS_DIR = BASE / "data"
LABELS_CSV = LABELS_DIR / "labels.csv"

# 六个可标注字段：(extractor 里的 key, 展示名)
FIELD_LABELS = [
    ("audience", "适用对象"),
    ("tasks", "需要完成的任务"),
    ("materials", "所需材料"),
    ("deadline", "截止时间"),
    ("prerequisites", "前置条件"),
    ("entry_points", "办理入口"),
]

CSV_HEADER = [
    "time", "source", "field", "original",
    "corrected", "verdict", "quote", "raw_text",
]


# ---------- 纯逻辑（不依赖界面，便于单测） ----------

def field_items(result, key):
    """把字段统一成 [{value, evidences}, ...] 列表。

    extractor 的返回值里，deadline 是单个 dict，其余是 list —— 这里抹平差异。
    """
    v = result.get(key)
    if not v:
        return []
    return [v] if isinstance(v, dict) else v


def append_label(source, field, original, corrected, verdict, quote, raw_text):
    """追加一条标注到 data/labels.csv；文件不存在时自动建目录并写表头。"""
    LABELS_DIR.mkdir(parents=True, exist_ok=True)
    is_new = not LABELS_CSV.exists()
    with LABELS_CSV.open("a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADER)
        if is_new:
            writer.writeheader()
        writer.writerow({
            "time": datetime.now().isoformat(timespec="seconds"),
            "source": source,
            "field": field,
            "original": original,
            "corrected": corrected,
            "verdict": verdict,           # correct / wrong
            "quote": quote,               # 抽取器给出的原文依据
            "raw_text": raw_text,         # 通知全文，便于日后复核
        })


def count_labels():
    """已标注条数（不含表头）。"""
    if not LABELS_CSV.exists():
        return 0
    with LABELS_CSV.open(encoding="utf-8-sig") as f:
        return max(0, sum(1 for _ in csv.reader(f)) - 1)


# ---------- 界面（只有真正跑标注台时才需要 streamlit） ----------

import streamlit as st  # noqa: E402

st.set_page_config(page_title="通知抽取标注台", page_icon="✍️", layout="wide")
st.title("✍️ 通知抽取标注台")
st.caption("逐字段核对抽取结果，点「有问题」时把人工修正值写进评测集。")
st.info(
    "第 7 字段「跨通知时间冲突」由 db.py 的 SQL 引擎做确定性判定，"
    "不属于单份通知的抽取对象，故不在本标注台范围内。",
    icon="ℹ️",
)

# 数据源三选一：上传 / 粘贴 / 样例
mode = st.radio("数据来源", ["上传 txt", "粘贴文本", "用样例通知"], horizontal=True)
raw_text = ""
source = ""

if mode == "上传 txt":
    uploaded = st.file_uploader("选择一个 .txt 通知", type=["txt"])
    if uploaded is not None:
        raw_text = uploaded.read().decode("utf-8", errors="replace")
        source = uploaded.name
elif mode == "粘贴文本":
    pasted = st.text_area("把通知全文粘贴到这里", height=160,
                          placeholder="关于……的通知\n\n各学院：\n……")
    if pasted.strip():
        raw_text = pasted
        source = "粘贴输入"
else:
    samples = sorted(p.name for p in NOTICE_DIR.glob("*.txt"))
    chosen = st.selectbox("选一份样例", samples) if samples else None
    if chosen:
        raw_text = (NOTICE_DIR / chosen).read_text(encoding="utf-8")
        source = chosen

# 抽取：点一次才跑，结果存 session_state，避免每次微调都重算
if st.button("🔍 开始解析", type="primary"):
    if not raw_text.strip():
        st.warning("先提供一份通知文本再解析。")
    else:
        st.session_state["review_raw"] = raw_text
        st.session_state["review_source"] = source
        st.session_state["review_result"] = extract_action_item(raw_text, source)
        st.session_state.pop("review_done_msg", None)

result = st.session_state.get("review_result")
if "review_done_msg" in st.session_state:
    st.success(st.session_state["review_done_msg"])

if result:
    st.subheader("抽取结果 · 逐字段核对")
    st.caption(f"来源：{st.session_state.get('review_source', '')}")

    for key, label in FIELD_LABELS:
        items = field_items(result, key)
        if not items:
            with st.expander(f"{label}（未抽到）"):
                st.write("—")
            continue

        st.markdown(f"#### {label}")
        for idx, fd in enumerate(items):
            value = fd.get("value", "")
            evidences = fd.get("evidences", [])
            quote = evidences[0]["quote"] if evidences else ""

            left, right = st.columns([3, 2])
            with left:
                st.write("**抽取值**：", value)
                if quote:
                    st.caption("原文依据：" + quote[:120] + ("…" if len(quote) > 120 else ""))
                else:
                    st.caption("（抽取器未给出原文依据）")
            with right:
                fixed = st.text_input(
                    "人工修正值", value=value, key=f"fix_{key}_{idx}",
                    help="若抽取有误，在这里改成正确答案；点「有问题」会存这个值。",
                )
                ok_col, bad_col = st.columns(2)
                cur_source = st.session_state.get("review_source", "")
                cur_raw = st.session_state.get("review_raw", "")
                if ok_col.button("✅ 正确", key=f"ok_{key}_{idx}"):
                    append_label(cur_source, label, value, value, "correct", quote, cur_raw)
                    st.success(f"已记录：{label} — 正确")
                if bad_col.button("❌ 有问题", key=f"bad_{key}_{idx}"):
                    append_label(cur_source, label, value, fixed, "wrong", quote, cur_raw)
                    st.success(f"已记录：{label} — 修正为「{fixed}」")

    st.divider()
    st.subheader("评测集进度")
    n = count_labels()
    st.metric("已标注条数", n)
    if LABELS_CSV.exists():
        st.caption(f"保存位置：{LABELS_CSV.relative_to(BASE)}")
        st.download_button(
            "⬇️ 下载 labels.csv",
            data=LABELS_CSV.read_bytes(),
            file_name="labels.csv",
            mime="text/csv",
        )

st.caption("提示：标注结果只写 data/labels.csv，不会改动抽取器和数据库。")
