# 五人协作方案（本项目版）

> 核心原则一句话：**先划文件边界，再并行开发；先冻接口，再动手写代码。**
> 五个人同时改同一个文件，用什么工具都会打架。

---

## 一、五个人怎么分（按文件划，不按"感觉"划）

| 角色 | 模块 | 独占的文件 | 交付物 / 验收标准 |
|---|---|---|---|
| A | 抽取引擎 | `extractor.py`、`notices/` | 七字段抽得准；收集 10 份真实通知做测试集 |
| B | 数据库 | `schema.sql`、`db.py`、`dbtool.py` | 六表可用；冲突 SQL 正确；能演示增删查改 |
| C | 页面 | `web/index.html`（只碰这一个） | 导入 / 清单 / 原文高亮 / 历史，交互不报错 |
| D | 整合 + 代码管理（你） | `app.py`、`main.py`、`.gitignore`、`docs/` | 仓库规范、接口联调、演示环境能一键跑 |
| E | 材料 + 答辩 | `docs/` 下的文案、路演 PPT | 用户调研、演示脚本、答辩问答准备 |

**规则：表格里"独占的文件"，只有对应的人能改。** 想改别人的文件，先在群里说一声，由他自己改，或者你提 PR 让他 review。

---

## 二、第一步不是写代码，是冻接口（最重要）

五个人的连接点只有一个：**抽取器输出的数据结构**。它现在长这样，任何人要改，必须先通知全员：

```json
{
  "source_file": "01-三创赛.txt",
  "title": "关于举办…的通知",
  "audience":  [{"value": "全体在校本科生", "evidences": [{"quote": "…", "span_start": 0, "span_end": 7}]}],
  "tasks":     [{"value": "登录系统完成报名", "evidences": [...]}],
  "materials": [{"value": "项目计划书", "evidences": [...]}],
  "deadline":  {"value": "2026-12-28 17:00", "evidences": [...]},
  "prerequisites": [{"value": "…", "evidences": [...]}],
  "entry_points":  [{"value": "https://js.bupt.edu.cn", "evidences": [...]}]
}
```

- **B 和 C 只依赖这个结构**：B 照着它建表，C 照着它渲染；
- A 在里面加字段可以（向下兼容），**改字段名 / 删字段必须提前一天通知**；
- 接口一冻，三个人就能真正并行，不用互相等。

---

## 三、GitHub 一次性设置（你来做，10 分钟）

1. **建仓库**（已有）：`notice-demo`
2. **加人**：Settings → Collaborators → 邀请 4 位队友（private 仓库免费，人数不限）
3. **保护 main**：Settings → Branches → Add branch protection rule
   - 分支名填 `main`
   - 勾 **Require a pull request before merging**
   - 勾 **Require approvals**，数量填 `1`
   - 这样谁都推不了 main，必须走 PR —— 这是防止互相覆盖的唯一硬保障

   > ⚠️ **注意套餐限制**：GitHub 免费账号的**私有仓库不支持分支保护**（该功能只对公开仓库免费开放）。
   > 如果找不到「添加规则」按钮或提示升级，有三个办法：
   > 1. 把仓库改成 **Public**：Settings → 拉到底 Danger Zone → Change visibility
   >    （比赛代码不是机密，公开后还能当作品链接写进报名材料）
   > 2. 申请 **GitHub Student Developer Pack**（education.github.com/pack，学生认证免费），
   >    通过后账号升级为 Pro，私有仓库也能开分支保护，还附赠 Copilot 等权益
   > 3. 都不做，靠**约定**：只允许推自己的 `feature/*` 分支，main 只接受 PR
   >    （能跑，但纯靠自觉，不适合长期）

4. **开看板**：Projects → New project → Board 模板，列设四栏：
   `待办 / 进行中 / 等 review / 已完成`
   每张卡就是一个 Issue，写清"谁做、做什么、什么算完成"
5. **每人本地配置**（很重要，否则提交记录全是同一个人）：

```bash
git config --global user.name "张三"
git config --global user.email "zhangsan@example.com"
```

---

## 四、每天的节奏（照做就行）

**早上开工（2 分钟）**

```bash
git checkout main
git pull                       # 拿到队友昨天的改动
git checkout feature/你的模块   # 没有就新建：git checkout -b feature/你的模块
git merge main                 # 把最新的 main 合进自己的分支，早合早轻松
```

**干活期间**

- 每完成一个小功能就 commit 一次（别攒一整天）
- 提交说明写清做了什么：`抽取：补上"截止"写在句中的日期识别`

**收工（5 分钟）**

```bash
git add .
git commit -m "页面：导入区支持拖拽 txt"
git push
```

然后去 GitHub 点 **Compare & pull request**，在描述里写"改了什么 / 怎么验证 / 会不会影响别人"，
右边 Reviewers 选一个人（通常是模块相邻的那个：A↔B、B↔D、C↔D）。

**合并规则**：至少 1 人 approve → 点 **Squash and merge** → 删掉分支。
合并由 PR 发起人自己点，不用等"管理员"。

---

## 五、怎么避免冲突（比解决冲突重要）

| 做法 | 为什么 |
|---|---|
| 一个文件只有一个人改 | 90% 的冲突都来自两人同时改同一文件 |
| 小步提交，一天推 2～3 次 | 冲突范围小，好改 |
| 每天早上先 pull | 落后太多才合并，冲突会翻几倍 |
| 跨模块改动先打招呼 | 比如 B 要改 `extractor.py` 的输出结构，先告诉 A 和 C |
| 不重排别人写的代码 | 移动、格式化会让 diff 变成整片红绿，没法 review |

**真遇上冲突了：**

```bash
git pull            # 或 git merge main
# 打开冲突文件，会看到：
#   <<<<<<< HEAD
#   你的代码
#   =======
#   队友的代码
#   >>>>>>> main
# 手动留下要的那段，删掉三行符号，然后：
python main.py      # 先确认还能跑
git add .
git commit -m "合并 main：解决冲突"
```

原则：**别慌，冲突不是错误，只是两个人改到了同一行，需要人来决定留哪个。**

---

## 六、两周里程碑（示例，可按实际竞赛时间改）

| 时间 | 全员目标 | 各自任务 |
|---|---|---|
| 第 1 周前半 | **接口冻结**（全员确认 JSON 结构） | A 收集真实通知；B 建表；C 搭页面骨架；D 跑通仓库与本地环境 |
| 第 1 周后半 | 各模块独立可跑 | A 补规则；B 冲突 SQL；C 渲染七字段；E 写调研与痛点 |
| 第 2 周前半 | **联调**（D 主导） | 页面接真实接口、修边界问题、准备演示数据 |
| 第 2 周后半 | 演示 + 材料 | E 出路演 PPT；全员过一遍问答；D 录一份演示备份视频 |

---

## 七、四条红线（违反会真的出事）

1. **不 `git push -f`** —— 会抹掉队友的提交，且很难恢复
2. **不直接改 main** —— 已用分支保护挡住，别去关掉它
3. **不提交 `*.db`、`__pycache__`、密码、token** —— `.gitignore` 已挡，别用 `git add -f` 强加
4. **不改别人独占的文件** —— 要改就提 PR 让本人 review

---

## 八、一句话总结

五个人的协作不是"一起写代码"，而是**先把接口定死，再把文件分净，然后用分支隔离、用 PR 合并、用看板同步进度**。
工具只是保证这三件事不被破坏，真正决定顺不顺的是分工表。
