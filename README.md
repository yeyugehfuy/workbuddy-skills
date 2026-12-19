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

## Codex 系统 Skill

以下为第三方系统技能，保留各目录中的 Apache 2.0 许可。部分功能需要 Codex 或 ChatGPT 提供的工具。

### 图片与文档

| 目录 | 干什么 | 什么时候用 | 来源 |
|---|---|---|---|
| `imagegen` | 根据文字或参考图生成、修改位图，适合插画、照片、透明背景素材 | 生成图片、改图、制作素材 | Codex 系统 |
| `openai-docs` | 查阅 OpenAI 官方资料，解答 Codex 和 ChatGPT 使用问题，指导 API 入门与模型迁移 | 查官方用法、配置 Codex、接入 API | Codex 系统 |

### 技能开发与安装

| 目录 | 干什么 | 什么时候用 | 来源 |
|---|---|---|---|
| `skill-creator` | 编写或更新 Skill，组织说明、脚本和参考资料 | 想把重复流程做成 Skill、修改已有 Skill | Codex 系统 |
| `skill-installer` | 列出可安装技能，从精选列表或 GitHub 仓库安装 Skill | 安装某个 Skill、查看可安装列表 | Codex 系统 |

## 许可

本仓库中由作者原创的 `SKILL.md`、文档与脚本可自由使用、修改和分享（MIT）。脚本中引用的第三方仓库内容请遵循各自原始许可；`repo-to-skill/references/license-decision.md` 有判定规则。

上述 Codex 系统 Skill 按各自目录内的 Apache 2.0 许可使用。
