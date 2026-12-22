# 校园通知行动项提取 · 最小可跑 Demo

> **仓库地址**
> Gitee（主仓库，国内直连，公开）：https://gitee.com/ms12331/notice-demo
> GitHub（公开镜像，内容与 Gitee main 同步）：https://github.com/MS12331/notice-demo
> 两个仓库均可匿名查看/克隆；上手步骤见 `docs/onboarding.md`。

一句话：**吃进通知文本 → 吐出七字段结构化结果 + 截止冲突，每条结果都带原文依据。**

这是「面向北邮学生的校园通知行动项提取与截止日期冲突检测系统」的核心引擎原型，
按内置样例可完整演示「导入 → 解析 → 冲突 → 原文回跳」链路；规则版面向固定表述，
真实通知的泛化抽取需升级到 LLM 版并经标注集评测。

## 运行

### 方式一：网页版（推荐，答辩直接演示这个）

```bash
python app.py          # 默认端口 8000，或 python app.py 8321
```

浏览器打开 `http://localhost:8000`，即可使用完整界面：
粘贴/上传多份通知 → **开始解析** → 查看七字段行动清单、时间冲突预警，
每个字段旁点「**原文**」可回跳到通知全文并高亮出处。

### 方式二：命令行版

```bash
python main.py              # 读取 notices/ 下所有 .txt
python main.py 你的通知目录   # 或指定目录
```

两个版本都只依赖 Python 标准库（3.8+），无需安装任何包、无需联网、无需 API Key。

## 文件结构

```
notice-demo/
├── start.cmd         ★ 双击式启动台（网页版 / 标注台 / CLI / 自测）
├── requirements.txt  零依赖声明（网页版仅用 Python 标准库）
├── app.py            Web 服务（stdlib HTTP，支持 PORT 环境变量与 0.0.0.0 绑定）
├── web/index.html    界面：导入 → 解析 → 行动清单 + 冲突 + 原文高亮
├── schema.sql        六表建表脚本（SQLite）
├── db.py             持久层：入库 / 回读 / 纯 SQL 冲突引擎（python db.py 自测）
├── notice.db         SQLite 数据库（首次解析后自动生成，不进 Git）
├── main.py           命令行入口：读取 → 冲突检测 → 控制台报告 + 导出 JSON
├── extractor.py      七字段抽取器（规则版）★ LLM 替换接缝在这里
├── dbtool.py         数据库操作台（list / week / conflicts / done / material / sql）
├── notices/          测试通知样例（三份，前两份同日截止，用于触发冲突）
├── tools/
│   ├── gh-tunnel.py  GitHub 域名被墙时的应急 HTTPS 隧道（不改 hosts）
│   └── review_app.py ★ Streamlit 标注台：逐字段核对抽取结果 → data/labels.csv
├── data/
│   └── labels.csv    标注台产出的评测集（标注后才生成，含原文+字段+人工修正值）
├── tests/            三层测试：extractor 7 + db 9 + app 11，共 27 项
├── docs/             学习路线、演示脚本、协作与部署等 10 篇文档
├── ppt/              路演 PPT 生成脚本与设计稿
└── action_items.json 命令行版运行产物：结构化结果 + 原文依据
```

## 数据库（页面数据已从数据库读）

`schema.sql` 六表，外键级联删除，`app.py` 启动后自动建库：

| 表 | 内容 | 对应字段 |
|---|------|---------|
| notice | 通知原文（含 raw_text） | 数据源 |
| action_item | 每个任务一条，含状态列 | 适用对象/任务/截止/入口 |
| material | 所需材料（prepared 可标记备齐） | 材料 |
| prerequisite | 前置条件 | 前置条件 |
| evidence | 原文依据（quote + span 起止 + item_index） | 各字段逐条回跳高亮 |
| conflict | 冲突快照（两两登记） | 第 7 字段 |

要点：
- **数据链路**：页面 → /api/extract → extractor 抽取 → 六表入库 → SQL 读回 → 页面渲染，**数据库是唯一事实来源**（notice.db 重启不丢）；`main.py` 是离线报告版，只输出报告与 JSON，不写数据库；
- **每条结果都带原文依据**：`evidence` 按 `(field, item_index)` 与每条材料、前置条件、任务逐条对应，span 切片与 quote 一致（办理入口受 `action_item` 单列结构限制，仅首条保留依据）；
- **冲突检测是纯 SQL**（`db.py` 的 `detect_conflicts_sql`）：同日截止要求 **跨通知**（`COUNT(DISTINCT notice_id) >= 2`），截止密集为相邻截止日 ≤ 3 天；删旧插新在同一事务内完成；
- **重复导入自动去重**：同文件名 + 同标题 + 同全文的通知，删旧插新（级联清理），反复解析不膨胀；
- 页面「**载入历史（数据库）**」按钮可恢复之前所有解析记录；
- 想直接看库：`sqlite3 notice.db "SELECT title, deadline FROM action_item JOIN notice ON notice.id=notice_id"`；
- `python db.py` 可跑持久层自测（不入正式库，用临时文件）。

## 怎么使用数据库（日常操作）

### 一键操作台 dbtool.py

```bash
python dbtool.py               # 帮助
python dbtool.py list          # 全部行动项（按截止时间排序，含材料进度）
python dbtool.py week          # 未来 7 天截止的
python dbtool.py conflicts     # 冲突检测
python dbtool.py notices       # 已入库通知
python dbtool.py stats         # 六表行数
python dbtool.py done 6        # 把第 6 条标记为已完成
python dbtool.py undone 6      # 改回待处理
python dbtool.py material 6    # 材料标记已备齐
python dbtool.py material 6 reset  # 撤销
python dbtool.py sql "SELECT ..."  # 任意 SQL
```

`list` 输出里的第一列就是 `action_item.id`，其他命令都吃这个 id。

### 四种使用方式

| 方式 | 适合谁 | 怎么用 |
|---|---|---|
| 页面 | 演示、日常看 | `python app.py` → 浏览器操作 |
| `dbtool.py` | 你（开发 / 答辩） | 上面那串命令，不用记 SQL |
| Python 代码 | 接新功能 | `from db import get_conn, load_items` |
| 图形化工具 | 想看得更直观 | 装 DB Browser for SQLite，打开 `notice.db` |

### 几条常用 SQL（复制即用）

```sql
-- 本月截止的任务，按时间排
SELECT n.title, a.task, a.deadline, a.status
FROM action_item a JOIN notice n ON n.id = a.notice_id
WHERE strftime('%Y-%m', a.deadline) = '2026-12'
ORDER BY a.deadline;

-- 还有哪些材料没备齐
SELECT n.title, m.name
FROM material m JOIN action_item a ON a.id = m.action_item_id
JOIN notice n ON n.id = a.notice_id
WHERE m.prepared = 0;

-- 每个截止日有几个任务（冲突的原始依据）
SELECT date(deadline) AS day, COUNT(*) AS n
FROM action_item WHERE deadline IS NOT NULL
GROUP BY day ORDER BY n DESC;

-- 查某个字段的原文出处
SELECT quote, span_start, span_end FROM evidence
WHERE action_item_id = 6 AND field = 'deadline';
```

## 七个字段在哪里实现

| # | 字段 | 实现位置 | 说明 |
|---|------|---------|------|
| 1 | 适用对象 | `extractor.py` `_extract_audience` | 「面向/对象为」句式 + 称谓行 |
| 2 | 需要完成的任务 | `_extract_tasks` | 动作动词 + 祈使关键词的句子 |
| 3 | 所需材料 | `_extract_materials` | 后缀词典 + 向左扩展修饰词 |
| 4 | 截止时间 | `_extract_deadline` | 日期正则 + 截止语义，无时刻默认 23:59 |
| 5 | 前置条件 | `_extract_prerequisites` | 「须先/方可/经审核/不得」句 |
| 6 | 办理入口 | `_extract_entry_points` | URL / 邮箱 / 地点 / 系统 |
| 7 | 多通知时间冲突 | `db.py` `detect_conflicts_sql`（CLI 侧另有 `main.py` `detect_conflicts`） | 同日截止 + 3 日内密集预警，纯 SQL |

每个字段输出 `{value, evidences: [{quote, span_start, span_end}]}` ——
`span_start/span_end` 指向原句在全文中的位置，前端可据此做**点击回跳高亮**。

## 测试与异常处理

```bash
python -m unittest discover tests -v    # 27 项：抽取 7 + 数据库 9 + 接口 11，全部通过
```

三层测试各管一段：`test_extractor.py` 测抽取字段与原文依据，
`test_db.py` 测六表存取、去重、级联删除、每条结果的原文依据、纯 SQL 冲突，
`test_app.py` 在真实端口起服务测所有接口（含坏请求 400、缺页面 500、跨域 OPTIONS）。
全部用临时 db / 临时目录，不碰正式的 `notice.db`。

两个启动兜底（异常不崩、给人话）：
- **端口被占用**：`python app.py 8000` 会依次尝试 8321、8322、8323，打印"端口已被占用，尝试下一个…"；
- **前端页面缺失**：启动即检查 `web/index.html`，缺失时打印提示并退出，不抛 `FileNotFoundError` 堆栈。

## 标注台：攒评测集（成员 D 的 Streamlit 练习）

标注台是**内部工具**，不动主网页、不碰数据库，只做一件事：把抽取结果铺出来，
人逐字段点「正确 / 有问题」，把修正值记进 `data/labels.csv`——这份 CSV 就是评测集。

```bash
pip install streamlit                    # 仅标注台需要；主网页仍零依赖
streamlit run tools/review_app.py        # 在项目根目录执行，浏览器自动打开
```

选样例 / 上传 / 粘贴 → 开始解析 → 逐字段核对：
点「✅ 正确」记一条 correct，点「❌ 有问题」前先在输入框改好值，记为 wrong + 人工修正值。
页面底部显示已标注条数，可下载 CSV。标注结果只写 `data/labels.csv`，不影响抽取器和数据库。

> 换 LLM 版抽取器后，用这份标注集算字段准确率，就有量化对比数据可讲了。

## 规则版 → LLM 版的升级路径（答辩话术）

当前规则版的定位是**离线可跑、结果稳定、零成本的原型**。它诚实的短板是召回率：
不认识的表述会漏抽。正式版的升级只需要一步——

把 `extractor.py` 里 `extract_action_item()` 的内部实现换成一次 LLM 调用
（提示词 + JSON Schema 约束输出），**返回的数据结构不变**，
下游（数据库、前端）一行代码都不用改。

配套的可靠性设计（回应「AI 不可靠」的质疑）：

- **抽取交给 AI，冲突交给规则** —— 冲突检测是确定性的排序分组，永远不出错；
- **每个字段带原文依据** —— 用户可以一眼核对 AI 抽得对不对；
- **低置信度转人工复核** —— LLM 版可加 `confidence` 字段，低于阈值不直接入库。

## 部署

双击 `start.cmd`（或桌面 `notice-demo.cmd`）即可选 `[1]` 启动网页版。
公网部署时 `app.py` 会读取 `PORT` 环境变量并绑定 `0.0.0.0`，前端接口自动走同源；
三级部署方案（本地 / 局域网 / 公网）与手机 4G 验收步骤见 `docs/deployment.md`。

> 接口目前无鉴权、CORS 全开，仅适合演示，请勿放入真实敏感数据。

## 答辩演示脚本建议

1. 打开 `notices/01` 和 `notices/02`，指出两份通知截止日都是 12 月 28 日（人眼要交叉比对才能发现）；
2. 运行 `python main.py`，机器几毫秒内给出行动清单并标出冲突；
3. 点开任意字段的 `evidences`，展示结果都能回溯到原文 —— **不是模型瞎编的**；
4. 讲升级路径：规则版 → LLM 版只换一个函数，架构不动。

完整 5 分钟讲稿见 `docs/demo-script.md`。
