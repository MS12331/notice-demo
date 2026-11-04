# 校园通知行动项提取 · 最小可跑 Demo

一句话：**吃进通知文本 → 吐出七字段结构化结果 + 截止冲突，每条结果都带原文依据。**

这是「面向北邮学生的校园通知行动项提取与截止日期冲突检测系统」的核心引擎原型，
答辩时可以现场喂一份真通知，实时演示。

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
├── app.py            本地 Web 服务（stdlib HTTP，零依赖）
├── web/index.html    可用版界面：导入 → 解析 → 行动清单 + 冲突 + 原文高亮
├── schema.sql        六表建表脚本（SQLite）
├── db.py             持久层：入库 / 回读 / 纯 SQL 冲突引擎（python db.py 自测）
├── notice.db         SQLite 数据库（首次解析后自动生成）
├── main.py           命令行入口：读取 → 冲突检测 → 控制台报告 + 导出 JSON
├── extractor.py      七字段抽取器（规则版）★ LLM 替换接缝在这里
├── notices/          测试通知样例（三份，前两份同日截止，用于触发冲突）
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
| evidence | 原文依据（quote + span 起止） | 全部字段的回跳高亮 |
| conflict | 冲突快照（两两登记） | 第 7 字段 |

要点：
- **数据链路**：页面 → /api/extract → extractor 抽取 → 六表入库 → SQL 读回 → 页面渲染，**数据库是唯一事实来源**（notice.db 重启不丢）；
- **冲突检测是纯 SQL**（`db.py` 的 `detect_conflicts_sql`）：同日截止要求 **跨通知**（`COUNT(DISTINCT notice_id) >= 2`），截止密集为相邻截止日 ≤ 3 天；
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
WHERE strftime('%Y-%m', a.deadline) = '2026-11'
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
| 7 | 多通知时间冲突 | `main.py` `detect_conflicts` | 同日截止 + 3 日内密集预警，纯规则 |

每个字段输出 `{value, evidences: [{quote, span_start, span_end}]}` ——
`span_start/span_end` 指向原句在全文中的位置，前端可据此做**点击回跳高亮**。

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

## 与数据库 Schema 的对应

之前设计的六张表可以由 `action_items.json` 直接灌入：

| JSON 字段 | 数据库表 |
|-----------|---------|
| (source_file, title) | `notice` |
| audience / tasks / deadline / entry_points | `action_item` |
| materials | `material` |
| prerequisites | `prerequisite` |
| evidences | `evidence`（含 span_start/span_end） |
| conflicts | `conflict` |

## 答辩演示脚本建议

1. 打开 `notices/01` 和 `notices/02`，指出两份通知截止日都是 11 月 15 日（人眼要交叉比对才能发现）；
2. 运行 `python main.py`，机器几毫秒内给出行动清单并标出冲突；
3. 点开任意字段的 `evidences`，展示结果都能回溯到原文 —— **不是模型瞎编的**；
4. 讲升级路径：规则版 → LLM 版只换一个函数，架构不动。
