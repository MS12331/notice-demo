# Git + GitHub 入门（写给第一次用的人）

> 一句话：**Git 是给自己看的存档系统，GitHub 是把存档放到云端、让队友能一起用的网站。**

---

## 一、四个概念，一张图

| 环节 | 是什么 | 对应命令 |
|---|---|---|
| 工作区 | 你正在编辑的文件（就是 `notice-demo/` 这个文件夹） | 改代码、改文案 |
| 暂存区 | "这次要存档的改动"清单 | `git add` |
| 本地仓库 | 存在自己电脑上的历史存档（`.git/` 文件夹） | `git commit` |
| 远程仓库 | GitHub 上的副本，队友从这里拿代码 | `git push` / `git pull` |

**commit ≠ 保存文件**。保存文件（Ctrl+S）只是改了工作区；commit 是**给当前状态拍一张能回退的照片**。
所以好的习惯是：一个小功能做完 → commit 一次。不要写三天代码才提交一次。

---

## 二、日常 90% 的场景，就四条命令

```bash
git status            # 我现在改了什么？（最常用，永远先跑这个）
git add .             # 把改动全部放进暂存区（只想加某个文件：git add app.py）
git commit -m "说明"  # 拍存档点，说明写清"做了什么"
git push              # 传到 GitHub
```

查看历史：

```bash
git log --oneline           # 一行一条的提交历史
git diff                    # 看具体改了哪几行
```

**提交说明怎么写**（队友和老师都会看）：

- 好：`修复抽取器漏掉"截止"写在句中的日期`
- 差：`update`、`改了一下`、`123`

---

## 三、第一次把代码传到 GitHub

前提：注册 github.com 账号（校园网访问不稳的话自备加速方式）。

1. **在 GitHub 网页新建仓库**：右上角 `+` → New repository → 名字填 `notice-demo`
   → **不要勾** "Add a README file / .gitignore / license"（本地已经有了，勾了会冲突）
2. 复制它给的仓库地址，回到本地执行：

```bash
git remote add origin https://github.com/你的用户名/notice-demo.git
git push -u origin main
```

3. 第一次 push 会要求登录。GitHub 早就不支持密码了，要用 **Personal Access Token**：
   GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
   → Generate new token → 勾 `repo` → 复制那串 `ghp_xxx`（**只显示一次**）。
   推送时用户名填 GitHub 用户名，密码处粘贴这个 token。

日常只需要记住：**改完 → add → commit → push**。

---

## 四、三个人怎么协作（重点）

**绝对不要三个人都往 main 分支直接推**，会互相覆盖。标准做法是每人一条分支：

```bash
git checkout -b feature/页面       # 建一条自己的分支并切过去
# ... 写代码 ...
git add . && git commit -m "页面：导入区支持拖拽"
git push -u origin feature/页面    # 第一次推这条分支要带 -u
```

然后在 GitHub 上点 **Compare & pull request** 发起合并请求（PR），
让队友看一眼再合并到 main。这就是"代码管理"这个分工的实际内容。

**每天开工前先拉最新代码**：

```bash
git checkout main
git pull
git checkout feature/页面
git merge main        # 把别人的改动合进来，早发现冲突早解决
```

**命名建议**（按本项目分工）：

- `feature/extract` —— 抽取引擎（改 `extractor.py`）
- `feature/db` —— 数据库（改 `db.py` / `schema.sql`）
- `feature/ui` —— 页面（改 `web/index.html`）

---

## 五、出错了怎么办

| 情况 | 处理 |
|---|---|
| 改坏了，想退回上次 commit | `git restore 文件名`（丢弃未提交的修改） |
| 提交了不该提交的文件（比如 notice.db） | `git rm --cached notice.db` 后写进 `.gitignore` 再 commit |
| 想撤销最近一次 commit 但保留改动 | `git reset --soft HEAD~1` |
| 忘了改了什么 | `git status` + `git diff` |
| 合并时出现 `<<<<<<<` 标记 | 打开文件，留下想要的那段，删掉标记和三行符号，再 add + commit |

**四条红线：**

1. 不要 `git push -f`（强推会抹掉队友的提交）
2. 不要把 `.db`、`__pycache__`、密码/token 提交上去（本项目的 `.gitignore` 已经挡住了）
3. 不要在 main 分支上直接改重要代码
4. 别人正在改的文件，你别同时大改（分好模块再动手）

---

## 六、本项目的现状

```
notice-demo/            ← 已经是一个 git 仓库（main 分支，1 次提交）
├── .gitignore          挡住 __pycache__ / *.db / .workbuddy
├── extractor.py        抽取引擎 —— feature/extract
├── db.py schema.sql    数据库 —— feature/db
├── web/index.html      页面 —— feature/ui
├── app.py              系统整合（串起来）
└── docs/git-guide.md   本文件
```

**可以马上做的练习**（两分钟）：

```bash
git status                       # 应该是 clean
echo "试一下" >> README.md        # 随便改一个字
git status                       # 看到 README.md 变红（modified）
git diff                         # 看到刚才加的那行
git restore README.md            # 撤销，回到干净状态
```

看懂这四步，你就已经会 Git 的核心了。
