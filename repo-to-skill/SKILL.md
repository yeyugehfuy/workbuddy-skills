---
name: repo-to-skill
description: 把纯文档类 GitHub 仓库（没有 SKILL.md 的书/知识库）合规地"造"成 WorkBuddy skill 的复用流程。当用户说"把这个仓库造成技能""这本书/这个指南没有 skill，帮我做一个""纯文档怎么变成 skill"时触发。核心是按许可分三种处理：Unlicense 全量打包、CC BY-NC 署名非商业打包、Proprietary 只做在线查阅型不留正文。
agent_created: true
---

# 文档仓库转 Skill

## 概述

很多有价值的仓库是纯 Markdown 文档（书、指南、知识库），没有 `SKILL.md`，不能直接被 WorkBuddy 当 skill 用。本流程把它们包装成可问答的 skill，同时守住许可红线。

## 第一原则：许可决定打包方式

**不要一刀切全量打包**。先读 LICENSE，按下表分流：

| 许可 | 处理方式 | 必须保留 |
|---|---|---|
| Unlicense / 公有领域 | 本地全量打包正文 | 无特别要求，建议附 `_SOURCE.json` |
| MIT / Apache-2.0 | 本地打包正文 | LICENSE + 版权声明 |
| CC BY / CC BY-NC | 本地打包正文（NC 限非商业） | 署名文件、说明是否修改、附原链接 |
| Proprietary / 自定义内容许可 | **不打包任何正文**，做"在线查阅型"薄 skill | SKILL.md 里写明红线 |

重点警惕自定义许可里"禁止批量下载、镜像、建数据库、用于 AI 训练/RAG/向量库"这类条款——它们正好禁止本地知识库型 skill 的本质。遇到就只做薄 skill，拒绝批量导出类请求。

详见 `references/license-decision.md` 与历史案例。

## 六步配方

### 1. 探查结构与许可

用 trees API 摸清规模与许可：

```
https://api.github.com/repos/OWNER/REPO/git/trees/HEAD?recursive=1
```

记录：分支、commit、md 数量、总字节、LICENSE 文件、是否有 README/SUMMARY 索引。脚本见 `scripts/probe_repos.py`。

### 2. 按规则筛正文

- 保留：正文 `.md`
- 排除：图片、构建产物、`docs/en/` 等重复语言版、`.en.md` 工作表、`.git` 目录
- 目的：减少体积和冗余，避免同一内容两份

### 3. 并发下载到 `references/`

- 保持原目录结构
- 线程池 12 并发 + 跳过已存在文件（断点续传）
- 保留中文文件名
- 清代理变量绕过 GitHub 502（见 `github-skill-installer` 的 Step 3）
- 脚本见 `scripts/build_skill.py`

### 4. 生成索引与来源标记

- `references/_INDEX.md`：每条 = 相对路径 + 首行标题，按目录分组
- `_SOURCE.json`：`repo` / `branch` / `commit` / `snapshotDate`
- 校验索引零断链（每个路径都能打开）

### 5. 写 SKILL.md

统一结构：
- **来源与许可**：仓库、commit、许可、是否修改、署名要求
- **正文在哪**：`references/_INDEX.md`
- **怎么答**：先读索引定位 → 再完整读 1–3 篇相关正文 → 用自己的话回答并附出处
- **边界**：专有许可写明禁止批量导出 / 建库 / RAG；不整目录扫描

### 6. 校验

- frontmatter 的 `name` / `description` 有效（逐行 split 解析，别用含 `\s` 的正则）
- 索引断链为零
- 无可执行代码（纯文档 skill 不应带脚本）
- 冒烟测试：问一个具体问题，确认能定位到正确文件并读出正文

## 在线查阅型薄 skill 的写法

当许可不允许打包正文时：

- 目录里**只有 SKILL.md**，不放任何正文副本。
- 运行时在线取 `content/README.md` 做目录定位，再按需打开 1–3 篇词条（raw URL）。
- 回答必须附原文链接；拒绝"全书整理成笔记 / 批量导出 / RAG / 向量库"类请求，并说明原因。
- 验证过 raw 目录和单篇词条可访问后再交付。

## 资源

- `references/license-decision.md`：许可判定细节与三个历史案例。
- `scripts/probe_repos.py`：结构、分支、许可、md 规模探查。
- `scripts/build_skill.py`：并发下载 + 断点续传 + 生成索引 + 断链校验。
