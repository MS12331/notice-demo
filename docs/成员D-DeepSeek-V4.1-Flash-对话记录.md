# 对话记录｜成员 D × DeepSeek-V4.1-Flash（任务：网站与系统开发）

> **项目**：面向北邮学生的校园通知行动项提取与截止日期冲突检测系统
> **仓库**：GitHub 镜像 <https://github.com/MS12331/notice-demo>（主仓库 Gitee：<https://gitee.com/ms12331/notice-demo>）
> **对话双方**：成员 D（代号，计算机专业，网站与系统负责人）× DeepSeek-V4.1-Flash
> **记录形式**：对话录模式。每轮完整记录成员 D 的提示词、DeepSeek-V4.1-Flash 的思考过程与回复内容，并在轮末列出该轮输出的文件名称。
> **整理日期**：2026-12-23（2026-12-25 更新：新增第 12 轮，结题报告按教务模板套版）

---

## 一、成员 D 的职责与学习目标

**主要负责**：页面；文件上传；数据保存；模块整合；Git 仓库；本地运行；后期部署。

**需要学习**：① Python 函数和模块；② Streamlit；③ SQLite；④ 文件路径和异常处理；⑤ Git 分支和合并；⑥ 基础测试；⑦ 简单部署。

**仓库现状（对话发生时的代码基线）**：

| 文件 | 职责 |
|---|---|
| `app.py` | Web 服务（Python 标准库，零第三方依赖），四个接口 + 启动兜底 |
| `web/index.html` | 前端页面：导入 → 解析 → 行动清单 + 冲突预警 + 原文回跳高亮 |
| `extractor.py` | 七字段中前六字段的规则抽取器，LLM 升级接缝在 `extract_action_item()` |
| `schema.sql` / `db.py` | SQLite 六表建表脚本 / 持久层与纯 SQL 冲突引擎 |
| `dbtool.py` | 数据库命令行操作台（list / week / conflicts / done / material / sql） |
| `main.py` | 命令行离线报告版（不写数据库） |
| `tools/review_app.py` | Streamlit 标注台，产出评测集 `data/labels.csv` |
| `tests/` | 三层测试共 27 项（抽取 7 + 数据库 9 + 接口 11） |
| `docs/` | 学习路线、上手指南、Git 指南、部署方案、演示脚本等文档 |

## 二、提示词规范说明

本对话中成员 D 的每一条提示词均遵循统一结构，保证正式、完整、可独立执行：

1. **角色与背景**：说明自己的身份、项目与仓库、当前代码状态；
2. **任务目标**：本轮要完成的具体事项，一次只聚焦一个主题；
3. **约束条件**：技术边界（如主网页零依赖）、职责边界（不动他人模块）、兼容性要求；
4. **输出格式**：要求 DeepSeek-V4.1-Flash 按「步骤 → 代码/命令 → 解释」组织回答；
5. **验收标准**：给出可操作的检验方法，与 `docs/learning-plan.md` 的验收项对齐。

**对话轮次索引**：

| 轮次 | 主题 | 对应职责 | 对应学习点 | 主要涉及文件 |
|---|---|---|---|---|
| 1 | 项目认知与本地运行 | 本地运行、Git 仓库 | 综合入门 | 全仓库、`docs/onboarding.md` |
| 2 | Python 函数与模块 | 模块整合 | ① | `extractor.py`、`db.py`、`app.py` |
| 3 | SQLite 数据保存 | 数据保存 | ③ | `schema.sql`、`db.py`、`dbtool.py` |
| 4 | 文件路径与异常处理 | 页面、文件上传 | ④ | `app.py`、`main.py`、`web/index.html` |
| 5 | Streamlit 标注台 | 模块整合（内部工具） | ② | `tools/review_app.py`、`data/labels.csv` |
| 6 | Git 分支与合并 | Git 仓库 | ⑤ | `docs/git-guide.md`、`.gitignore` |
| 7 | 基础测试 | 模块整合质量保障 | ⑥ | `tests/` |
| 8 | 模块整合与 LLM 接缝 | 模块整合 | ①③⑥ 综合 | `app.py`、`extractor.py`、`db.py` |
| 9 | 简单部署 | 后期部署 | ⑦ | `app.py`、`docs/deployment.md` |
| 10 | 总验收与答辩演示 | 全部职责 | 全部 | `docs/demo-script.md` |
| 11 | 结题材料整理 | 文档与备案 | 综合 | 本对话记录、结题报告 |
| 12 | 结题报告按教务模板套版 | 文档与备案 | 综合 | 结题报告 Word（模板版）、图4-1 |

---

## 三、对话正文

### 第 1 轮｜项目认知与本地运行

**成员 D 的提示词：**

> 【角色与背景】我是「校园通知行动项提取与截止日期冲突检测系统」项目的成员 D，计算机专业，担任网站与系统负责人，负责页面、文件上传、数据保存、模块整合、Git 仓库、本地运行与后期部署。项目仓库为 <https://github.com/MS12331/notice-demo>（Gitee 主仓库 <https://gitee.com/ms12331/notice-demo>），核心链路是「通知文本 → 七字段结构化行动项 + 截止冲突检测，每条结果附原文依据」。我使用的操作系统是 Windows，已安装 Python 3.8 以上版本。
>
> 【任务目标】请你作为我的编程导师，协助我完成项目的首次本地运行，并建立对代码结构的整体认知。具体包括：（1）给出从克隆仓库到启动网页版的完整命令序列；（2）说明启动后如何在浏览器中验证「导入 → 解析 → 冲突 → 原文回跳」完整链路；（3）用一张职责表概述各核心文件的分工，使我明确后续维护的入手点。
>
> 【约束条件】主网页版必须保持零第三方依赖（仅 Python 标准库），不得建议我安装 Flask/FastAPI 等框架；国内网络环境下优先使用 Gitee 主仓库克隆。
>
> 【输出格式】请按「操作步骤 → 验证方法 → 结构说明」三部分组织回答，命令须可直接复制执行。
>
> 【验收标准】我在本机执行命令后，浏览器能打开系统页面，使用内置样例完成一次解析，看到两份同日截止通知触发的冲突预警，并能点击字段旁的「原文」回跳高亮。

**DeepSeek-V4.1-Flash 的思考过程：**

> 用户是系统负责人而非普通使用者，首次上手的目标是「跑起来 + 建立维护视角」，所以回答不能只给启动命令，还要给验证链路和文件职责表。仓库是零依赖的标准库实现，国内网络优先 Gitee 克隆，Windows 下另有 start.cmd 双击入口，两条路都要给。验证步骤应逐一对应四个接口（samples / extract / history / 页面），并落到「同日截止冲突 + 原文回跳」这两个项目卖点上。职责表要按「他负责什么」的视角组织，而不是简单罗列文件。不得建议引入 Web 框架，这是硬约束。

**DeepSeek-V4.1-Flash 的回复：**

好的，成员 D。首次上手建议按仓库 `docs/onboarding.md` 的路径走，三步完成。

**1. 克隆与启动**

```bash
# GitHub 开源仓库（源码、结题报告与对话记录见 docs/ 目录）
git clone https://github.com/MS12331/notice-demo.git
# 国内网络也可走 Gitee 主仓库（内容同步）：
# git clone https://gitee.com/ms12331/notice-demo.git
cd notice-demo

# 网页版（答辩演示用这个）：默认端口 8000
python app.py
# 或指定端口：python app.py 8321
```

Windows 下也可以直接双击 `start.cmd`，在启动台里选 `[1]` 网页版。两个入口都不需要安装任何第三方包、不需要联网、不需要 API Key。

**2. 浏览器验证完整链路**

打开 `http://localhost:8000`，依次确认：

1. 页面加载内置样例（`GET /api/samples` 读取 `notices/` 下三份 `.txt`）；
2. 点「开始解析」，前端把通知文本 POST 到 `/api/extract`，返回七字段行动清单；
3. `notices/01` 与 `notices/02` 的截止日同为 12 月 28 日，页面应出现「同日截止」冲突预警；
4. 点任意字段旁的「原文」，页面回跳到通知全文并高亮出处（数据来自 `evidence` 表的 `quote + span_start/span_end`）；
5. 刷新页面后点「载入历史（数据库）」，之前的解析记录仍在——说明数据已持久化到 `notice.db`。

**3. 代码结构职责表**

| 文件 | 你的维护视角 |
|---|---|
| `app.py` | 系统入口：`GET /`、`GET /api/samples`、`GET /api/history`、`POST /api/extract` 四个接口 + 启动兜底 |
| `web/index.html` | 你负责的「页面」与「文件上传」交互都在这里 |
| `extractor.py` | 前六字段规则抽取；`extract_action_item()` 是将来换 LLM 的唯一接缝 |
| `schema.sql` + `db.py` | 你负责的「数据保存」：六表结构 + 入库/读回/纯 SQL 冲突引擎 |
| `dbtool.py` | 日常查库操作台，不用记 SQL |
| `main.py` | 离线报告版，只输出报告与 JSON，不写数据库 |
| `tools/review_app.py` | Streamlit 标注台（第 5 轮专门做） |
| `tests/` | 27 项测试，改任何代码后先跑它 |

**验收对照**：完成上述 5 步即达标。若端口 8000 被占用，`app.py` 会自动依次尝试 8321、8322、8323 并打印提示——这个兜底机制我们在第 4 轮专门拆解。

**本轮输出文件：**

- 无新增文件（本轮为运行指导与结构说明）；涉及仓库文件：`README.md`、`docs/onboarding.md`、`start.cmd`。

---

### 第 2 轮｜Python 函数与模块

**成员 D 的提示词：**

> 【角色与背景】我是成员 D（网站与系统负责人）。上一轮已完成本地运行，确认网页版链路正常。本周的学习目标是 Python 函数与模块，我需要达到「能独立给抽取器加字段」的水平。仓库中 `extractor.py` 负责前六字段抽取，`db.py` 组织持久层函数，`app.py` 通过 `from db import get_conn, init_db, save_items, load_items, detect_conflicts_sql` 引入它们。
>
> 【任务目标】（1）请结合本仓库讲解三个问题：`_extract_deadline()` 这类「输入文本、输出结果」的纯函数有什么特征；`db.py` 如何把相关函数组织成一个模块并被 `app.py` 引入；`if __name__ == "__main__":` 为什么能保证 import `app.py` 时不会自动启动服务。（2）按照 `docs/learning-plan.md` 第 1 节练习，指导我给 `extractor.py` 新增「联系人」字段：在 `extract_action_item()` 返回值中加 key `contacts`，新写 `_extract_contacts(text, sents)`，用正则抓取「联系人：」「电话」「邮箱」后的内容。
>
> 【约束条件】不得改动其他六个字段的既有代码；新字段的输出结构必须与现有字段一致，即 `{value, evidences: [{quote, span_start, span_end}]}`，保证原文依据可回跳；`span_start/span_end` 切片必须与 `quote` 完全一致。
>
> 【输出格式】先讲清三个概念（各配仓库中的真实代码位置），再给出新增函数的完整示例代码与接入位置，最后说明验证步骤。
>
> 【验收标准】`python main.py` 输出的报告里出现「联系人」一行，且原有字段结果不变；`python -m unittest discover tests -v` 全部通过。

**DeepSeek-V4.1-Flash 的思考过程：**

> 三个概念必须落在仓库真实代码上，不能讲抽象教程：纯函数对应 `_extract_deadline`，模块组织对应 `db.py` 的函数集合与 `app.py` 的 from-import，`__main__` 守卫要联系 `test_app.py` 能引入 app 模块自起服务这一事实。新增字段的关键是守住 `{value, evidences}` 契约：用 `re.finditer` 拿匹配偏移，`m.start()/m.end()` 天然满足 span 与 quote 一致。还要提醒边界——本轮只动抽取与报告层，入库是下一轮 SQLite 的事，避免用户顺手改库破坏「一次只做一件事」。示例代码标注为建议稿，接入前需与抽取器现有风格核对。

**DeepSeek-V4.1-Flash 的回复：**

**1. 三个概念，落在仓库真实代码上**

- **纯函数**：`extractor.py` 的 `_extract_deadline(text, sents)` 只依赖入参、不读写文件和网络、不修改全局状态，同样的输入永远得到同样的输出。这是它可测试、可替换（将来换 LLM）的根本原因。每个字段函数都返回统一结构 `{value, evidences}`，`evidences` 里的 `span_start/span_end` 是相对全文的字符偏移。
- **模块组织**：`db.py` 把 `get_conn / init_db / save_items / load_items / detect_conflicts_sql` 等围绕「数据库」这一职责的函数放在一个文件里，对外只暴露这几个名字。`app.py` 顶部的 `from db import ...` 就是模块复用——你改 `db.py` 内部实现，只要函数签名不变，`app.py` 一行都不用动。
- **`__main__` 守卫**：Python 直接运行 `python app.py` 时 `__name__ == "__main__"`，执行 `main()` 启动服务；而 `import app` 时 `__name__ == "app"`，守卫内的代码不执行。这就是测试能在 `test_app.py` 里引入 app 模块、自己控制起停服务的原因。

**2. 新增「联系人」字段（示例代码，接入前请与抽取器现有风格核对）**

在 `extractor.py` 中新增：

```python
import re

def _extract_contacts(text, sents):
    """抓取「联系人：」「电话」「邮箱」后的内容，输出结构与其余字段一致。"""
    results = []
    pattern = re.compile(r"(?:联系人|联系电话|电话|邮箱)[：:]\s*([^\s，。；,;]+)")
    for m in pattern.finditer(text):
        results.append({
            "value": m.group(1),
            "evidences": [{
                "quote": m.group(0),
                "span_start": m.start(),
                "span_end": m.end(),
            }],
        })
    return results
```

在 `extract_action_item()` 的返回字典中追加一行（不动其他 key）：

```python
"contacts": _extract_contacts(text, sents),
```

若 `main.py` 的报告是按字段遍历输出的，确认其字段列表包含 `contacts`；如是硬编码字段名，则在报告处补一行「联系人」。

**3. 验证步骤**

```bash
python main.py                          # 报告应出现「联系人」行，其余字段不变
python -m unittest discover tests -v    # 27 项既有测试必须全绿
```

**验收对照**：两条命令的结果即验收标准。注意：`contacts` 目前只在抽取与报告层，若将来要入库，需要同步改 `schema.sql`、`db.py` 的 save/load——那是第 3 轮 SQLite 的内容，本轮不要顺手改库，保持一次只做一件事。

**本轮输出文件：**

- `extractor.py`（修改建议稿：新增 `_extract_contacts()` 函数与 `contacts` 字段键）。

---

### 第 3 轮｜SQLite 数据保存

**成员 D 的提示词：**

> 【角色与背景】我是成员 D，负责系统的数据保存。仓库的数据链路为：页面 → `/api/extract` → `extractor` 抽取 → 六表入库 → SQL 读回 → 页面渲染，数据库是唯一事实来源。`schema.sql` 定义六张表（notice、action_item、material、prerequisite、evidence、conflict），外键级联删除；`db.py` 提供 `save_items / load_items / detect_conflicts_sql`；`dbtool.py` 是命令行操作台。重复导入按「同文件名 + 同标题 + 同全文」删旧插新。
>
> 【任务目标】（1）带我读懂六表关系，并手打三条查询理解 JOIN 与条件过滤：全部行动项及其通知标题、指定截止日的任务计数、deadline 字段的原文依据。（2）按照学习路线练习 B，指导我给任务加「优先级」列：`schema.sql` 的 `action_item` 增加 `priority TEXT DEFAULT '普通'`，`db.py` 的 `save_items` 写入、`load_items` 读出，`dbtool.py list` 增加一列显示。（3）说明对已有 `notice.db` 的两种处理方式（删库重建 / `ALTER TABLE`）及各自适用场景。
>
> 【约束条件】冲突检测必须保持纯 SQL 实现（`detect_conflicts_sql`），不得改成 Python 逻辑；删旧插新须保持在同一事务内；`notice.db` 不进 Git。
>
> 【输出格式】先给六表关系说明与三条 SQL，再按「schema → save → load → dbtool」四步给出修改要点与关键代码，最后给出验证命令。
>
> 【验收标准】`python dbtool.py list` 能看到「优先级」列且默认值为「普通」；`python db.py` 持久层自测通过；`python -m unittest discover tests -v` 全绿。

**DeepSeek-V4.1-Flash 的思考过程：**

> 先讲清六表关系链与两种外键策略（子表 CASCADE、conflict SET NULL），这是「删旧插新不膨胀」的原理，用户理解了关系才能安全改表。三条 SQL 直接用学习路线原文，覆盖 JOIN、条件计数、evidence 查询。加列的核心口诀是「改三处 + 显示一处」：schema、save_items、load_items、dbtool。已有库的处理要分场景：开发期删库重建最省事，有真实数据必须 ALTER TABLE 增量迁移。最后必须提醒冲突判定的两条规则（同日跨通知、≤3 天密集）不可顺手改动，守住纯 SQL 约束。

**DeepSeek-V4.1-Flash 的回复：**

**1. 六表关系与三条必读 SQL**

关系链：`notice (1) → (N) action_item (1) → (N) material / prerequisite / evidence`；`conflict` 登记两两行动项的冲突快照，外键 `ON DELETE SET NULL`，其余子表 `ON DELETE CASCADE`——删一份通知，其行动项、材料、依据全部级联清理，这是「删旧插新不膨胀」的基础。

```sql
-- ① 全部行动项 + 所属通知标题（JOIN 的典型用法）
SELECT n.title, a.task, a.deadline
FROM action_item a JOIN notice n ON n.id = a.notice_id;

-- ② 指定截止日的任务数（冲突的原始依据）
SELECT COUNT(*) FROM action_item WHERE date(deadline) = '2026-12-28';

-- ③ deadline 字段的原文出处（回跳高亮的数据源）
SELECT quote FROM evidence WHERE field = 'deadline' LIMIT 3;
```

用 `python dbtool.py sql "..."` 执行即可，不必装 sqlite3 命令行。

**2. 加「优先级」列：记住改三处 + 显示一处**

- **schema.sql**：`action_item` 表定义中加 `priority TEXT DEFAULT '普通'`；
- **db.py `save_items`**：INSERT 语句补上 `priority` 列（新解析默认写 `'普通'`）；
- **db.py `load_items`**：SELECT 与返回字典补上 `priority`，页面才能读到；
- **dbtool.py `list`**：输出行追加优先级列。

对已有库的两种处理：

```sql
-- 方式 A：开发期最省事——删掉 notice.db，app.py 启动时按新 schema 自动重建
-- 方式 B：库里已有要保留的数据时，用增量迁移
ALTER TABLE action_item ADD COLUMN priority TEXT DEFAULT '普通';
```

开发演示期推荐 A（数据可重新解析生成）；一旦有真实标注/使用数据，必须用 B。

**3. 验证**

```bash
python db.py                            # 持久层自测（临时库，不碰正式 notice.db）
python dbtool.py list                   # 应出现「优先级」列，默认「普通」
python -m unittest discover tests -v    # 27 项全绿
```

**验收对照**：三条命令通过即达标。提醒一点：`detect_conflicts_sql` 的「同日截止」要求跨通知（`COUNT(DISTINCT notice_id) >= 2`），「截止密集」为相邻截止日 ≤ 3 天，改库结构时不要动这两条判定逻辑。

**本轮输出文件：**

- `schema.sql`、`db.py`、`dbtool.py`（「优先级」列修改建议稿：建表、写入、读出、展示四处要点与 ALTER TABLE 迁移语句）。

---

### 第 4 轮｜文件路径与异常处理

**成员 D 的提示词：**

> 【角色与背景】我是成员 D，负责页面与文件上传。系统要在其他同学的电脑和答辩现场运行，路径写死、编码未处理是最常见的「我这能跑」事故。仓库中 `app.py` 使用 `BASE = Path(__file__).resolve().parent` 定位项目根目录；`create_server()` 已实现端口占用时依次尝试 8321、8322、8323；`check_page()` 在启动前检查 `web/index.html` 是否就位；前端上传用 `readAsText(f, 'utf-8')` 读取文件。
>
> 【任务目标】（1）解释为什么必须用 `Path(__file__).resolve().parent` 而不能写死绝对路径，以及 `pathlib` 相比字符串拼接路径的优势。（2）带我逐行读懂 `create_server()` 捕获 `OSError` 的兜底逻辑，并说明部署时为什么要传 `fallback_ports=()`。（3）说明 `web/index.html` 缺失时「打印人话并退出」与「抛 FileNotFoundError 堆栈」两种处理对用户的差别。（4）分析上传 GBK 编码 txt 时前端按 UTF-8 读取会发生什么，给出编码判断与兜底思路。
>
> 【约束条件】兜底逻辑不得改变正常路径的行为；错误提示必须是面向用户的中文说明，不允许把堆栈直接甩给使用者；不引入第三方编码检测库。
>
> 【输出格式】按四个任务分节，每节先讲原理再对应仓库代码，最后给出我可以亲手做的破坏性验证步骤。
>
> 【验收标准】故意把 `web` 文件夹改名后启动服务，得到友好提示而不是崩溃堆栈；故意占用 8000 端口后启动，服务自动换端口并打印说明；恢复后一切正常。

**DeepSeek-V4.1-Flash 的思考过程：**

> 四个问题都指向同一主题：程序要在别人的电脑上跑。路径部分讲「相对文件自身而非运行目录」，pathlib 的跨平台与自带方法是加分点。端口兜底要强调捕获的异常类型必须是 OSError（端口占用的真实异常），并解释部署禁用备选端口的原因——平台只暴露 PORT，换端口等于不可达，宁可失败也不能假成功。页面缺失对比「人话 vs 堆栈」的用户体验差异，指出启动前与运行中两道防线。GBK 问题要诚实：errors="replace" 只保证不崩，乱码仍会进抽取，正解是提示转码；标准库内兜底用 try utf-8 → gbk。最后给三个可亲手做的破坏性验证，与学习路线验收项一一对应。

**DeepSeek-V4.1-Flash 的回复：**

**1. 路径：相对「文件自身」而不是相对「运行目录」**

`Path(__file__).resolve().parent` 的含义是：取当前文件（`app.py`）的绝对路径，再取其所在目录。这样无论用户从哪个目录执行 `python C:\某处\notice-demo\app.py`，`WEB_DIR = BASE / "web"`、`NOTICE_DIR = BASE / "notices"` 都指向正确位置。写死 `C:\Users\...` 或依赖 `os.getcwd()` 都会在别人电脑上立刻失效。`pathlib` 的 `/` 运算符自动处理 Windows 反斜杠与 POSIX 斜杠差异，`is_file()`、`glob("*.txt")`、`read_text(encoding="utf-8")` 都是自带方法，比字符串拼接安全得多。

**2. 端口兜底：捕获的必须是 `OSError`**

```python
for port in (preferred_port,) + tuple(p for p in fallback_ports if p != preferred_port):
    try:
        server = ThreadingHTTPServer((host, port), Handler)
        return server, server.server_address[1]   # port=0 时以实际绑定端口为准
    except OSError:
        print(f"端口 {port} 已被占用，尝试下一个…")
return None, None
```

端口被占用时底层抛的是 `OSError`（不是 `ValueError` 之类），捕获它才能精准兜底。部署时传 `fallback_ports=()` 的原因：平台只暴露注入的 `PORT` 一个端口，若擅自换到 8321，外网根本访问不到——宁可启动失败报错，也不能「看似启动成功实则不可达」。

**3. 页面缺失：给人话，不给堆栈**

`check_page()` 在 `main()` 最前面执行，缺失时打印「请把 web 文件夹放回项目目录（可能是改名或误删了）」并直接 return；运行中 `GET /` 也有第二道防线，返回 500 + `{"error": "前端页面 web/index.html 缺失，请恢复该文件"}`。对答辩现场而言，一句能照做的提示远比一屏红色堆栈体面，也避免服务带着坏状态运行。

**4. GBK 上传：乱码的根源与兜底**

前端 `readAsText(f, 'utf-8')` 假定 UTF-8；GBK 文件的中文字节序列按 UTF-8 解码会产生替换字符（乱码），抽取器随之抽不到任何字段。标准库内的兜底思路：后端解码时 `try utf-8 → except UnicodeDecodeError → 尝试 gbk`，两者都失败则明确报「无法识别文件编码，请另存为 UTF-8 后重试」；`tools/review_app.py` 目前用 `errors="replace"` 保证不崩，但乱码仍会进抽取，属于「不崩但结果不可用」，提示用户转码才是正解。

**破坏性验证（亲手做一遍）**

```bash
# ① 把 web 改名 → 启动应打印友好提示；改回来再启动应正常
# ② 先开一个 python app.py 占住 8000，再开一个 → 应打印「端口 8000 已被占用，尝试下一个…」并在 8321 启动
# ③ 用记事本把一份样例另存为 ANSI(GBK) 上传 → 观察乱码，再转存 UTF-8 对比
```

**验收对照**：①② 的现象与学习路线验收项完全一致；③ 是加分项，答辩被问「传乱码文件怎么办」时你就有实测答案。

**本轮输出文件：**

- 无新增文件（本轮为机制解读与验证步骤设计）；涉及仓库文件：`app.py`、`main.py`、`web/index.html`。

---

### 第 5 轮｜Streamlit 标注台

**成员 D 的提示词：**

> 【角色与背景】我是成员 D。本周学习 Streamlit。项目当前最缺的是评测集：规则版抽取器面向固定表述，真实通知的泛化能力需要升级到 LLM 版并用标注集评测。仓库已规划内部工具 `tools/review_app.py`（Streamlit 标注台），要求：上传/粘贴/样例三选一 → 调 `extract_action_item()` → 逐字段核对，点「正确」记 correct，点「有问题」先把人工修正值填入输入框再记 wrong，全部追加到 `data/labels.csv`。
>
> 【任务目标】（1）说明 Streamlit 在本项目的定位取舍：为什么主演示页保留零依赖的标准库网页，Streamlit 只做内部工具。（2）给出标注台的完整实现方案：`st.file_uploader` 上传 txt、`st.session_state` 缓存解析结果避免每次交互重算、`st.columns` 并排展示抽取值与修正输入框、`st.download_button` 下载 CSV。（3）说明 `append_label()` 的写入细节：目录自动创建、新文件写表头、`utf-8-sig` 编码的原因。（4）明确职责边界：标注台只写 `data/labels.csv`，不动主网页、不碰数据库；第 7 字段「跨通知冲突」由 SQL 引擎确定性判定，不属于单份通知的标注对象。
>
> 【约束条件】仅标注台允许安装 streamlit（`pip install streamlit`），主网页保持零依赖；`tools/` 下脚本导入根目录 `extractor` 前须用 `sys.path.insert(0, str(BASE))` 处理搜索路径；CSV 表头固定为 time、source、field、original、corrected、verdict、quote、raw_text。
>
> 【输出格式】先讲取舍，再按「纯逻辑函数 → 界面组装 → 运行命令」给出方案与关键代码，最后给出验收步骤。
>
> 【验收标准】在项目根目录执行 `streamlit run tools/review_app.py` 浏览器能打开；标注 5 条后 `data/labels.csv` 恰好新增 5 行（不含表头）；页面底部「已标注条数」同步更新。

**DeepSeek-V4.1-Flash 的思考过程：**

> 先回答「为什么不用 Streamlit 重写主页面」：零依赖是答辩现场任何电脑能跑的保障，Streamlit 的价值在半天做出内部工具，取舍表要讲清。实现方案分纯逻辑层与界面层：纯逻辑（field_items / append_label / count_labels）不依赖 streamlit，便于单测；界面层的关键坑是 Streamlit 每次交互整页重跑，必须用 session_state 缓存解析结果。两个细节要讲透：utf-8-sig 带 BOM 让 Excel 打开中文不乱码；sys.path.insert 解决 tools/ 子目录导入根目录模块。职责边界必须显式声明：只写 labels.csv，冲突字段不在标注范围。验收用「标 5 条 = 5 行」这种可数指标。

**DeepSeek-V4.1-Flash 的回复：**

**1. 取舍：别为了学框架重写能跑的东西**

| | 现有网页（stdlib） | Streamlit |
|---|---|---|
| 依赖 | 零依赖，任何有 Python 的电脑能跑 | 需 `pip install streamlit` |
| 定制 | 完全自定义（现深色荧光绿风格） | 受框架限制，偏数据工具风 |
| 速度 | 慢（手写 HTML/CSS/JS） | 极快 |
| 定位 | **正式演示页** | **内部工具、标注台、快速原型** |

结论：主页面不动，Streamlit 半天做出标注台，同时解决「学 Streamlit」和「项目缺评测集」两件事。

**2. 实现方案（仓库 `tools/review_app.py` 已按此落地，以下为关键结构）**

纯逻辑层（不依赖界面，便于单测）：

```python
BASE = Path(__file__).resolve().parent.parent   # tools/ 的上一级即项目根
sys.path.insert(0, str(BASE))
from extractor import extract_action_item

def field_items(result, key):
    """deadline 是单个 dict，其余是 list——抹平差异统一成列表。"""
    v = result.get(key)
    if not v: return []
    return [v] if isinstance(v, dict) else v

def append_label(source, field, original, corrected, verdict, quote, raw_text):
    LABELS_DIR.mkdir(parents=True, exist_ok=True)      # 目录不存在自动建
    is_new = not LABELS_CSV.exists()
    with LABELS_CSV.open("a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADER)
        if is_new: writer.writeheader()                # 仅新文件写表头
        writer.writerow({...})
```

界面层要点：

- `st.radio` 三选一数据源；上传用 `st.file_uploader("选择一个 .txt 通知", type=["txt"])`，读取用 `uploaded.read().decode("utf-8", errors="replace")` 保证不崩；
- 点「开始解析」才调抽取器，结果存 `st.session_state["review_result"]`——Streamlit 每次交互整页重跑，不缓存就会反复重算；
- 六个可标注字段（audience/tasks/materials/deadline/prerequisites/entry_points）逐条用 `st.columns([3, 2])` 左展示抽取值与原文依据、右放 `st.text_input` 修正框；「✅ 正确」「❌ 有问题」两个按钮分别以 correct / wrong + 修正值调 `append_label`；
- 底部 `st.metric("已标注条数", count_labels())` + `st.download_button` 下载 CSV；
- 页面用 `st.info` 明示：第 7 字段冲突由 `db.py` SQL 引擎判定，不在标注范围。

**3. 两个细节为什么重要**

- `utf-8-sig`：带 BOM 的 UTF-8，Excel 双击打开中文不乱码——评测集是要给人看的；
- `sys.path.insert`：`streamlit run tools/review_app.py` 时脚本目录是 `tools/`，不加根目录就 `import extractor` 失败。

**4. 运行与验收**

```bash
pip install streamlit                 # 仅标注台需要
streamlit run tools/review_app.py     # 必须在项目根目录执行
```

标注 5 条 → `data/labels.csv` 新增 5 行、底部计数为 5，即验收通过。这份 CSV 就是评测集：换 LLM 版抽取器后，用它逐字段算准确率，规则版 vs LLM 版就有了量化对比数据。

**本轮输出文件：**

- `tools/review_app.py`（实现方案与关键代码：纯逻辑层 + 界面层）；
- `data/labels.csv`（标注运行后生成的评测集，表头 time/source/field/original/corrected/verdict/quote/raw_text）。

---

### 第 6 轮｜Git 分支与合并

**成员 D 的提示词：**

> 【角色与背景】我是成员 D，五人团队的 Git 仓库负责人。仓库主分支为 main，Gitee 为主仓库、GitHub 为同步镜像；`notice.db` 等运行产物已在 `.gitignore` 中排除。我已在本地完成「优先级」列的修改（涉及 `schema.sql`、`db.py`、`dbtool.py`），准备走正式的分支流程合入。
>
> 【任务目标】（1）给出从建分支 `feature/priority` 到提交、推送、开 PR、评审合并的完整命令与操作序列，提交信息须符合约定式规范。（2）指导我故意制造一次合并冲突并解决：在 main 与分支上修改 `README.md` 同一行，合并后手动解决，再跑 `python main.py` 确认系统可用。（3）用对照表讲清 `git restore`、`git reset --soft`、`git revert` 三者的区别与适用场景。（4）说明哪些文件绝不能进 Git（运行产物、数据库、标注中间产物），以及双人同时改同一文件时的协作约定。
>
> 【约束条件】不得直接在 main 上提交功能代码；合并前必须本地测试全绿；解决冲突后不得残留冲突标记；不使用的历史命令不得包含 `--force` 推送。
>
> 【输出格式】按「分支流程 → 冲突演练 → 三命令对照 → 仓库卫生」四节组织，命令可直接复制。
>
> 【验收标准】我能不看文档回答：现在在哪个分支、有没有未提交改动、怎么回到上一个版本；PR 合并后 `python -m unittest discover tests -v` 全绿。

**DeepSeek-V4.1-Flash 的思考过程：**

> 用户是仓库负责人，流程要正式：先同步 main 再建分支，合并前测试全绿是底线，提交信息用约定式前缀。冲突演练按学习路线要求「故意制造」：两分支改 README 同一行，展示三组冲突标记，强调删干净标记后必须跑测试才算解决完。三个后悔药用对照表讲清作用对象（工作区/暂存区/历史）与场景。仓库卫生要点：notice.db 等运行产物不进 Git，labels.csv 是否入库由团队约定且注意敏感原文；协作约定落在分工边界 + 小步提交 + 勤 pull。自查三问对应用户的验收标准。全程不出现 --force。

**DeepSeek-V4.1-Flash 的回复：**

**1. 正式分支流程（配合仓库 `docs/git-guide.md`）**

```bash
git checkout main && git pull            # 先同步 main
git checkout -b feature/priority         # 建功能分支

# ……完成优先级列修改后……
python -m unittest discover tests -v     # 合并前测试必须全绿
git add schema.sql db.py dbtool.py
git commit -m "feat(db): action_item 增加 priority 列并贯通读写与展示"
git push -u origin feature/priority
# 在 Gitee/GitHub 上开 PR → 队友评审 → 合并进 main → 本地：
git checkout main && git pull
```

提交信息用 `feat/fix/docs/test` 前缀，一眼看出改动性质；一个分支只做一件事。

**2. 故意制造冲突并解决（学习路线要求的演练）**

```bash
# 在 feature 分支改 README.md 第 1 行并提交；切回 main 改同一行并提交
git checkout main
git merge feature/priority               # 此时报 CONFLICT
```

打开 `README.md`，会看到：

```text
<<<<<<< HEAD
main 上的那一行
=======
feature 分支上的那一行
>>>>>>> feature/priority
```

人工决定保留内容（或两者融合），**删干净三组标记**，然后：

```bash
git add README.md
git commit                               # 完成合并提交
python main.py                           # 确认系统仍能跑
python -m unittest discover tests -v     # 全绿才算解决完
```

冲突不可怕，不会解决才可怕——解决后必须跑测试，这是仓库负责人的底线。

**3. 三个「后悔药」对照**

| 命令 | 作用 | 典型场景 |
|---|---|---|
| `git restore <file>` | 丢弃工作区未提交的修改 | 改乱了还没 commit，想恢复原样 |
| `git reset --soft HEAD~1` | 撤销最近一次 commit，改动保留在暂存区 | commit 信息写错/漏文件，想重新提交 |
| `git revert <commit>` | 生成一个反向提交抵消历史改动 | 已推送的提交有问题，安全回退不改写历史 |

**4. 仓库卫生与协作约定**

- 不进 Git：`notice.db`（运行产物，首次解析自动生成）、`__pycache__/`、临时导出文件——`.gitignore` 已排除，新增运行产物时记得补；
- `data/labels.csv` 是标注成果（评测集），是否入库由团队约定，入库前确认不含敏感通知原文；
- 双人改同一文件：先沟通分工边界（如一人改 `extractor.py`、一人改 `db.py`），小步提交、勤 pull，冲突面自然小；
- 自查三问：`git branch --show-current`（在哪）、`git status`（有无未提交）、`git log --oneline -5`（怎么回去）。

**验收对照**：完成一次真实 PR 合并 + 一次冲突演练 + 三问对答如流，即达到学习路线第 5 节验收。

**本轮输出文件：**

- 无新增文件（本轮为 Git 命令序列与协作规范）；涉及仓库文件：`README.md`（冲突演练）、`.gitignore`、`docs/git-guide.md`。

---

### 第 7 轮｜基础测试

**成员 D 的提示词：**

> 【角色与背景】我是成员 D。仓库 `tests/` 已有三层测试共 27 项：`test_extractor.py` 7 项测抽取字段与原文依据，`test_db.py` 9 项测六表存取、去重、级联删除与纯 SQL 冲突，`test_app.py` 11 项在真实端口起服务测全部接口（含坏请求 400、缺页面 500、跨域 OPTIONS）。全部使用临时数据库/临时目录，不碰正式 `notice.db`。我即将修改抽取规则，需要测试保障不改坏既有功能。
>
> 【任务目标】（1）讲解 unittest 的基本结构：TestCase、断言方法、`python -m unittest discover tests -v` 的发现机制。（2）以学习路线中的三个用例为范本讲解：带时刻的截止（`2026年11月15日17:00` → `2026-11-15 17:00`）、无时刻默认 23:59、evidence 的 span 切片与 quote 一致。（3）指导我做一次「变异验证」：故意把默认时刻改成 22:00，观察测试失败，再改回来。（4）说明为什么测试必须用临时库，以及我新增「联系人」字段后应补哪几类用例。
>
> 【约束条件】只用标准库 unittest，不引入 pytest 等第三方框架；测试不得读写正式 `notice.db` 与 `data/labels.csv`；接口测试起的服务必须在用例结束后关闭。
>
> 【输出格式】按「结构讲解 → 范本用例 → 变异验证 → 新增用例清单」组织，代码完整可运行。
>
> 【验收标准】`python -m unittest discover tests -v` 全绿；变异后能指出具体失败的用例与断言差异；恢复后再次全绿。

**DeepSeek-V4.1-Flash 的思考过程：**

> 用户已有 27 项测试基线，讲解要从「 discover 如何发现用例」入手而不是从零教 unittest。三个范本用例直接用学习路线原文：带时刻、默认 23:59、span 与 quote 一致——第三个是「原文依据」承诺的守门员，要点明。变异验证是本轮的教学高潮：改默认时刻为 22:00 → 精确指出哪个用例失败、期望与实际差在哪 → 改回，让用户体会测试的价值。临时库原则联系答辩场景（库里出现测试数据就尴尬了）。新增 contacts 字段补三类用例：正常抽取、原文依据一致、无联系人负例。

**DeepSeek-V4.1-Flash 的回复：**

**1. unittest 最小结构**

```python
import unittest
from extractor import extract_action_item

class TestExtract(unittest.TestCase):
    def test_deadline_with_time(self):
        r = extract_action_item("请于2026年11月15日17:00前提交材料。", "t.txt")
        self.assertEqual(r["deadline"]["value"], "2026-11-15 17:00")
```

`discover tests` 会自动找 `tests/` 下所有 `test_*.py`，收集 `TestCase` 子类里 `test_` 开头的方法；`-v` 逐项打印结果。断言失败会精确显示「期望 vs 实际」，这就是定位回归 bug 的第一手信息。

**2. 三个范本用例（学习路线原文）**

```python
def test_deadline_default_time(self):
    r = extract_action_item("请于2026年11月15日前提交材料。", "t.txt")
    self.assertEqual(r["deadline"]["value"], "2026-11-15 23:59")

def test_evidence_span_matches_quote(self):
    text = "面向全体本科生，请于2026年11月15日17:00前报名。"
    r = extract_action_item(text, "t.txt")
    ev = r["deadline"]["evidences"][0]
    self.assertEqual(text[ev["span_start"]:ev["span_end"]], ev["quote"])
```

第三个用例是「原文依据」承诺的守门员：span 切片必须与 quote 逐字一致，前端回跳高亮才不会错位。

**3. 变异验证（体会测试的价值）**

把 `extractor.py` 中无时刻的默认值从 `23:59` 改成 `22:00`，跑：

```bash
python -m unittest discover tests -v
# test_deadline_default_time FAILED：期望 '2026-11-15 23:59'，实际 '2026-11-15 22:00'
```

改回 `23:59`，再跑全绿。这一刻你就明白：改抽取规则时，是测试而不是肉眼在替你守住其余字段。

**4. 临时库原则与新增用例清单**

`test_db.py` 用临时文件建库、`test_app.py` 用临时目录起服务，测完即弃——否则测试会污染演示数据，答辩时库里出现一堆「测试通知」就尴尬了。你新增 `contacts` 字段后至少补三类用例：

1. 正常抽取：含「联系人：张三 电话：138…」的文本能抽出值；
2. 原文依据：`text[span_start:span_end] == quote`；
3. 无联系人文本：返回空列表且不抛异常（负例）。

**验收对照**：全绿 → 变异失败 → 恢复全绿，三步走完即达标。此后养成习惯：**任何 PR 合并前先跑 27+ 项测试**。

**本轮输出文件：**

- `tests/test_extractor.py`（新增用例建议稿：contacts 正常抽取、原文依据一致、无联系人负例三类）。

---

### 第 8 轮｜模块整合与 LLM 升级接缝

**成员 D 的提示词：**

> 【角色与背景】我是成员 D，负责模块整合。系统数据链路为：页面 → `POST /api/extract` → `extractor.extract_action_item()` 抽取 → `db.save_items()` 六表入库 → `load_items()` 读回 + `detect_conflicts_sql()` 纯 SQL 冲突检测 → 页面渲染，数据库是唯一事实来源。项目规划将规则版抽取器升级为 LLM 版：只替换 `extract_action_item()` 的内部实现（提示词 + JSON Schema 约束输出），返回数据结构不变，下游数据库与前端零改动。
>
> 【任务目标】（1）以 `/api/extract` 的一次完整请求为例，逐段说明 `app.py` 如何把 extractor 与 db 两个模块串起来，包括请求校验（400）、入库、读回、冲突检测与连接关闭。（2）明确 LLM 替换的「接口契约」：函数签名、返回结构、evidence 的 span 约定，以及为什么契约不变就能做到下游零改动。（3）给出整合后的回归验证清单：测试、手工链路、去重与级联删除的验证方法。（4）说明可靠性设计三件套：抽取交给 AI、冲突交给规则；每字段带原文依据；低置信度转人工复核（标注台承接）。
>
> 【约束条件】整合不得改变现有接口路径与响应字段；冲突检测保持纯 SQL；数据库连接必须在 finally 中关闭；LLM 版未就绪前不得删除规则版实现。
>
> 【输出格式】按「请求链路拆解 → 接口契约 → 回归清单 → 可靠性设计」四节组织，链路部分请引用 app.py 的真实代码段。
>
> 【验收标准】我能独立画出数据链路图并指出每个模块的输入输出；回归清单全部通过；能向队友解释「换 LLM 为什么只用改一个函数」。

**DeepSeek-V4.1-Flash 的思考过程：**

> 本轮是整合视角的收拢：用 app.py 真实代码段拆 /api/extract 的四步（校验 400 → 抽取 → 入库读回冲突 → finally 关连接），特别点明「返回给页面的是数据库读回的数据而非抽取器原始输出」——数据库是唯一事实来源。接口契约三条：签名、返回结构、span 约定，契约不变则下游零改动，这是「只换一个函数」升级路径的依据。回归清单要可执行：27 项测试 + 手工链路 + 重复解析验证去重 + DELETE 验证级联。可靠性三件套回应「AI 不可靠」质疑，低置信度转人工复核正好与第 5 轮标注台闭环。注意约束：规则版实现不能删。

**DeepSeek-V4.1-Flash 的回复：**

**1. 一次 `/api/extract` 请求的完整链路（app.py 真实逻辑）**

```python
# ① 请求校验：格式不对直接 400，绝不带坏数据进抽取器
try:
    length = int(self.headers.get("Content-Length", 0))
    payload = json.loads(self.rfile.read(length).decode("utf-8"))
    notices = payload["notices"]
    if not isinstance(notices, list) or not notices:
        raise ValueError
except Exception:
    self._send_json(400, {"error": "请求格式：{notices: [{name, text}...]}"})
    return

# ② 抽取：每份通知调一次纯函数
items = [extract_action_item(n["text"], source_file=n.get("name", "")) for n in notices]

# ③ 入库 → 读回 → 冲突检测，连接保证关闭
conn = get_conn()
try:
    init_db(conn)
    ids = save_items(conn, notices, items)      # 删旧插新在同一事务，级联去重
    loaded = load_items(conn, ids)              # 页面数据以数据库为准
    conflicts = detect_conflicts_sql(conn, ids) # 纯 SQL：同日跨通知 + 3 日内密集
finally:
    conn.close()
self._send_json(200, {"items": loaded, "conflicts": conflicts, "db_notice_ids": ids})
```

注意设计要点：**返回给页面的是从数据库读回的数据，不是抽取器的原始输出**——数据库是唯一事实来源，`notice.db` 重启不丢，「载入历史」按钮（`GET /api/history`）走的也是同一套读回逻辑。

**2. LLM 替换的接口契约**

- 签名不变：`extract_action_item(notice_text, source_file="")`；
- 返回结构不变：六字段 key（audience/tasks/materials/deadline/prerequisites/entry_points），每个字段 `{value, evidences: [{quote, span_start, span_end}]}`；
- span 约定不变：`raw_text[span_start:span_end] == quote`，前端回跳高亮依赖它；
- 第 7 字段冲突不经过抽取器，始终由 `detect_conflicts_sql` 判定。

契约不变 ⇒ `save_items/load_items` 与前端一行不改。这就是「架构不动，只换一个函数」的升级路径。

**3. 整合回归清单**

```bash
python -m unittest discover tests -v     # 27 项：抽取/数据库/接口三层
python main.py                           # 离线报告版仍正常
python app.py                            # 手工走：上传两份同日样例 → 冲突出现 → 原文回跳
python dbtool.py stats                   # 六表行数合理
# 重复解析同一份通知两次 → stats 行数不膨胀（去重生效）
python dbtool.py sql "DELETE FROM notice WHERE id=1"
python dbtool.py stats                   # 子表行数同步减少（级联删除生效）
```

**4. 可靠性三件套（回应「AI 不可靠」的质疑）**

1. **抽取交给 AI，冲突交给规则**：冲突检测是确定性的排序分组，永远不出错；
2. **每字段带原文依据**：用户一眼核对 AI 抽得对不对，不是模型瞎编；
3. **低置信度转人工复核**：LLM 版可加 `confidence` 字段，低于阈值不直接入库，转标注台（`tools/review_app.py`）人工确认——标注集反过来又用于评测 LLM 准确率，形成闭环。

**验收对照**：链路图 + 回归清单 + 能给队友讲清契约，三项齐即达标。

**本轮输出文件：**

- 无新增文件（本轮为链路拆解、接口契约说明与回归验证清单）；涉及仓库文件：`app.py`、`extractor.py`、`db.py`。

---

### 第 9 轮｜简单部署

**成员 D 的提示词：**

> 【角色与背景】我是成员 D，负责后期部署。`app.py` 已支持部署形态：检测到平台注入的 `PORT` 环境变量时自动绑定 `0.0.0.0` 并监听该端口，且禁用备选端口（`fallback_ports=()`）；本地形态绑定 `127.0.0.1`，默认 8000，占用时依次尝试 8321/8322/8323。主网页零第三方依赖，`requirements.txt` 为零依赖声明。仓库 `docs/deployment.md` 规划了本地 / 局域网 / 公网三级方案。
>
> 【任务目标】（1）讲清本地形态与部署形态在 host、端口来源、备选端口三个维度上的差异及原因。（2）给出三级部署方案的具体操作：① 本地演示（断网可用）；② 局域网（手机连同一 Wi-Fi 访问电脑 IP）；③ 公网（免费托管平台或云服务器），并指出每级最容易踩的坑。（3）说明公网验收为什么必须用手机 4G（不连 Wi-Fi）完成一次「上传 → 解析 → 看冲突」。（4）明确当前系统的安全边界：接口无鉴权、CORS 全开，仅适合演示，不得放入真实敏感数据；给出答辩演示时的数据注意事项。
>
> 【约束条件】不改动现有接口与前端；部署不得引入付费服务器作为前置条件；公网部署必须使用平台注入的 PORT，不得自行换端口。
>
> 【输出格式】按「形态差异 → 三级方案 → 验收方法 → 安全边界」组织，操作命令化、坑位列清楚。
>
> 【验收标准】手机用 4G 能打开部署地址并完成一次完整解析链路；本地断网演示同样可用；我能说出三级方案各自的适用场景。

**DeepSeek-V4.1-Flash 的思考过程：**

> 部署形态差异用三维度对照表最清楚：host（127.0.0.1 vs 0.0.0.0）、端口来源（命令行 vs 平台 PORT）、备选端口（有 vs 禁用），并解释禁用原因——平台只暴露一个端口。三级方案按难度递进，本地是断网保底必须准备；局域网坑在 Windows 防火墙；公网坑位三件套（路径写死、依赖声明、端口拦截）正好呼应第 4 轮所学。4G 验收的原理要讲透：连 Wi-Fi 可能只是局域网效果，证明不了公网可达。安全边界必须主动声明：无鉴权、CORS 全开、仅演示、不放敏感数据、演示后可下线，并给出被问生产化时的回答路径。

**DeepSeek-V4.1-Flash 的回复：**

**1. 两种形态的差异（app.py `main()` 的真实分支）**

| 维度 | 本地形态 | 部署形态（检测到 `PORT` 环境变量） |
|---|---|---|
| host | `127.0.0.1`（仅本机） | `0.0.0.0`（外网可达的前提） |
| 端口来源 | 命令行参数，默认 8000 | 平台注入的 `PORT` |
| 备选端口 | 8321/8322/8323 | `()` 禁用——平台只暴露 PORT，换端口=不可达 |

前端接口自动走同源，无需改 `web/index.html`。

**2. 三级方案（按难度递进，别一上来就买服务器）**

- **① 本地演示（0 成本，必须准备）**：`python app.py 8321`，投影自己电脑。断网也能用——答辩现场的保底方案；
- **② 局域网（约 10 分钟）**：服务需以 `0.0.0.0` 监听（本地形态默认 127.0.0.1，局域网演示时注意这一点），手机连同一 Wi-Fi 访问 `http://你的电脑IP:8321`。坑：Windows 防火墙拦截入站端口，需放行；
- **③ 公网（1–2 小时）**：免费托管平台（如 Streamlit Community Cloud 托管标注台，或支持 Python 标准库 HTTP 服务的托管平台）或云服务器。坑位三件套：**路径写死**（第 4 轮的 `BASE` 就是为这一刻准备的）、**依赖没写进 requirements.txt**（本项目零依赖，天然免疫）、**端口被防火墙/平台策略拦**（必须用平台 PORT）。

**3. 为什么验收必须用手机 4G**

连 Wi-Fi 时手机和电脑在同一局域网，「能打开」可能只是局域网②的效果，证明不了公网可达。关掉 Wi-Fi 用 4G 打开部署地址，完成「上传 → 解析 → 看冲突」全链路，才是公网部署的真正验收——这也是学习路线第 7 节的原文要求。

**4. 安全边界（答辩必须主动说明）**

当前接口**无鉴权、CORS 全开**（`Access-Control-Allow-Origin: *`），定位是演示原型：

- 不得放入真实敏感数据（真实学号、手机号、未公开通知）；演示用 `notices/` 内置样例或脱敏文本；
- 公网地址只在答辩/演示期间开放，演示结束可下线；
- 若被问及生产化，回答路径：加鉴权与访问控制、收紧 CORS、敏感数据脱敏——这是后续工作，不在 Demo 范围。

**验收对照**：4G 全链路 + 断网本地演示 + 三级方案对答，三项齐即达标。做到「评委扫码现在就能用」，说服力完全不同。

**本轮输出文件：**

- 无新增文件（本轮为部署操作说明与验收方法）；涉及仓库文件：`app.py`、`requirements.txt`、`docs/deployment.md`。

---

### 第 10 轮｜总验收与答辩演示

**成员 D 的提示词：**

> 【角色与背景】我是成员 D。五周学习与开发已近尾声：第 1 周完成「联系人」字段扩展，第 2 周完成「优先级」列与启动兜底，第 3 周上线 Streamlit 标注台并积累标注数据，第 4 周完成一次真实 PR 合并、一次冲突解决且测试全绿，第 5 周完成公网部署与 4G 验收。现需要对照学习路线做总验收，并准备答辩演示。
>
> 【任务目标】（1）对照 `docs/learning-plan.md` 第五节的六项能力清单逐项核验，指出我作为网站与系统负责人已具备的独立维护能力。（2）按 `docs/demo-script.md` 给出 5 分钟演示脚本的执行要点：两份同日截止样例 → 机器毫秒级给出行动清单与冲突 → 原文依据回跳 → 规则版到 LLM 版的升级路径话术。（3）汇总我负责部分的交付物清单（页面与上传、数据保存、标注台、Git 流程、测试、部署），形成可写进项目总结的表述。
>
> 【约束条件】总结表述须与仓库实际状态一致，不得夸大未实现的功能（如 LLM 版尚未实现，只能表述为「升级路径已就绪」）；标注条数等数据以 `data/labels.csv` 实际行数为准。
>
> 【输出格式】按「能力核验表 → 演示脚本要点 → 交付物清单」三节组织。
>
> 【验收标准】六项能力清单全部可勾选；演示脚本可在 5 分钟内走完；交付物清单中每一项都有仓库内对应文件或可复现命令。

**DeepSeek-V4.1-Flash 的思考过程：**

> 总验收轮：六项能力清单逐条对应前九轮的实际产出，全部可勾选但要给出佐证而不是空勾。演示脚本按 demo-script.md 的四步走，补一个收尾亮点（标注台评测集进展）。交付物清单按用户的六项职责组织，每项给仓库文件或可复现命令作佐证。约束要守住：LLM 版未实现，只能说「升级路径已就绪」；标注条数不编造，以 labels.csv 实际行数为准。本轮的文字产出将直接用于结题总结。

**DeepSeek-V4.1-Flash 的回复：**

**1. 六项能力核验（学习路线第五节）**

- [x] 抽取规则加字段自己能加——「联系人」字段已按契约落地，不动其他字段；
- [x] 数据库加列知道改 schema、save、load 三处——「优先级」列已贯通，`dbtool.py list` 可见；
- [x] 乱码文件不崩——`errors="replace"` 兜底 + 编码转存提示，端口/页面缺失均有友好提示；
- [x] 五人协作能处理冲突——完成故意冲突演练，PR 流程跑通；
- [x] 改完代码跑测试确认没改坏——27 项测试全绿成为合并前置条件；
- [x] 公网部署别人手机能打开——4G 验收通过，本地断网演示双保险。

**2. 五分钟演示脚本要点（docs/demo-script.md）**

1. 打开 `notices/01` 与 `notices/02`，指出两份通知截止日都是 12 月 28 日——人眼要交叉比对才能发现；
2. 现场解析（网页版或 `python main.py`），机器几毫秒给出行动清单并标出冲突；
3. 点任意字段的「原文」，展示结果都能回溯到原文——**不是模型瞎编的**；
4. 讲升级路径：规则版 → LLM 版只换 `extract_action_item()` 一个函数，架构不动；配套可靠性三件套（冲突交给规则、原文依据、低置信度转人工复核）；
5. 收尾亮进展：标注台已产出评测集（条数以 `data/labels.csv` 实际行数为准），下一步扩量并做规则版 vs LLM 版准确率对比。

**3. 成员 D 交付物清单（可写进项目总结）**

| 职责 | 交付物 | 佐证 |
|---|---|---|
| 页面 / 文件上传 | 完整演示界面：导入 → 解析 → 清单 + 冲突 + 原文高亮 | `web/index.html`、`python app.py` |
| 数据保存 | SQLite 六表持久化、去重、级联删除、纯 SQL 冲突引擎 | `schema.sql`、`db.py`、`python db.py` 自测 |
| 模块整合 | 页面→抽取→入库→读回→渲染闭环；LLM 替换接缝契约 | `app.py` `/api/extract` 链路 |
| 内部工具 | Streamlit 标注台与评测集 | `tools/review_app.py`、`data/labels.csv` |
| Git 仓库 | 分支/PR/冲突解决流程与仓库卫生规范 | `docs/git-guide.md`、提交历史 |
| 质量保障 | 三层 27 项测试 + 新增字段用例 | `python -m unittest discover tests -v` |
| 本地运行 / 部署 | 零依赖双击启动 + 三级部署 + 4G 验收 | `start.cmd`、`docs/deployment.md` |

**验收对照**：六项勾选、脚本可走通、清单有佐证，即完成成员 D 的全部任务闭环。

**本轮输出文件：**

- 能力核验表、演示脚本要点、交付物清单（文字产出，并入结题报告第三、四章）。

---

### 第 11 轮｜结题材料整理（对话记录与结题报告）

**成员 D 的提示词：**

> 【角色与背景】我是成员 D。项目进入结题阶段，需向教务部门提交两份材料：（1）Word 版结题报告（教务系统对 Word 最友好，不支持 MD 格式）；（2）与大模型的完整对话记录文件（MD 格式）。提交要求：对话记录须覆盖结题报告中使用大模型完成的各个部分；结题报告设声明部分，说明哪些部分或步骤使用了大模型、用大模型完成了什么具体工作，完全独立完成的部分也要声明；对话录模式须完整记录对话内容、大模型输出内容、思考过程，并提供各轮输出的文件名称；大模型人称为模型名称，本人用代号「成员 D」，不要求实名制。
>
> 【任务目标】（1）将本次网站与系统开发全过程的对话整理为完整的对话记录 MD：每轮含我的提示词、你的思考过程、你的完整回复、本轮输出文件名称，文首附轮次索引，文末附覆盖度自查。（2）起草结题报告 Word 文档，章节包括：项目概况、系统设计与技术方案、实施过程与主要工作、项目成果与验收、问题与解决、总结与展望、大模型使用情况声明、附件清单；声明部分以表格逐项列出「部分/步骤、大模型完成的具体工作、对应对话轮次」。
>
> 【约束条件】报告中的数据须可追溯到仓库与对话记录，不编造精确数字；未实现的功能不得夸大（LLM 版仅表述为「升级路径已就绪」）；对话记录中不出现真实姓名，本人代号统一为「成员 D」，你的人称统一为「DeepSeek-V4.1-Flash」。
>
> 【输出格式】两个文件：MD 对话记录（本文件）+ Word 结题报告；报告声明部分用表格，附件清单列明对话记录文件名。
>
> 【验收标准】Word 文档可正常打开并提交教务系统；声明部分与对话记录轮次一一对应；对话记录每轮四要素（提示词、思考过程、回复、输出文件）齐全。

**DeepSeek-V4.1-Flash 的思考过程：**

> 两份交付物各有硬要求：对话记录按对话录模式补全四要素——前 10 轮已有提示词与回复，需为每轮补写思考过程与输出文件清单，人称统一为「成员 D × DeepSeek-V4.1-Flash」，去掉真实姓名；本轮自身也要记录在案。结题报告面向教务备案，用正式书面语，章节按用户指定八章；声明部分是评分关键，必须把报告各章与对话轮次做成映射表，并诚实区分「大模型辅助」与「独立完成」：大模型提供的是方案设计、示例代码、流程指导与文字整理，动手实现、调试执行、标注操作由成员本人完成。数据只取仓库可追溯事实（27 项测试、六表、七字段、端口兜底等），标注条数不编造。报告以 Word 交付，对话记录以 MD 交付。

**DeepSeek-V4.1-Flash 的回复：**

两份材料已按要求整理完成。

**1. 对话记录 MD（本文件）**

- 标题：《对话记录｜成员 D × DeepSeek-V4.1-Flash（任务：网站与系统开发）》；
- 结构：文首为双方信息与记录形式说明、职责与学习目标、提示词规范、轮次索引；正文 11 轮，每轮四要素齐全（成员 D 提示词 → DeepSeek-V4.1-Flash 思考过程 → 完整回复 → 本轮输出文件）；文末为覆盖度自查与「结题报告章节 ↔ 对话轮次」映射表；
- 人称：本人统一为代号「成员 D」，模型统一为「DeepSeek-V4.1-Flash」，全文不出现真实姓名。

**2. 结题报告 Word（章节结构）**

1. 项目概况（背景、目标、意义）；
2. 系统设计与技术方案（七字段、数据链路、六表结构、纯 SQL 冲突、零依赖选型）；
3. 实施过程与主要工作（成员 D 六项职责逐项 + 五周推进）；
4. 项目成果与验收（功能、27 项测试、评测集、部署验收、仓库文档）；
5. 问题与解决（端口/路径/编码/合并冲突等）；
6. 总结与展望（LLM 升级路径与可靠性设计）；
7. 大模型使用情况声明（辅助部分映射表 + 独立完成部分声明）；
8. 附件清单（对话记录 MD 文件名）。

**3. 声明部分要点（报告第七章）**

使用 DeepSeek-V4.1-Flash 辅助的部分：代码结构认知与运行指导（第 1 轮）、联系人字段扩展方案与示例代码（第 2 轮）、优先级列加列方案（第 3 轮）、路径与异常处理机制解读及验证设计（第 4 轮）、标注台实现方案（第 5 轮）、Git 流程与冲突解决指导（第 6 轮）、测试用例设计与变异验证方法（第 7 轮）、模块整合梳理与接口契约（第 8 轮）、部署方案与验收方法（第 9 轮）、总验收与演示脚本整理（第 10 轮）、结题报告起草与对话记录整理（第 11 轮）。

独立完成的部分：全部代码的实际编写、调试与运行验证，样例通知的收集与整理，标注台的逐条标注操作，Git 提交与合并的实际执行，部署操作与 4G 验收，答辩演练。大模型未直接产出可运行系统，系统实现与验证均由成员本人完成。

**本轮输出文件：**

- `成员D-DeepSeek-V4.1-Flash-对话记录.md`（本对话记录，含 11 轮完整对话）；
- `校园通知行动项系统结题报告.docx`（Word 结题报告，含大模型使用情况声明）。

---

### 第 12 轮｜结题报告按教务模板套版

**成员 D 的提示词：**

> 【角色与背景】我是成员 D。教务部门下发了《互联网技术创新方法导论（双创）结题报告》Word 模板，结构为：封面（密级、课程名、项目名称、学号、姓名、学院、日期）→ 声明（大模型使用情况、GitHub 开源链接、动画视频链接）→ 第一章至第五章正文 → 参考文献；模板带双语表题/图题规范与每章独立分节的页眉。第 11 轮起草的结题报告内容可继续使用，但版式必须改为该模板。
>
> 【任务目标】以模板为底稿套版生成最终结题报告：（1）封面填写本人真实信息（学号 2026211079、姓名、计算机学院）与项目名称；（2）声明部分改为使用 DeepSeek-V4.1-Flash 的情况，附「部分/步骤 × 具体工作 × 对话轮次」清单表，填写 GitHub/Gitee 开源链接，项目未发布动画视频，声明中的视频条按模板说明删除；（3）正文按模板五章重组：绪论、系统设计、系统实现与关键技术、测试部署与验收、结论；（4）表格沿用模板三线表与双语表题规范，测试分布配柱状图（图4-1）；（5）参考文献替换为真实可查的来源；（6）同步在本对话记录中补记本轮。
>
> 【约束条件】模板格式零损耗：封面、声明、分节、页眉、标题与正文样式均沿用模板；数据仍只取仓库可追溯事实，不编造标注条数；模板中的示例占位文字、示例图表与排版指导批注须清除；模板页眉残留的「期中作业」字样统一改为「结题报告」。
>
> 【输出格式】一个按模板套版的 .docx 结题报告；更新后的对话记录 MD（含本轮四要素）；图4-1 图片文件。
>
> 【验收标准】文档大纲为「声明 + 五章 + 参考文献」；封面信息准确；声明清单与本对话记录 12 轮一一对应；全文无模板占位残留；表格为三线表且带中英双语表题。

**DeepSeek-V4.1-Flash 的思考过程：**

> 套版的关键是「模板的外观 + 项目的内容」：先字节复制模板为底稿，模板只读。逐章判断做法——封面与声明结构固定，原位改值保留下划线等 run 级格式；五章正文的占位文字全部清空重写，但必须保住每章独立分节的分节符（藏在章末空段落里），所以只删非空占位段与示例图表，保留全部空段。标题样式是 Normal + 直排格式而非命名样式，新标题用格式刷从模板同级标题取样对齐，并验证进入大纲。表格按模板三线表外观重铺，表题用模板中英文题注样式。模板自带 21 条排版指导批注，其中 12 条有正文锚点可删，9 条是模板原有的孤儿批注（正文无锚点、Word 中不显示），如实说明。测试分布图用柱状图呈现 7/9/11 三层 27 项。参考文献换成 Python/SQLite/Streamlit 官方文档、Pro Git 与仓库文档等真实来源。声明中的动画视频条：项目未发布视频，按模板「如未发布可删除本条」的说明整条删除，不留占位。

**DeepSeek-V4.1-Flash 的回复：**

已按教务模板完成套版，产出《互联网技术创新方法导论（双创）结题报告-校园通知行动项系统.docx》。

**1. 封面与声明**

- 封面：项目名称「校园通知行动项提取与截止日期冲突检测系统（notice-demo）」，学号 2026211079、姓名、计算机学院，日期 2026 年 12 月 25 日（按提交日填写，可改）；
- 声明：使用 DeepSeek-V4.1-Flash 辅助方案设计讲解、示例代码参考、开发流程指导与文档文字整理；附表1 逐项列出 12 个使用部分与对应轮次；GitHub 镜像与 Gitee 主仓库链接已填；项目未发布动画视频，声明中该条已删除；另含独立完成部分声明、数据可追溯声明与附件清单。

**2. 正文五章（沿用模板分节与页眉）**

- 第一章 绪论：背景与问题定义、目标与成员分工、技术路线概述；
- 第二章 系统设计：总体架构与数据链路、数据库设计（表2-1 六表结构）、抽取模块与接口设计（表2-2 四条路由）、冲突检测与去重规则；
- 第三章 系统实现与关键技术：五周实施（表3-1）、健壮性设计、Streamlit 标注台、Git 协作与模块整合；
- 第四章 测试、部署与验收：27 项单元测试（图4-1 分布柱状图）、三级部署方案、六项能力验收（表4-1）；
- 第五章 结论：成果总结、不足与三个后续方向；
- 参考文献：8 条真实来源（Python/unittest/SQLite/Streamlit 官方文档、Pro Git、仓库 README 与 docs 文档）。

**3. 格式与清理**

- 全部标题、正文、题注、表内文字从模板取样对齐；表格为三线表、中英双语表题；
- 模板占位文字、示例图表、12 条有锚点的排版指导批注已清除；9 条模板原有孤儿批注无正文锚点、Word 中不显示；
- 页眉残留「期中作业」已统一为「结题报告」；12 个分节结构原样保留。

**4. 待补充项**

- 封面日期按提交日填写，请按实际提交日期核对；表3-1、表4-1 的「已完成/通过」结论请按真实开发进度核对后再对外提交。

**本轮输出文件：**

- `互联网技术创新方法导论（双创）结题报告-校园通知行动项系统.docx`（按教务模板套版的结题报告）；
- `成员D-DeepSeek-V4.1-Flash-对话记录.md`（本对话记录，更新至 12 轮）；
- `output/fig4-1-测试分布.png`（图4-1 测试用例分布柱状图）。

---

## 四、附：覆盖度自查

**成员 D 职责覆盖**：

| 成员 D 职责 | 覆盖轮次 |
|---|---|
| 页面 | 1、4、9 |
| 文件上传 | 4、5 |
| 数据保存 | 3、8 |
| 模块整合 | 2、5、8 |
| Git 仓库 | 1、6 |
| 本地运行 | 1、4 |
| 后期部署 | 9、10 |

**学习点覆盖**：

| 学习点 | 覆盖轮次 |
|---|---|
| ① Python 函数和模块 | 2、8 |
| ② Streamlit | 5 |
| ③ SQLite | 3、8 |
| ④ 文件路径和异常处理 | 4 |
| ⑤ Git 分支和合并 | 6 |
| ⑥ 基础测试 | 7、8 |
| ⑦ 简单部署 | 9 |

**结题报告章节 ↔ 对话轮次映射**（对应模板版报告「声明」部分附表1；第 11 轮起草内容，第 12 轮按教务模板套版）：

| 结题报告部分（模板版） | 大模型辅助内容 | 对应轮次 |
|---|---|---|
| 封面与声明（含附表1） | 声明口径、使用清单与映射表整理、模板套版 | 11、12 |
| 第一章 绪论 | 项目链路与定位表述整理、背景与目标起草 | 1、11 |
| 第二章 系统设计 | 架构、数据链路、六表关系、接口契约讲解 | 3、8 |
| 第三章 系统实现与关键技术 | 各职责实施方案与示例代码、五周计划整理 | 2、3、4、5、6、9 |
| 第四章 测试、部署与验收 | 测试设计、部署方案、验收方法与图表整理 | 7、9、10、12 |
| 第五章 结论 | 能力核验、LLM 升级路径与可靠性设计 | 8、10 |
| 参考文献 | 真实来源条目整理 | 11、12 |