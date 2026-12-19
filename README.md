# WorkBuddy Skills

自己写的几个 WorkBuddy skill，全部基于实际踩坑经验整理。

## 怎么用

把这个仓库的地址发给你的 AI（WorkBuddy / CodeBuddy 等），说一句：

> 帮我安装这个链接里的 skill：https://github.com/yeyugehfuy/workbuddy-skills

或者只装某一个：

> 帮我安装这个链接里的 `windows-disk-cleanup` skill：https://github.com/yeyugehfuy/workbuddy-skills/tree/main/windows-disk-cleanup

AI 会自动找到每个子目录里的 `SKILL.md`，审计后装到 `~/.workbuddy/skills/`。**装完要新开一个对话才会出现在可用技能列表里。**

## 有哪些

| 目录 | 干什么 |
|---|---|
| `windows-disk-cleanup` | Windows 磁盘清理：先只读扫描分级报告，确认后才删；含目录重定向与 Docker WSL 数据搬迁 |
| `github-skill-installer` | 从 GitHub / 公众号文章批量发现、核实、审计、安装 skill |
| `repo-to-skill` | 把纯文档仓库按许可合规地改造成 skill（Unlicense / CC BY-NC / 专有三种策略）|
| `skill-inventory-export` | 扫描本机全部 skill 并导出功能汇总 Excel |
| `windows-admin-script` | Windows 提权批处理：编码、引号、UAC、提权清理后回到普通权限 |

每个目录都是标准 skill 结构：`SKILL.md` + `references/` + `scripts/`，没有外部依赖，脚本只用 Python 标准库。

## 许可

本仓库中由作者原创的 `SKILL.md`、文档与脚本可自由使用、修改和分享（MIT）。脚本中引用的第三方仓库内容请遵循各自原始许可；`repo-to-skill/references/license-decision.md` 有判定规则。
