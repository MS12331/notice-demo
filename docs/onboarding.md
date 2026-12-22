# 新人上手（三步，10 分钟）

> 收到邀请邮件后照着做。全程只需要三条命令。

---

## 第一步：接受邀请

1. 打开邮箱，找 GitHub 发来的 **"You've been added to MS12331/notice-demo"**
2. 点邮件里的 **View invitation** → 在网页上点 **Accept invitation**
3. 没收到邮件就去 https://github.com/notifications 或直接打开
   https://github.com/MS12331/notice-demo —— 能看到仓库就说明已经加进来了

**没有 GitHub 账号？** 先注册（github.com → Sign up）：用户名建议用拼音或英文名（会出现在提交记录里），邮箱用常用的。

---

## 第二步：把代码拉到自己电脑

先装 Git（https://git-scm.com/download/win，一路默认即可），然后在桌面右键 → Git Bash Here：

```bash
git config --global user.name "你的名字"
git config --global user.email "你的邮箱"
```

> ⚠️ 这两行必须配，否则所有提交都会记成同一个人的名字，队友不知道是谁改的。

然后选一个放代码的目录：

```bash
cd ~/Desktop
git clone https://github.com/MS12331/notice-demo.git
cd notice-demo
```

---

## 第三步：跑起来

```bash
python app.py 8321
```

浏览器打开 `http://localhost:8321` → 点「载入示例通知」→「开始解析」，
看到 3 张卡片和一条「同日冲突」就说明环境 OK。

只装了 Python 就行，**不需要 pip install 任何包**。

---

## 日常流程（每天只需要记住这个顺序）

```bash
# 早上开工
git checkout main
git pull                    # 拿队友昨天的改动
git checkout -b feature/你的模块

# 干活：改代码，每完成一小块就提交一次
git add .
git commit -m "页面：导入区支持拖拽"

# 收工
git push -u origin feature/你的模块
```

然后去 GitHub 仓库页，会出现黄色的 **Compare & pull request** 按钮 → 点它 → 写清改了什么 → 让一个人 review → 合并。

**别直接往 main 推**（会被拒绝，main 有保护规则）。这不是限制，是防止互相覆盖。

---

## 你负责哪一块

| 模块 | 只改这些文件 |
|---|---|
| 抽取引擎 | `extractor.py`、`notices/` |
| 数据库 | `schema.sql`、`db.py`、`dbtool.py` |
| 页面 | `web/index.html` |
| 材料 | `docs/` |

**只改自己那几个文件**，别动别人的——这是减少冲突最有效的办法。
要改别人的文件，先在群里说一声。

---

## 遇到问题

**1. `git push` 卡住不动 / 报 Connection timed out**
校园网访问不了 GitHub。两个办法：
- 用手机热点；
- 或者跑仓库里的隧道：
  ```bash
  python tools/gh-tunnel.py                    # 终端 1 开着别关
  git -c http.proxy=http://127.0.0.1:8899 push # 终端 2
  ```

**2. 提示 `could not read Username` / `Authentication failed`**
不是密码问题。GitHub 不接受密码，要用 Personal Access Token：
https://github.com/settings/tokens/new → 勾 `repo` → 生成 → 复制 `ghp_xxx`
推送时用户名填 GitHub 用户名，密码粘贴这串 token。

**3. 合并时看到 `<<<<<<<` 标记**
不是出错，是两个人改了同一行。手动留下要的那段，删掉 `<<<<<<<`、`=======`、`>>>>>>>` 三行，跑一遍 `python main.py` 确认能跑，再 `git add . && git commit`。

**4. 想撤销自己改坏的文件**
```bash
git restore 文件名     # 丢弃未提交的修改
```
