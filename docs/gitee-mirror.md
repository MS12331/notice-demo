# 切换到 Gitee 作为主仓库（GitHub 保留镜像）

## 为什么切

GitHub 在当前网络下**不可用**（实测：`github.com` 所有 IP 均超时，仅 `api.github.com` 通），
表现为域名级拦截，换 IP 也没用。而 Gitee 网页和 git 协议都正常。

**代码托管只是工具，不该成为团队进度的瓶颈。** 所以：

- **Gitee = 主仓库**：队友从这里克隆、推分支、开 PR
- **GitHub = 镜像**：网络好的时候 `git push origin` 同步一次，用于对外展示

一个本地仓库可以同时挂两个 remote，互不干扰。

---

## 一次性设置（10 分钟，只有你做）

### 1. 注册 / 登录 Gitee

https://gitee.com → 注册（手机号即可）

### 2. 新建仓库

右上角 `+` → **新建仓库**

| 项 | 填什么 |
|---|---|
| 仓库名称 | `notice-demo` |
| 路径 | 自动生成，记住它（如 `gitee.com/你的用户名/notice-demo`） |
| 是否开源 | **私有**（免费版私有仓库有成员数上限，5 人以内没问题；人多了就转公开） |
| 初始化仓库 | **全都不勾**（不要 README、不要 .gitignore、不要许可证） |

### 3. 本地加 remote 并推送

在项目目录执行（把 `你的用户名` 换掉）：

```bash
cd C:/Users/weijinlin/WorkBuddy/2026-10-28-19-22-21/outputs/notice-demo

git remote add gitee https://gitee.com/你的用户名/notice-demo.git
git push gitee main
git push gitee demo-script
```

> ⚠️ 不要用 Gitee 网页的「从 GitHub 导入」——那是让 Gitee 服务器去拉 GitHub，
> 它现在大概率也拉不动。**从本地推**才是可靠路径。

### 4. 让 gitee 成为默认推送目标

```bash
git push -u gitee main                 # 把 main 的上游改到 gitee
git checkout demo-script
git push -u gitee demo-script
```

以后直接 `git push` 就是推到 Gitee，不用带参数。

---

## 队友怎么用

把仓库地址换成 Gitee 的（其余流程完全一样）：

```bash
git clone https://gitee.com/你的用户名/notice-demo.git
```

邀请队友：仓库页 → **管理** → **仓库成员管理** → 添加成员 → 角色选「开发者」
（GitHub 里叫 Write，Gitee 叫开发者，权限等价：能推分支、开 PR，不能改仓库设置）

---

## 日常怎么保持两个仓库同步

平时只推 Gitee：

```bash
git add .
git commit -m "页面：导入区支持拖拽"
git push
```

网络好的时候（热点 / 深夜 / 换宽带），顺手同步一次 GitHub：

```bash
git push origin main          # origin = GitHub
git push origin demo-script
```

如果 GitHub 推不动就跳过，**不影响团队协作**。

---

## 注意事项

1. **两边的分支是分开的**。在 Gitee 合并了 PR，GitHub 上不会自动同步，需要
   `git push origin main` 手动推一次。
2. **Gitee 也有保护分支**：仓库 → 管理 → 保护分支 → 保护 `main`，勾选禁止直接推送。
   免费版功能比 GitHub 简单，能设就设，不能设就靠约定。
3. **README 里的仓库链接要改**：对外展示时用 GitHub 链接（评委更认），
   团队内部协作说明用 Gitee 链接。
4. **别把 `.db` 传上去**：`.gitignore` 已经挡住了，两个平台都生效。
