# -*- coding: utf-8 -*-
"""
extractor.py — 通知行动项抽取器（规则版）
==========================================

从一份通知文本中抽取七个字段中的前六个（第七个「多通知间冲突」
由 main.py 的冲突检测完成，它不是单份通知的属性）：

  1. 适用对象        audience
  2. 需要完成的任务   tasks
  3. 所需材料        materials
  4. 截止时间        deadline
  5. 前置条件        prerequisites
  6. 办理入口        entry_points

每个字段的结果都带「原文依据」（引用原句 + 在全文中的起止位置），
保证结果可回溯、可校验 —— 这是答辩时的核心卖点。

设计说明（系统整合的接缝）：
  extract_action_item() 是全系统唯一的抽取入口。
  原型阶段用规则（关键词 + 正则）实现，离线可跑、结果稳定、零成本；
  正式版只需把这个函数内部替换为「LLM + JSON Schema」调用，
  对外返回的数据结构完全不变，下游（数据库 / 前端）不用改一行代码。
"""

import re
from dataclasses import dataclass, field, asdict
from datetime import datetime


# ============ 数据结构 ============

@dataclass
class Evidence:
    """原文依据：引用的原句 + 在通知全文中的起止位置（前端可据此回跳高亮）"""
    quote: str
    span_start: int
    span_end: int


@dataclass
class Field:
    """单个字段的抽取结果：值 + 支撑它的原文依据列表"""
    value: str
    evidences: list = field(default_factory=list)

    def add(self, quote, span_start, span_end):
        self.evidences.append(Evidence(quote, span_start, span_end))

    def to_dict(self):
        return {
            "value": self.value,
            "evidences": [asdict(e) for e in self.evidences],
        }


# ============ 通用工具 ============

def _iter_sentences(text):
    """把通知切成句子，并记住每句在全文中的位置（原文依据的来源）"""
    for m in re.finditer(r"[^。；;\n]+", text):
        s = m.group().strip()
        if len(s) >= 2:
            yield s, m.start(), m.end()


def _merge(fields_list, max_n=None):
    """同值的结果合并依据；超过 max_n 只保留前 n 条"""
    merged = {}
    for f in fields_list:
        if f.value in merged:
            merged[f.value].evidences.extend(f.evidences)
        else:
            merged[f.value] = f
    out = list(merged.values())
    return out[:max_n] if max_n else out


# ============ 1. 适用对象 ============

AUD_RE = re.compile(
    r"(?:面向|适用于?|对象为|参赛对象为?|申报对象为?)\s*"
    r"((?:全体|各|全校|我校|全日制)?[\u4e00-\u9fff]{0,4}"
    r"(?:本科生|研究生|学生|教师))"
)


def _extract_audience(sents):
    out = []
    for s, a, b in sents:
        m = AUD_RE.search(s)
        if m:
            f = Field(m.group(1))
            f.add(s, a, b)
            out.append(f)
    if not out:
        # 没有明确「面向」句时，看开头称谓行（如「各学院、全体本科生：」）
        for s, a, b in sents[:3]:
            if s.endswith(("：", ":")) and ("全体" in s or s.startswith("各")):
                f = Field(s.rstrip("：:"))
                f.add(s, a, b)
                out.append(f)
    return _merge(out)


# ============ 2. 需要完成的任务 ============

TASK_VERBS = ("提交", "报送", "申报", "报名", "填写", "登录", "发送", "参加", "完成", "盖章")
TASK_KEYS = ("请", "须", "需", "应", "不得", "限")


def _extract_tasks(sents):
    out = []
    for s, a, b in sents:
        # 含动作动词 + 祈使关键词的句子视为任务
        if any(v in s for v in TASK_VERBS) and any(k in s for k in TASK_KEYS):
            # 「未……不得……」属于限制性条款，归入前置条件，不算任务
            if "不得" in s and "未" in s:
                continue
            # 「对象为 / 面向」开头的是适用对象说明，不算任务
            if "对象为" in s or "面向" in s:
                continue
            f = Field(s)
            f.add(s, a, b)
            out.append(f)
    return _merge(out, max_n=4)


# ============ 3. 所需材料 ============

# 材料名词的「后缀词典」：先定位后缀，再向左扩展修饰词
MATERIAL_SUFFIXES = (
    "申报表", "申请表", "报名表", "推荐表",
    "商业计划书", "计划书", "说明书",
    "研究方案", "预算说明", "成绩单", "推荐信", "PPT",
)
# 向左扩展时遇到这些字符就停（防止把动词也吞进来）
STOP_CHARS = set("，。；、与及的需附含将把报送交填写在《（）()【】[] \t")


def _walk_left(text, end, limit=16):
    start = end
    n = 0
    while start > 0 and n < limit and text[start - 1] not in STOP_CHARS:
        start -= 1
        n += 1
    return start


def _extract_materials(text, sents):
    out = []
    for suffix in MATERIAL_SUFFIXES:
        for m in re.finditer(re.escape(suffix), text):
            start = _walk_left(text, m.start())
            name = text[start:m.end()].strip()
            if not name:
                continue
            # 找到包含该位置的句子作为依据
            for s, a, b in sents:
                if a <= m.start() < b:
                    f = Field(name)
                    f.add(s, a, b)
                    out.append(f)
                    break
    return _merge(out)


# ============ 4. 截止时间 ============

DATE_RE = re.compile(
    r"(20\d{2})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日"
    r"(?:\s*(\d{1,2})\s*[:：]\s*(\d{2}))?"
)
DEADLINE_KEYS = ("截止", "逾期", "前")


def _extract_deadline(sents):
    """取第一个「带日期 + 含截止语义」的句子；无具体时刻默认当天 23:59"""
    for s, a, b in sents:
        m = DATE_RE.search(s)
        if not m or not any(k in s for k in DEADLINE_KEYS):
            continue
        y, mo, d = int(m[1]), int(m[2]), int(m[3])
        hh, mm = (int(m[4]), int(m[5])) if m[4] else (23, 59)
        try:
            dt = datetime(y, mo, d, hh, mm)
        except ValueError:
            continue
        f = Field(dt.strftime("%Y-%m-%d %H:%M"))
        f.add(s, a, b)
        return f
    return None


# ============ 5. 前置条件 ============

PREREQ_KEYS = ("须先", "需先", "方可", "经所在", "审核", "签字", "未在", "不得", "每人限", "限主持", "资格")


def _extract_prerequisites(sents):
    out = []
    for s, a, b in sents:
        if any(k in s for k in PREREQ_KEYS):
            f = Field(s)
            f.add(s, a, b)
            out.append(f)
    return _merge(out, max_n=4)


# ============ 6. 办理入口 ============

URL_RE = re.compile(r"https?://[^\s，。；、）)】]+")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PLACE_RE = re.compile(r"(?:办公地点|培训地点|地点|地址)\s*[：:]\s*([^\s，。；]+)")
SENDTO_RE = re.compile(r"(?:提交至|报送至|发送至|交至)\s*([\u4e00-\u9fffA-Za-z0-9（）()]{2,20})")
SYS_RE = re.compile(r"登录\s*([\u4e00-\u9fffA-Za-z0-9]{2,10}(?:系统|平台))")


GENERIC_ENTRY = {"邮箱", "邮件", "系统", "平台"}


def _extract_entry_points(text, sents):
    out = []

    def add(val, pos):
        for s, a, b in sents:
            if a <= pos < b:
                f = Field(val)
                f.add(s, a, b)
                out.append(f)
                return

    for m in URL_RE.finditer(text):
        add(m.group(), m.start())
    for m in EMAIL_RE.finditer(text):
        add(m.group(), m.start())
    for m in PLACE_RE.finditer(text):
        add(m.group(1), m.start())
    for m in SENDTO_RE.finditer(text):
        # 紧跟着 @ 的是邮箱前缀（如「发送至 cxcy@…」），交给 EMAIL_RE 处理
        if text[m.end():m.end() + 1] == "@":
            continue
        if m.group(1) in GENERIC_ENTRY:  # 「提交至邮箱」这类泛指不算入口
            continue
        add(m.group(1), m.start())
    for m in SYS_RE.finditer(text):
        add(m.group(1), m.start())
    return _merge(out)


# ============ 对外唯一入口 ============

def extract_action_item(text, source_file=""):
    """输入一份通知全文，输出结构化行动项（JSON 友好的 dict）。

    正式版替换点：把内部各 _extract_* 换成一次 LLM 调用
    （提示词 + JSON Schema 约束），返回结构保持一致。
    """
    sents = list(_iter_sentences(text))
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    title = lines[0] if lines else "(无标题)"

    deadline = _extract_deadline(sents)

    return {
        "source_file": source_file,
        "title": title,
        "audience": [f.to_dict() for f in _extract_audience(sents)],
        "tasks": [f.to_dict() for f in _extract_tasks(sents)],
        "materials": [f.to_dict() for f in _extract_materials(text, sents)],
        "deadline": deadline.to_dict() if deadline else None,
        "prerequisites": [f.to_dict() for f in _extract_prerequisites(sents)],
        "entry_points": [f.to_dict() for f in _extract_entry_points(text, sents)],
    }
