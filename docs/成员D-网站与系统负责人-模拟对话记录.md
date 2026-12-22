# 成员 D × AI 编程助手 · 模拟开发对话记录

> **项目**：面向北邮学生的校园通知行动项提取与截止日期冲突检测系统  
> **仓库**：GitHub 镜像 <https://github.com/MS12331/notice-demo>（主仓库 Gitee：<https://gitee.com/ms12331/notice-demo>）  
> **对话双方**：成员 D（魏锦麟，计算机专业，网站与系统负责人）× AI 编程助手  
> **整理日期**：2026-12-22  

---

## 一、成员 D 的职责与学习目标

**主要负责**：页面；文件上传；数据保存；模块整合；Git 仓库；本地运行；后期部署。

**需要学习**：① Python 函数和模块；② Streamlit；③ SQLite；④ 文件路径和异常处理；⑤ Git 分支和合并；⑥ 基础测试；⑦ 简单部署。

**仓库现状（对话发生时的代码基线）**：

| 文件                     | 职责                                                         |
| ---------------------- | ---------------------------------------------------------- |
| `app.py`               | Web 服务（Python 标准库，零第三方依赖），四个接口 + 启动兜底                      |
| `web/index.html`       | 前端页面：导入 → 解析 → 行动清单 + 冲突预警 + 原文回跳高亮                        |
| `extractor.py`         | 七字段中前六字段的规则抽取器，LLM 升级接缝在 `extract_action_item()`           |
| `schema.sql` / `db.py` | SQLite 六表建表脚本 / 持久层与纯 SQL 冲突引擎                             |
| `dbtool.py`            | 数据库命令行操作台（list / week / conflicts / done / material / sql） |
| `main.py`              | 命令行离线报告版（不写数据库）                                            |
| `tools/review_app.py`  | Streamlit 标注台，产出评测集 `data/labels.csv`                      |
| `tests/`               | 三层测试共 27 项（抽取 7 + 数据库 9 + 接口 11）                           |
| `docs/`                | 学习路线、上手指南、Git 指南、部署方案、演示脚本等文档                              |

## 二、提示词规范说明

本对话中成员 D 的每一条提示词均遵循统一结构，保证**正式、完整、可独立执行**：

1. **角色与背景**：说明自己的身份、项目与仓库、当前代码状态；
2. **任务目标**：本轮要完成的具体事项，一次只聚焦一个主题；
3. **约束条件**：技术边界（如主网页零依赖）、职责边界（不动他人模块）、兼容性要求；
4. **输出格式**：要求 AI 按「步骤 → 代码/命令 → 解释」组织回答；
5. **验收标准**：给出可操作的检验方法，与 `docs/learning-plan.md` 的验收项对齐。

**对话轮次索引**：

| 轮次 | 主题            | 对应职责        | 对应学习点  | 主要涉及文件                                  |
| -- | ------------- | ----------- | ------ | --------------------------------------- |
| 1  | 项目认知与本地运行     | 本地运行、Git 仓库 | 综合入门   | 全仓库、`docs/onboarding.md`                |
| 2  | Python 函数与模块  | 模块整合        | ①      | `extractor.py`、`db.py`、`app.py`         |
| 3  | SQLite 数据保存   | 数据保存        | ③      | `schema.sql`、`db.py`、`dbtool.py`        |
| 4  | 文件路径与异常处理     | 页面、文件上传     | ④      | `app.py`、`main.py`、`web/index.html`     |
| 5  | Streamlit 标注台 | 模块整合（内部工具）  | ②      | `tools/review_app.py`、`data/labels.csv` |
| 6  | Git 分支与合并     | Git 仓库      | ⑤      | `docs/git-guide.md`、`.gitignore`        |
| 7  | 基础测试          | 模块整合质量保障    | ⑥      | `tests/`                                |
| 8  | 模块整合与 LLM 接缝  | 模块整合        | ①③⑥ 综合 | `app.py`、`extractor.py`、`db.py`         |
| 9  | 简单部署          | 后期部署        | ⑦      | `app.py`、`docs/deployment.md`           |
| 10 | 总验收与答辩演示      | 全部职责        | 全部     | `docs/demo-script.md`                   |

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

**AI 助手的回复：**

好的，成员 D。首次上手建议按仓库 `docs/onboarding.md` 的路径走，三步完成。

**1. 克隆与启动**

```bash
# 国内网络优先走 Gitee 主仓库（GitHub 为同内容镜像）
git clone https://gitee.com/ms12331/notice-demo.git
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

| 文件                     | 你的维护视角                                                                             |
| ---------------------- | ---------------------------------------------------------------------------------- |
| `app.py`               | 系统入口：`GET /`、`GET /api/samples`、`GET /api/history`、`POST /api/extract` 四个接口 + 启动兜底 |
| `web/index.html`       | 你负责的「页面」与「文件上传」交互都在这里                                                              |
| `extractor.py`         | 前六字段规则抽取；`extract_action_item()` 是将来换 LLM 的唯一接缝                                    |
| `schema.sql` + `db.py` | 你负责的「数据保存」：六表结构 + 入库/读回/纯 SQL 冲突引擎                                                 |
| `dbtool.py`            | 日常查库操作台，不用记 SQL                                                                    |
| `main.py`              | 离线报告版，只输出报告与 JSON，不写数据库                                                            |
| `tools/review_app.py`  | Streamlit 标注台（第 5 轮专门做）                                                            |
| `tests/`               | 27 项测试，改任何代码后先跑它                                                                   |

**验收对照**：完成上述 5 步即达标。若端口 8000 被占用，`app.py` 会自动依次尝试 8321、8322、8323 并打印提示——这个兜底机制我们在第 4 轮专门拆解。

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

**AI 助手的回复：**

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

**AI 助手的回复：**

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

**AI 助手的回复：**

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

**AI 助手的回复：**

**1. 取舍：别为了学框架重写能跑的东西**

|    | 现有网页（stdlib）         | Streamlit                 |
| -- | -------------------- | ------------------------- |
| 依赖 | 零依赖，任何有 Python 的电脑能跑 | 需 `pip install streamlit` |
| 定制 | 完全自定义（现深色荧光绿风格）      | 受框架限制，偏数据工具风              |
| 速度 | 慢（手写 HTML/CSS/JS）    | 极快                        |
| 定位 | **正式演示页**            | **内部工具、标注台、快速原型**         |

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

**AI 助手的回复：**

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

| 命令                        | 作用                     | 典型场景                  |
| ------------------------- | ---------------------- | --------------------- |
| `git restore <file>`      | 丢弃工作区未提交的修改            | 改乱了还没 commit，想恢复原样    |
| `git reset --soft HEAD~1` | 撤销最近一次 commit，改动保留在暂存区 | commit 信息写错/漏文件，想重新提交 |
| `git revert <commit>`     | 生成一个反向提交抵消历史改动         | 已推送的提交有问题，安全回退不改写历史   |

**4. 仓库卫生与协作约定**

- 不进 Git：`notice.db`（运行产物，首次解析自动生成）、`__pycache__/`、临时导出文件——`.gitignore` 已排除，新增运行产物时记得补；
- `data/labels.csv` 是标注成果（评测集），是否入库由团队约定，入库前确认不含敏感通知原文；
- 双人改同一文件：先沟通分工边界（如一人改 `extractor.py`、一人改 `db.py`），小步提交、勤 pull，冲突面自然小；
- 自查三问：`git branch --show-current`（在哪）、`git status`（有无未提交）、`git log --oneline -5`（怎么回去）。

**验收对照**：完成一次真实 PR 合并 + 一次冲突演练 + 三问对答如流，即达到学习路线第 5 节验收。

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

**AI 助手的回复：**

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

**AI 助手的回复：**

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

**AI 助手的回复：**

**1. 两种形态的差异（app.py `main()` 的真实分支）**

| 维度   | 本地形态             | 部署形态（检测到 `PORT` 环境变量）       |
| ---- | ---------------- | --------------------------- |
| host | `127.0.0.1`（仅本机） | `0.0.0.0`（外网可达的前提）          |
| 端口来源 | 命令行参数，默认 8000    | 平台注入的 `PORT`                |
| 备选端口 | 8321/8322/8323   | `()` 禁用——平台只暴露 PORT，换端口=不可达 |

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

**AI 助手的回复：**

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

| 职责        | 交付物                             | 佐证                                      |
| --------- | ------------------------------- | --------------------------------------- |
| 页面 / 文件上传 | 完整演示界面：导入 → 解析 → 清单 + 冲突 + 原文高亮 | `web/index.html`、`python app.py`        |
| 数据保存      | SQLite 六表持久化、去重、级联删除、纯 SQL 冲突引擎 | `schema.sql`、`db.py`、`python db.py` 自测  |
| 模块整合      | 页面→抽取→入库→读回→渲染闭环；LLM 替换接缝契约     | `app.py` `/api/extract` 链路              |
| 内部工具      | Streamlit 标注台与评测集               | `tools/review_app.py`、`data/labels.csv` |
| Git 仓库    | 分支/PR/冲突解决流程与仓库卫生规范             | `docs/git-guide.md`、提交历史                |
| 质量保障      | 三层 27 项测试 + 新增字段用例              | `python -m unittest discover tests -v`  |
| 本地运行 / 部署 | 零依赖双击启动 + 三级部署 + 4G 验收          | `start.cmd`、`docs/deployment.md`        |

**验收对照**：六项勾选、脚本可走通、清单有佐证，即完成成员 D 的全部任务闭环。

---

## 四、附：本对话覆盖度自查

| 成员 D 职责 | 覆盖轮次  |
| ------- | ----- |
| 页面      | 1、4、9 |
| 文件上传    | 4、5   |
| 数据保存    | 3、8   |
| 模块整合    | 2、5、8 |
| Git 仓库  | 1、6   |
| 本地运行    | 1、4   |
| 后期部署    | 9、10  |

| 学习点            | 覆盖轮次 |
| -------------- | ---- |
| ① Python 函数和模块 | 2、8  |
| ② Streamlit    | 5    |
| ③ SQLite       | 3、8  |
| ④ 文件路径和异常处理    | 4    |
| ⑤ Git 分支和合并    | 6    |
| ⑥ 基础测试         | 7、8  |
| ⑦ 简单部署         | 9    |
