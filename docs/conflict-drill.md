# 分支合并演练记录

> 这是「Git 分支与合并」学习项的演练文件，故意制造冲突再手动解决，
> 用来练习 feature 分支 → 合并回 main 的完整流程。

## 演练过程

在 `main` 和 `feature/conflict-drill` 两个分支上，对**同一个文件**写了不同内容并各自提交，
再合并时 Git 无法自动判断保留哪边，于是报 `CONFLICT (add/add)`，需要手动解决。

- 演练人：成员 D（网站和系统负责人）
- 冲突类型：add/add（双方新增同一文件），与"双方改同一行"的 modify/modify 同类
- 演练目标：掌握 `git status` 看冲突、`git add` 标记已解决、合并后跑测试确认没改坏

## 解决冲突的三步

1. `git status` —— 看到 `AA docs/conflict-drill.md`，确认冲突文件
2. 打开文件，删掉 `<<<<<<<` / `=======` / `>>>>>>>` 标记，保留两边合理内容（本文件即解决后的结果）
3. `git add docs/conflict-drill.md` 标记已解决，再 `git commit` 完成合并

## 验收

合并后运行 `python main.py` 与 `python -m unittest discover tests -v` 均正常，
说明冲突解决没有改坏代码。
