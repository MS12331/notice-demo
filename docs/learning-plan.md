# 成员 D 学习路线（网站与系统负责人）

> 目标不是"学完 Python"，而是 **学完之后能独立维护这套系统**：
> 改抽取规则、加数据库字段、做标注工具、把服务部署出去。
> 全部练习都落在本项目真实文件上，不做脱离项目的练习题。

---

## 一、先看依赖顺序（别按清单顺序学）

```
Python 函数与模块  ←── 一切的地基（第 1 周）
        │
        ├── SQLite（第 2 周）
        ├── 文件路径与异常处理（第 2 周，穿插）
        └── Streamlit（第 3 周，见效最快、最能提气）
                │
        Git 分支与合并（第 4 周，配合真实提交练）
                │
        基础测试（第 4 周）
                │
        简单部署（第 5 周）
```

**每周 4–6 小时即可**，拆成 3 次、每次 90 分钟。别一次学 5 小时——记不住。

---

## 二、逐项怎么学（每项都有验收标准）

### 1. Python 函数与模块（第 1 周）

**为什么重要**：这套系统 1500 行代码，全靠 `函数 + import` 组织。看不懂 import，就改不动任何东西。

**在本项目里的位置**：

| 文件 | 看什么 |
|---|---|
| `extractor.py` | `_extract_deadline()` 这类"输入文本、输出结果"的纯函数 |
| `db.py` | 一个文件里组织 6 个相关函数，被 `app.py` 用 `from db import ...` 引入 |
| `app.py` | `if __name__ == "__main__":` 的作用（为什么 import 它不会自动跑服务） |

**练习**：给 `extractor.py` 加一个「联系人」字段抽取。
- 在 `extract_action_item()` 里加一个 key `contacts`
- 新写 `_extract_contacts(text, sents)`，用正则抓「联系人：」「电话」「邮箱」后的内容
- 不要动其他字段的代码

**验收**：`python main.py` 输出的报告里出现「联系人」一行，且原有七字段结果不变。

---

### 2. SQLite（第 2 周）

**为什么重要**：这是你负责的"数据保存"。现在库里有 6 张表，你要能自己加字段、写查询。

**在本项目里的位置**：`schema.sql`（建表）、`db.py`（`save_items` / `load_items` / `detect_conflicts_sql`）、`dbtool.py`（现成的查询台）。

**练习 A（读）**：手打这三条 SQL 并看懂结果
```sql
SELECT n.title, a.task, a.deadline FROM action_item a JOIN notice n ON n.id=a.notice_id;
SELECT COUNT(*) FROM action_item WHERE date(deadline) = '2026-12-28';
SELECT quote FROM evidence WHERE field='deadline' LIMIT 3;
```

**练习 B（写）**：给任务加一个"优先级"列
1. `schema.sql` 里 `action_item` 增加 `priority TEXT DEFAULT '普通'`
2. 删掉旧的 `notice.db` 让它重建（或写 `ALTER TABLE`）
3. `db.py` 的 `save_items` 写入、`load_items` 读出
4. `dbtool.py list` 增加一列显示

**验收**：`python dbtool.py list` 能看到「优先级」列，且默认值是「普通」。

---

### 3. 文件路径与异常处理（第 2 周，穿插）

**为什么重要**：你的程序要在**别人的电脑**上跑。路径写死、编码没处理，是最常见的"我这能跑"事故。

**在本项目里的位置**：
- `app.py` 的 `BASE = Path(__file__).resolve().parent` —— 为什么不能写死 `C:\Users\...`
- `main.py` 里 `if not notice_dir.is_dir(): print(...)` —— 目录不存在时的兜底
- `web/index.html` 上传时前端 `readAsText(f, 'utf-8')` —— 编码假设

**练习**：
1. 让 `app.py` 在端口被占用时自动尝试 8322、8323（捕获 `OSError`）
2. 让服务在 `web/index.html` 缺失时打印一句人话，而不是抛出 `FileNotFoundError` 堆栈
3. 试着上传一个 GBK 编码的 txt，看会发生什么（大概率乱码）——然后想清楚怎么判断编码

**验收**：故意把 `web` 文件夹改名，服务启动时给出友好提示而不是崩溃。

---

### 4. Streamlit（第 3 周）

**为什么重要**：它是"半天做出一个内部工具"的捷径。你最该用它做的不是主页面，而是**标注/审核台**——项目现在最缺的就是评测集。

**在这里要做的**：新建 `tools/review_app.py`
- 上传一份 txt → 调 `extract_action_item()` → 用 `st.columns` 展示七字段
- 每个字段下面两个按钮：「正确」「有问题」
- 点「有问题」时把 `(原文, 字段, 人工修正值)` 追加到 `data/labels.csv`

**验收**：`streamlit run tools/review_app.py` 能在浏览器打开，标 5 条数据后 `labels.csv` 里有 5 行。
这一步做完，你的"评测集"就从 0 变成 5——这是答辩能说出口的进展。

**⚠️ 关于 Streamlit 的取舍（重要）**：
| | 现有网页（stdlib） | Streamlit |
|---|---|---|
| 依赖 | 零依赖 | 需要 `pip install streamlit` |
| 好看程度 | 可完全自定义（现在是深色荧光绿） | 受框架限制，偏"数据工具"风格 |
| 开发速度 | 慢（手写 HTML/CSS/JS） | 极快 |
| 适合 | **正式演示页** | **内部工具、标注台、快速原型** |

结论：**主演示保留现在的网页，Streamlit 只用来做工具**。别为了学 Streamlit 把能跑的东西重写一遍。

---

### 5. Git 分支与合并（第 4 周）

**为什么重要**：五个人协作，你是仓库负责人。冲突不可怕，不会解决冲突才可怕。

**练习**：
1. 建分支 `feature/priority`，加你的优先级列，提交、推送、开 PR、合并
2. **故意制造一次冲突**：在 `main` 和分支上改 `README.md` 的同一行 → 合并 → 手动解决 → 跑 `python main.py` 确认能跑
3. 把 `git restore` / `git reset --soft` / `git revert` 三者的区别讲给自己听一遍

**验收**：能不看文档说出"我现在在哪个分支、有没有未提交改动、怎么回到上一个版本"。

---

### 6. 基础测试（第 4 周）

**为什么重要**：你改抽取规则时，怎么知道没把别的字段改坏？靠测试。用 Python 自带的 `unittest`，不用装任何东西。

**在这里要做的**：新建 `tests/test_extractor.py`

```python
import unittest
from extractor import extract_action_item

class TestExtract(unittest.TestCase):
    def test_deadline_with_time(self):
        r = extract_action_item("请于2026年11月15日17:00前提交材料。", "t.txt")
        self.assertEqual(r["deadline"]["value"], "2026-11-15 17:00")

    def test_deadline_default_time(self):
        r = extract_action_item("请于2026年11月15日前提交材料。", "t.txt")
        self.assertEqual(r["deadline"]["value"], "2026-11-15 23:59")

    def test_evidence_span_matches_quote(self):
        text = "面向全体本科生，请于2026年11月15日17:00前报名。"
        r = extract_action_item(text, "t.txt")
        ev = r["deadline"]["evidences"][0]
        self.assertEqual(text[ev["span_start"]:ev["span_end"]], ev["quote"])

if __name__ == "__main__":
    unittest.main()
```

**验收**：`python -m unittest discover tests` 全绿；然后故意把 `extractor.py` 的默认时刻改成 22:00，看测试失败——那一刻你就懂测试的价值了。

---

### 7. 简单部署（第 5 周）

**为什么重要**：答辩时如果能说"评委扫码现在就能用"，说服力完全不同。但别一上来就买服务器。

**三级方案，按难度递进**：

| 级别 | 做法 | 耗时 | 适合 |
|---|---|---|---|
| ① 本地演示 | `python app.py 8321`，投影自己的电脑 | 0 | 必定要准备（断网也能用） |
| ② 局域网 | 手机连同一 Wi-Fi，访问 `http://你的电脑IP:8321` | 10 分钟 | 现场演示 |
| ③ 公网 | Streamlit Community Cloud（免费）或云服务器 | 1–2 小时 | 让评委/同学随时打开 |

**验收**：手机用 4G（不连 Wi-Fi）能打开你部署的地址，并完成一次"上传 → 解析 → 看冲突"。

> 部署最容易踩的坑：路径写死、依赖没写进 `requirements.txt`、端口被防火墙拦。
> 第 3 项学的异常处理，就是为这一刻准备的。

---

## 三、五周排期（每周 4–6 小时）

| 周 | 学什么 | 交付物（能给别人看的东西） |
|---|---|---|
| W1 | Python 函数与模块 | `extractor.py` 多一个「联系人」字段 |
| W2 | SQLite + 异常处理 | 任务加「优先级」列 + 服务启动兜底提示 |
| W3 | Streamlit | `tools/review_app.py` 标注台，产出 ≥20 条标注 |
| W4 | Git + 测试 | 一次真实 PR 合并 + 一次冲突解决 + `tests/` 全绿 |
| W5 | 部署 + 演练 | 公网可访问地址 + 一份 3 分钟演示录屏 |

**W3 的标注台是关键**——它同时解决了"学 Streamlit"和"项目缺评测集"两件事，答辩时可以直接说「我们已经标注了 20 条，下一步扩到 50 条」。

---

## 四、学习方式建议

1. **读 100 行 + 改 10 行**，比看 3 小时视频有效。每次只改一个小地方，跑一次看结果。
2. **报错不是失败，是信息**。把红色报错的最后一行复制去搜，通常能定位。
3. **优先看官方文档**，少看二手教程（版本经常过时）：
   - Python 中文教程：https://docs.python.org/zh-cn/3/tutorial/
   - Streamlit：https://docs.streamlit.io
   - SQL 练习（短，英文）：https://sqlbolt.com
   - Git 分支可视化（强烈推荐）：https://learngitbranching.js.org/?locale=zh_CN
   - unittest：https://docs.python.org/zh-cn/3/library/unittest.html
4. **每天一行提交也行**。`git commit` 是你的学习记录，比笔记可靠。

---

## 五、学完你能做到什么（给自己看的验收）

- [ ] 抽取规则要加一个字段，我自己能加，不用问人
- [ ] 数据库要加一列，我知道要改 schema、save、load 三处
- [ ] 有人传了乱码文件，我的程序不会崩
- [ ] 五个人同时改代码，我能处理冲突
- [ ] 改完代码我能跑测试确认没改坏
- [ ] 我能把服务部署到公网，让别人用手机打开
