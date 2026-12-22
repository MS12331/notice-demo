# GitHub 打不开怎么办（实测诊断版）

## 一、先分清是哪一类问题

| 现象 | 说明 | 去向 |
|---|---|---|
| 网页转圈、最后超时打不开 | **网络层**问题，和账号无关 | 看第二节 |
| 页面能打开，输密码后报错 | 账号问题：密码错 / 需要 2FA / 账号被锁 | 看第四节 |
| 能打开网页，但 `git push` 报 403 | 认证问题：需要用 Personal Access Token 而不是密码 | 看第四节 |

**别急着改密码**——大部分"登不上"其实是第一步，改密码没用。

---

## 二、怎么自己判断（三条命令）

在项目目录打开终端：

```bash
# 1. DNS 有没有被污染：能解析出 20.x / 140.x 开头的 IP 就正常
nslookup github.com

# 2. 连接通不通：正常会返回 200，超时返回 000
curl -sS -o /dev/null --max-time 10 -w "%{http_code}\n" https://github.com

# 3. git 能不能连：正常会打印一串 commit，超时则一直挂着
git ls-remote https://github.com/git/git HEAD
```

**实测样本（2026-11-05，校园网）**

| 检查项 | 结果 | 含义 |
|---|---|---|
| `nslookup github.com` | `20.205.243.166` | DNS 正常，不是污染 |
| `https://www.baidu.com` | 200（0.35s） | 本机网络正常 |
| `https://github.com` | **000（超时 12s）** | 443 连接被丢包 |
| 直连 `20.205.243.166` | 000（超时） | 与域名无关，TCP 层被挡 |
| `git ls-remote` | 超时 20s（退出码 124） | 命令行也进不去 |
| `raw.githubusercontent.com` | 301 | 部分子域仍可通，不是全站封禁 |
| `gitee.com` | 200 | 国内替代源可用 |

结论：**DNS 正常 + 连接超时 = 这个网络到 github.com 的线路有问题**，换密码、重装浏览器都无效。

---

## 三、三条出路（按省事排序）

### ① 换网络（30 秒验证，最推荐先做）

用手机热点，或换家里的宽带。如果热点能打开，就确认是当前校园网线路的问题，不是账号。

> 如果学校提供校园 VPN / 网络出口服务，走它通常可以恢复访问。

### ② 把 Gitee 作为团队主仓库（国内可用，最稳）

```bash
# 在 gitee.com 注册并建空仓库后：
git remote add gitee https://gitee.com/你的用户名/notice-demo.git
git push -u gitee main
```

队友改用 gitee 地址：

```bash
git clone https://gitee.com/你的用户名/notice-demo.git
```

以后 GitHub 能上了再加一个 remote 同步过去（一个仓库可以同时有 origin 和 gitee 两个 remote）：

```bash
git remote add origin https://github.com/你的用户名/notice-demo.git
git push origin main
```

### ③ 只想拉取别人的开源仓库：用镜像加速

```bash
git clone https://gitclone.com/github.com/用户名/仓库名
```

注意：镜像站只适合**拉取**，不适合日常推送和协作，且站点会失效，别当长期方案。

---

## 四、如果网页能打开但登录失败

1. **密码错**：GitHub 现在可能要求 **2FA**（两步验证，手机验证码/恢复码）
2. **`git push` 用密码报 403**：GitHub 早已禁止密码推送，必须用 **Personal Access Token**
   - Settings → Developer settings → Personal access tokens → Tokens (classic) → 勾 `repo` → 生成
   - 推送时用户名填账号，密码处粘贴 `ghp_xxx`（只显示一次，存好）
3. **账号被锁**：连续输错会临时锁定，等 15 分钟或走邮箱找回

---

## 五、最重要的一点

**GitHub 上不去，你的代码一点都不会丢。**

`git commit` 是把存档写进本机的 `.git/` 文件夹，完全不依赖网络。
网络恢复后 `git push` 一次就能全部传上去。所以：

```bash
git status        # 本地照常工作
git add .
git commit -m "…"
# push 失败不用管，等能连上再推
```

队友之间临时传代码，也可以直接打包 `.git` 目录外的源码文件（`git archive`），或先推到 Gitee。
