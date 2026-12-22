# -*- coding: utf-8 -*-
"""build_deck.py — 生成《通知行动项》路演稿：13 页 / 16:9 / 深色荧光绿"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

W, H, PX = 1280, 720, 96.0
BG = RGBColor(0x07, 0x08, 0x0E)
PANEL = RGBColor(0x10, 0x13, 0x22)
ACCENT = RGBColor(0xD8, 0xFF, 0x3E)
TXT = RGBColor(0xF2, 0xF4, 0xFA)
MUTED = RGBColor(0x89, 0x8A, 0x90)
LINE = RGBColor(0x24, 0x25, 0x2B)
CN, MONO = "Microsoft YaHei", "Consolas"
TOTAL = 13

prs = Presentation()
prs.slide_width = Inches(W / PX)
prs.slide_height = Inches(H / PX)
BLANK = prs.slide_layouts[6]
issues = []


def I(px):
    return Inches(px / PX)


def new_slide():
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, W, H, fill=BG)
    return s


def rect(s, x, y, w, h, fill=None, line=None, radius=None, lw=1.0):
    sh = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        I(x), I(y), I(w), I(h))
    if radius:
        try:
            sh.adjustments[0] = radius
        except Exception:
            pass
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(lw)
    sh.shadow.inherit = False
    if x < 0 or y < 0 or x + w > W + 0.5 or y + h > H + 0.5:
        issues.append(f"rect {x},{y},{w},{h}")
    return sh


def tb(s, x, y, w, h, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font=CN):
    box = s.shapes.add_textbox(I(x), I(y), I(w), I(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, item in enumerate(lines):
        txt, size, bold, color = item[0], item[1], item[2], item[3]
        sb = item[4] if len(item) > 4 else 0
        ls = item[5] if len(item) > 5 else 1.35
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = ls
        p.space_before = Pt(sb)
        p.space_after = Pt(0)
        r = p.add_run()
        r.text = txt
        r.font.size = Pt(size * 0.75)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = font
    if x < 0 or y < 0 or x + w > W + 0.5 or y + h > H + 0.5:
        issues.append(f"text {x},{y},{w},{h}")
    return box


def code(s, x, y, w, h, lines, size=14):
    box = s.shapes.add_textbox(I(x), I(y), I(w), I(h))
    tf = box.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.62
        p.space_before = Pt(0)
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size * 0.75)
        r.font.name = MONO
        r.font.color.rgb = ACCENT if line.strip().startswith("--") else TXT
    return box


def header(s, title, section, num):
    rect(s, 60, 46, 5, 32, fill=ACCENT)
    tb(s, 80, 42, 760, 44, [(title, 32, True, TXT, 0, 1.2)])
    tb(s, 860, 52, 360, 24, [(section, 12, False, MUTED, 0, 1.2)], align=PP_ALIGN.RIGHT)
    rect(s, 60, 664, 1160, 1, fill=LINE)
    tb(s, 60, 676, 460, 22, [("校园通知行动项系统", 12, False, MUTED, 0, 1.2)])
    tb(s, 1080, 676, 140, 22, [(f"{num:02d} / {TOTAL}", 12, False, MUTED, 0, 1.2)],
       align=PP_ALIGN.RIGHT)


def grid(s, x0, y0, x1, y1, step=72, color=LINE):
    x = x0
    while x < x1:
        rect(s, x, y0, 1, y1 - y0, fill=color)
        x += step
    y = y0
    while y < y1:
        rect(s, x0, y, x1 - x0, 1, fill=color)
        y += step


# ---------------- 01 封面 ----------------
s = new_slide()
grid(s, 704, 0, 1280, 720, step=72)
rect(s, 700, 0, 3, 720, fill=ACCENT)
rect(s, 90, 146, 6, 100, fill=ACCENT)
tb(s, 90, 262, 600, 180, [("通知，", 72, True, TXT, 0, 1.14),
                          ("不该只是通知。", 72, True, ACCENT, 0, 1.14)])
tb(s, 92, 492, 560, 90, [("校园通知 → 可执行行动项", 25, False, TXT, 0, 1.45),
                         ("七字段抽取 · 跨通知冲突检测 · 每句结论可回溯原文",
                          14, False, MUTED, 12, 1.6)])
tb(s, 92, 620, 560, 22, [("中国国际大学生创新大赛 · 北京邮电大学 · 2026",
                          12, False, MUTED, 0, 1.2)])

# ---------------- 02 场景 ----------------
s = new_slide()
header(s, "周一早上，三条通知", "01 / 问题", 2)
rect(s, 60, 128, 660, 496, fill=PANEL, radius=0.03)
tb(s, 88, 150, 320, 20, [("年级通知群（今日 3 条）", 12, False, MUTED, 0, 1.2)])
chats = [
    ("竞赛报名", "关于“三创赛”校内选拔赛的通知：请于 11 月 15 日 17:00 前登录系统报名，并提交《项目计划书》。", 176),
    ("大创申报", "关于开展大创项目申报的通知：填写申报表，经学院盖章后于 11 月 15 日前报送教务处。", 288),
    ("技能培训", "AI 前沿技术系列培训第一期：11 月 20 日 12:00 截止报名。", 400),
]
for tag, body, y in chats:
    rect(s, 88, y, 604, 92, fill=BG, radius=0.06)
    rect(s, 88, y, 3, 92, fill=ACCENT if "11 月 15 日" in body else LINE)
    tb(s, 108, y + 12, 180, 20, [(tag, 12, True, ACCENT, 0, 1.2)])
    tb(s, 108, y + 38, 560, 46, [(body, 13.5, False, TXT, 0, 1.6)])
tb(s, 88, 512, 600, 80, [("两条截止日，都落在 11 月 15 日。", 17, True, ACCENT, 0, 1.5),
                        ("而任何一份通知里，都不会提到另一份的存在。", 13.5, False, MUTED, 8, 1.5)])

tb(s, 760, 140, 440, 130, [("学生每天要做的，是把", 18, False, TXT, 0, 1.6),
                           ("“读完的通知”", 26, True, TXT, 4, 1.35),
                           ("翻译成“做什么、什么时候交、交到哪”。", 18, False, TXT, 4, 1.6)])
rect(s, 760, 336, 48, 2, fill=LINE)
tb(s, 760, 360, 440, 200, [("这件事没有技术含量，", 15, False, MUTED, 0, 1.75),
                           ("但要求人同时具备三样东西：", 15, False, MUTED, 0, 1.75),
                           ("耐心、记性，", 15, False, TXT, 6, 1.75),
                           ("以及把散落信息交叉比对的习惯。", 15, False, TXT, 0, 1.75)])

# ---------------- 03 七个字段 ----------------
s = new_slide()
header(s, "一份通知，藏着七个要素", "02 / 为什么难", 3)
tb(s, 60, 150, 300, 260, [("7", 250, True, ACCENT, 0, 1.0)])
tb(s, 64, 430, 340, 120, [("个可执行要素", 22, True, TXT, 0, 1.3),
                          ("抽全了，才算“读懂了”", 13.5, False, MUTED, 8, 1.5)])
fields = [("适用对象", "谁能报、谁不能报"),
          ("需要完成的任务", "报名 / 填表 / 盖章 / 报送"),
          ("所需材料", "表、计划书、成绩单"),
          ("截止时间", "日期加时刻，缺一不可"),
          ("前置条件", "先签字、先过学院审核"),
          ("办理入口", "系统、邮箱、办公室"),
          ("跨通知冲突", "两份通知撞在同一天")]
for i, (name, desc) in enumerate(fields):
    x = 470 + (i % 2) * 380
    y = 150 + (i // 2) * 118
    hot = i == 6
    rect(s, x, y, 356, 96, fill=PANEL, radius=0.08, line=ACCENT if hot else None, lw=1.2)
    tb(s, x + 20, y + 16, 320, 26,
       [(f"{i+1:02d}  {name}", 17.5, True, ACCENT if hot else TXT, 0, 1.2)])
    tb(s, x + 20, y + 52, 316, 26, [(desc, 12.5, False, MUTED, 0, 1.4)])

# ---------------- 04 现有做法 ----------------
s = new_slide()
header(s, "“记一下”为什么不管用", "03 / 现有做法", 4)
rows = [("截图收藏", "存下来就再没打开过；截图里没有“截止时间”这个字段"),
        ("依赖群消息", "消息会被刷走，翻记录的成本高于重新搜通知"),
        ("写进日历", "只记了时间，材料清单和前置条件仍要回原文找"),
        ("让大模型总结", "读起来很顺，但无法核对——错了也看不出来")]
y = 150
for i, (name, bad) in enumerate(rows):
    tb(s, 60, y - 2, 30, 24, [(str(i + 1), 14, True, ACCENT, 0, 1.2)])
    tb(s, 100, y - 6, 240, 26, [(name, 18, True, TXT, 0, 1.3)])
    tb(s, 100, y + 28, 540, 46, [(bad, 13.5, False, MUTED, 0, 1.55)])
    if i < 3:
        rect(s, 60, y + 74, 620, 1, fill=LINE)
    y += 106
funnel = [(430, PANEL, LINE, 0.8), (350, PANEL, LINE, 0.8),
          (270, PANEL, LINE, 0.8), (190, None, ACCENT, 1.4)]
fy = 152
for w, fill, ln, lw in funnel:
    rect(s, 700 + (430 - w) / 2, fy, w, 46, fill=fill, line=ln, lw=lw)
    fy += 66
tb(s, 700, 430, 500, 70, [("每过一道手，信息就少一点，", 13.5, False, MUTED, 0, 1.65),
                          ("直到只剩一句“我记得好像有个 DDL”。", 13.5, False, MUTED, 0, 1.65)])
tb(s, 700, 520, 500, 40, [("问题不在态度，在于没有结构。", 17, True, ACCENT, 0, 1.4)])

# ---------------- 05 四步管线 ----------------
s = new_slide()
header(s, "我们做的事：把通知变成清单", "04 / 方案", 5)
rect(s, 60, 150, 5, 260, fill=ACCENT)
tb(s, 88, 146, 300, 120, [("四步，", 44, True, TXT, 0, 1.25), ("一条线跑完", 44, True, ACCENT, 0, 1.25)])
tb(s, 88, 330, 300, 200, [("上传 → 抽取 → 入库 → 判冲突。", 13.5, False, TXT, 0, 1.7),
                          ("每一步都有明确产物，出问题能定位到具体哪一步。", 13.5, False, MUTED, 8, 1.7)])
steps = [("01", "上传", "粘贴、拖拽或文件", 430, 150),
         ("02", "抽取", "七字段 + 原文位置", 620, 236),
         ("03", "入库", "六张表持久化", 810, 322),
         ("04", "判冲突", "纯 SQL 比对截止日", 1000, 408)]
for num, name, desc, x, y in steps:
    rect(s, x, y, 216, 92, fill=PANEL, radius=0.08,
         line=ACCENT if num == "04" else None, lw=1.2)
    tb(s, x + 18, y + 14, 60, 20, [(num, 11, True, ACCENT, 0, 1.2)])
    tb(s, x + 18, y + 34, 170, 24, [(name, 17, True, TXT, 0, 1.25)])
    tb(s, x + 18, y + 62, 186, 22, [(desc, 11, False, MUTED, 0, 1.35)])
for i in range(3):
    x = steps[i][3] + 206
    y = steps[i][4] + 46
    rect(s, x, y, 24, 1, fill=LINE)

# ---------------- 06 产品实况 ----------------
s = new_slide()
header(s, "现在就能跑，不是概念图", "05 / 产品", 6)
rect(s, 60, 128, 1160, 316, fill=PANEL, radius=0.02)
rect(s, 60, 128, 1160, 34, fill=BG, radius=0.02)
for i in range(3):
    rect(s, 78 + i * 14, 143, 7, 7, fill=LINE, radius=0.5)
tb(s, 700, 140, 460, 16, [("localhost:8321  通知行动项", 10, False, MUTED, 0, 1.0)],
   align=PP_ALIGN.CENTER)
rect(s, 60, 162, 200, 282, fill=BG)
tb(s, 82, 182, 160, 20, [("导入通知", 11, True, ACCENT, 0, 1.2)])
for i in range(3):
    rect(s, 82, 212 + i * 44, 156, 34, fill=PANEL, radius=0.1)
    rect(s, 82, 212 + i * 44, 3, 34, fill=ACCENT if i == 0 else LINE)
tb(s, 82, 372, 160, 40, [("载入示例（3 份）", 10, False, MUTED, 0, 1.4)])
rect(s, 280, 182, 920, 44, fill=BG, radius=0.1, line=ACCENT, lw=1.2)
tb(s, 300, 194, 880, 22, [("⚠  同日截止  2026-11-15 —— 三创赛报名 / 大创申报", 13, True, ACCENT, 0, 1.2)])
cards = [("竞赛报名", "11-15 17:00", "材料 3 项 · 已完成 1"),
         ("大创申报", "11-15 23:59", "材料 3 项 · 待盖章"),
         ("技能培训", "11-20 12:00", "无材料")]
for i, (t, d, m) in enumerate(cards):
    x = 280 + i * 306
    rect(s, x, 246, 288, 176, fill=BG, radius=0.05)
    tb(s, x + 18, 264, 250, 22, [(t, 13, True, TXT, 0, 1.2)])
    tb(s, x + 18, 300, 250, 24, [(d, 15, True, ACCENT, 0, 1.2)])
    tb(s, x + 18, 340, 250, 60, [(m, 10.5, False, MUTED, 0, 1.5),
                                 ("查看原文  →", 10.5, False, MUTED, 8, 1.5)])

rect(s, 60, 468, 720, 168, fill=PANEL, radius=0.05)
tb(s, 84, 486, 640, 26, [("三个动作", 17, True, TXT, 0, 1.3)])
tb(s, 84, 522, 660, 100, [
    ("导入：粘贴、拖拽 .txt，或一键载入示例", 13, False, MUTED, 0, 1.65),
    ("看清单：七字段逐条列出，冲突项单独置顶", 13, False, MUTED, 4, 1.65),
    ("点原文：弹窗显示全文，出处句高亮", 13, False, MUTED, 4, 1.65)])

rect(s, 800, 468, 420, 168, fill=PANEL, radius=0.05)
tb(s, 824, 486, 380, 26, [("零依赖启动", 17, True, TXT, 0, 1.3)])
code(s, 824, 522, 380, 90,
     ["$ python app.py 8321", "$ python main.py        # 命令行版", "$ python dbtool.py conflicts"], size=11)

# ---------------- 07 原文依据 ----------------
s = new_slide()
header(s, "每个结论，都能回到那一句原话", "06 / 创新点一", 7)
extracted = [("适用对象", "全体在校本科生"),
             ("截止时间", "2026-11-15 17:00"),
             ("所需材料", "项目计划书、商业计划书、路演 PPT")]
y = 156
for name, val in extracted:
    rect(s, 60, y, 700, 96, fill=PANEL, radius=0.06)
    tb(s, 82, y + 16, 200, 20, [(name, 11, False, MUTED, 0, 1.2)])
    tb(s, 82, y + 44, 620, 30, [(val, 16, True, TXT, 0, 1.25)])
    y += 112
tb(s, 60, 508, 700, 80, [
    ("字段不是凭空生成的——每一条都存了它在原文里的起止位置。",
     13.5, False, MUTED, 0, 1.6),
    ("点一下就能跳回去核对，错了立刻看得见。", 13.5, False, MUTED, 4, 1.6)])

rect(s, 800, 140, 420, 420, fill=PANEL, radius=0.04)
rect(s, 800, 140, 4, 420, fill=ACCENT)
tb(s, 826, 162, 370, 22, [("原文依据", 11, True, ACCENT, 0, 1.2)])
tb(s, 826, 196, 370, 210, [
    ("参赛团队须于", 13, False, MUTED, 0, 1.9),
    ("2026 年 11 月 15 日 17:00", 13, True, ACCENT, 0, 1.9),
    ("前登录竞赛管理系统完成报名，并将《项目计划书》电子版提交至邮箱。",
     13, False, MUTED, 0, 1.9)])
rect(s, 826, 470, 360, 1, fill=LINE)
tb(s, 826, 486, 370, 60, [("quote  ·  span_start  ·  span_end", 10.5, False, MUTED, 0, 1.5),
                          ("存的是位置，不是感想。", 12, True, TXT, 6, 1.5)])
tb(s, 60, 600, 700, 30, [("这一条，是回应“AI 会不会瞎编”的全部答案。", 16, True, ACCENT, 0, 1.3)])

# ---------------- 08 SQL 冲突 ----------------
s = new_slide()
header(s, "冲突，交给确定性规则", "07 / 创新点二", 8)
rect(s, 60, 140, 700, 470, fill=PANEL, radius=0.02)
code(s, 84, 164, 660, 420, [
    "-- 同日截止：跨通知才算冲突",
    "SELECT date(deadline) AS d",
    "FROM action_item",
    "WHERE deadline IS NOT NULL",
    "GROUP BY d",
    "HAVING COUNT(DISTINCT notice_id) >= 2;",
    "",
    "-- 截止密集：相邻截止日相隔 ≤ 3 天",
    "WITH days AS (",
    "  SELECT DISTINCT date(deadline) AS d",
    "  FROM action_item ORDER BY d",
    ")",
    "SELECT a.d, b.d FROM days a JOIN days b",
    "  ON julianday(b.d) - julianday(a.d) BETWEEN 1 AND 3;",
], size=12.5)
tb(s, 800, 148, 420, 40, [("为什么不用模型判断冲突", 18, True, TXT, 0, 1.3)])
notes = [("模型擅长读，不擅长下结论", "“两份通知撞期”是集合运算，不是语义理解"),
         ("同一个输入必须得同一个答案", "规则是确定的，演示三次结果一样"),
         ("错在哪一行能查", "结论由 SQL 得出，可复现、可审计")]
y = 208
for h, d in notes:
    rect(s, 800, y, 3, 56, fill=ACCENT)
    tb(s, 818, y - 2, 400, 24, [(h, 14, True, TXT, 0, 1.3)])
    tb(s, 818, y + 26, 400, 40, [(d, 12, False, MUTED, 0, 1.5)])
    y += 96
tb(s, 800, 520, 420, 60, [("抽取交给 AI，判定交给规则。", 16, True, ACCENT, 0, 1.4),
                          ("这是我们整套设计的底线。", 12.5, False, MUTED, 6, 1.4)])

# ---------------- 09 四层架构 ----------------
s = new_slide()
header(s, "四层，每层一句话能说清", "08 / 架构", 9)
tb(s, 60, 150, 300, 100, [("四层", 44, True, TXT, 0, 1.2), ("互不越界", 44, True, ACCENT, 0, 1.2)])
tb(s, 60, 320, 290, 240, [
    ("接口一冻结，五个人就能并行开发。", 13, False, MUTED, 0, 1.7),
    ("换模型、换前端、换数据库，都只动一层。", 13, False, MUTED, 6, 1.7)])
layers = [("抽取层", "通知文本 → 七字段 JSON", "规则版可替换为 LLM，输出结构不变", 800),
          ("存储层", "六张表 · SQLite", "通知 / 任务 / 材料 / 前置 / 依据 / 冲突", 760),
          ("判定层", "跨通知冲突检测", "纯 SQL，确定性，不依赖模型", 720),
          ("展示层", "清单 · 时间线 · 原文回跳", "网页与命令行共用同一份数据", 680)]
y = 146
for name, main, desc, w in layers:
    hot = name == "判定层"
    rect(s, 400, y, w, 96, fill=PANEL, radius=0.05, line=ACCENT if hot else None, lw=1.2)
    tb(s, 422, y + 18, 200, 22, [(name, 15, True, ACCENT if hot else TXT, 0, 1.2)])
    tb(s, 422, y + 46, w - 60, 22, [(main, 12, False, MUTED, 0, 1.4)])
    tb(s, 640, y + 46, w - 240, 34, [(desc, 10.5, False, MUTED, 0, 1.35)])
    y += 112

# ---------------- 10 六张表 ----------------
s = new_slide()
header(s, "六张表，回答六个问题", "09 / 数据模型", 10)
rows_data = [("notice", "这份通知从哪来、原文是什么"),
             ("action_item", "要做什么、何时截止、做完了吗"),
             ("material", "要交哪些材料、备齐了没有"),
             ("prerequisite", "动手之前必须先完成什么"),
             ("evidence", "这句话出自原文的哪个位置"),
             ("conflict", "哪些任务撞在了同一天")]
tbl_shape = s.shapes.add_table(len(rows_data) + 1, 3, I(60), I(146), I(1160), I(400))
table = tbl_shape.table
table.columns[0].width = I(240)
table.columns[1].width = I(600)
table.columns[2].width = I(320)
head = ["表名", "回答的问题", "为什么必须单独成表"]
for i, h in enumerate(head):
    cell = table.cell(0, i)
    cell.text = h
    cell.fill.solid()
    cell.fill.fore_color.rgb = PANEL
    for p in cell.text_frame.paragraphs:
        p.space_before = Pt(8)
        p.space_after = Pt(8)
        for r in p.runs:
            r.font.size = Pt(9.5)
            r.font.bold = True
            r.font.color.rgb = ACCENT
            r.font.name = CN
why = ["来源与出处", "一条通知拆成多个任务", "一任务多材料，逐项打勾", "执行顺序不能丢", "可校验的核心", "一次检测多组冲突"]
for ri, (name, q) in enumerate(rows_data, start=1):
    for ci, val in enumerate([name, q, why[ri - 1]]):
        cell = table.cell(ri, ci)
        cell.text = val
        cell.fill.solid()
        cell.fill.fore_color.rgb = BG if ri % 2 else PANEL
        for p in cell.text_frame.paragraphs:
            p.space_before = Pt(6)
            p.space_after = Pt(6)
            for r in p.runs:
                r.font.size = Pt(9.5)
                r.font.name = MONO if ci == 0 else CN
                r.font.color.rgb = TXT if ci == 0 else MUTED
tb(s, 60, 566, 700, 60, [("一张大表塞不下 1:N 关系——改一项材料状态就得重写整行。",
                          13, False, MUTED, 0, 1.6)])
tb(s, 800, 560, 420, 60, [("六张表，就是六个判断题。", 16, True, ACCENT, 0, 1.4)])

# ---------------- 11 边界 ----------------
s = new_slide()
header(s, "我们做不到什么", "10 / 边界", 11)
rect(s, 60, 146, 560, 470, fill=PANEL, radius=0.03)
tb(s, 88, 168, 500, 30, [("现在还做不到", 18, True, TXT, 0, 1.3)])
limits = [("抽取靠规则，句式变了会漏", "换成 LLM 后召回率上升，但仍需人工兜底"),
          ("只有 3 份样例，没有评测集", "拿 30–50 份真实通知标答案，量化准确率"),
          ("没有账号体系，是单人工具", "下一步接入登录，任务状态才能跟着人走")]
y = 214
for h, d in limits:
    rect(s, 88, y + 6, 4, 44, fill=LINE)
    tb(s, 106, y, 480, 24, [(h, 13.5, True, MUTED, 0, 1.3)])
    tb(s, 106, y + 30, 480, 40, [(d, 11.5, False, MUTED, 0, 1.5)])
    y += 108
rect(s, 650, 146, 570, 470, fill=BG, radius=0.03, line=ACCENT, lw=1.2)
tb(s, 678, 168, 500, 30, [("下一阶段怎么补", 18, True, ACCENT, 0, 1.3)])
fixes = [("评测集先行", "人工标注 50 份通知的七字段，作为回归基线"),
         ("规则 + 模型双跑", "两边结果不一致的样本，人工看一眼即可定位问题"),
         ("先做单校深用", "北邮的通知格式吃透，再谈复制到其他高校")]
y = 214
for h, d in fixes:
    rect(s, 678, y + 6, 4, 44, fill=ACCENT)
    tb(s, 696, y, 490, 24, [(h, 13.5, True, TXT, 0, 1.3)])
    tb(s, 696, y + 30, 490, 40, [(d, 11.5, False, MUTED, 0, 1.5)])
    y += 108
tb(s, 60, 632, 900, 26,
   [("把边界写在前面，比等评委问出来要好。", 13, True, MUTED, 0, 1.3)])

# ---------------- 12 路线图 ----------------
s = new_slide()
header(s, "从一间教室开始", "11 / 落地", 12)
tb(s, 60, 150, 320, 110, [("三个阶段", 40, True, TXT, 0, 1.2),
                        ("每一步都能单独验证", 22, True, ACCENT, 0, 1.2)])
tb(s, 60, 320, 300, 220, [
    ("不追求一开始就覆盖全校，", 13, False, MUTED, 0, 1.7),
    ("先把一个专业、一批通知做准，", 13, False, MUTED, 4, 1.7),
    ("再谈复制。", 13, False, MUTED, 4, 1.7)])
rect(s, 420, 400, 760, 2, fill=LINE)
nodes = [(470, "阶段一", "校内试用", "公开通知 + 手动上传\n验证抽取准确率", 26),
         (790, "阶段二", "账号与提醒", "任务状态、材料清单\n截止前推送", 34),
         (1110, "阶段三", "多校扩展", "覆盖更多高校\n接入小程序", 44)]
for x, tag, name, desc, d in nodes:
    rect(s, x - d / 2, 400 - d / 2, d, d, fill=ACCENT if d == 44 else PANEL,
         radius=0.5, line=ACCENT, lw=1.2)
    tb(s, x - 90, 300, 180, 20, [(tag, 11, True, ACCENT, 0, 1.2)], align=PP_ALIGN.CENTER)
    tb(s, x - 110, 320, 220, 26, [(name, 16, True, TXT, 0, 1.2)], align=PP_ALIGN.CENTER)
    tb(s, x - 120, 444, 240, 70, [(desc.split("\n")[0], 11.5, False, MUTED, 0, 1.5),
                                  (desc.split("\n")[1], 11.5, False, MUTED, 2, 1.5)],
       align=PP_ALIGN.CENTER)
tb(s, 420, 540, 760, 40, [("先把“准”做出来，再谈“快”和“全”。", 15, True, ACCENT, 0, 1.3)])

# ---------------- 13 结尾 ----------------
s = new_slide()
grid(s, 0, 0, 620, 720, step=72)
rect(s, 620, 0, 3, 720, fill=ACCENT)
tb(s, 90, 196, 480, 220, [("少漏", 88, True, TXT, 0, 1.15), ("一件事。", 88, True, ACCENT, 0, 1.15)])
tb(s, 94, 440, 500, 80, [("一个学生每学期错过多少机会，", 14, False, MUTED, 0, 1.7),
                        ("往往只差一条没读到的通知。", 14, False, MUTED, 0, 1.7)])
rect(s, 94, 546, 60, 2, fill=LINE)
tb(s, 94, 566, 520, 90, [("北京邮电大学 · 通知行动项团队", 13, True, TXT, 0, 1.4),
                        ("gitee.com/ms12331/notice-demo", 11.5, False, MUTED, 6, 1.4)])

out = r"C:\Users\weijinlin\WorkBuddy\2026-10-28-19-22-21\outputs\notice-demo\通知行动项-路演.pptx"
prs.save(out)
print("slides:", len(prs.slides))
print("layout issues:", issues if issues else "none")
print("saved:", out)
