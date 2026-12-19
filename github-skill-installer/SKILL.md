---
name: github-skill-installer
description: 从 GitHub 仓库或微信公众号文章批量发现、核实、安全审计并安装 WorkBuddy skill 的复用流程。当用户给出 GitHub 链接、文章链接，说"把这个/这些 skill 装了""文章里的技能都安装""帮我找这个仓库里的 skill"时触发。解决"看着像 skill 其实不是""推荐市场搜不到""批量下载撞超时""代理导致 GitHub 502"等常见问题。
agent_created: true
---

# GitHub Skill 批量发现与安装

## 概述

把反复出现的"给一个链接 → 装 skill"做成固定流程。关键是**先判定再安装**：很多看起来像 skill 的仓库其实是纯文档或独立软件，必须逐个判定；安装前必须做安全审计。

## 核心原则

1. **先判定再动手**。给出的是仓库/文章链接时，先确认每个项目是否真的含 `SKILL.md`，不要凭 README 或标题猜。
2. **市场优先，GitHub 兜底**。推荐市场（BuiltinMarket / SkillHub）能搜到的优先从市场装；搜不到再走 GitHub。
3. **不重复安装**。装前扫一遍 `~/.workbuddy/skills/`，已存在的只报告，不重装。
4. **安全审计先行**。任何带脚本的 skill 安装前必须读完所有脚本，确认无外联、无凭据读取、无删除、无 eval/exec。
5. **许可决定打包方式**。见 `references/license.md`；纯文档仓库转 skill 转给 `repo-to-skill`。
6. **跨账号偏好**。用户有多个 WorkBuddy 账号；跨账号传递时，优先让对方直接口述安装指令，而不是本机打包 zip 传过去。

## 工作流

### Step 1: 提取候选项目

- 公众号文章：抓出文中所有 GitHub 仓库链接（`github.com/OWNER/REPO`），去重。
- 单仓库链接：直接作为候选。
- 记下用户原话，尤其是"都装了"这类范围要求。

### Step 2: 逐个核实是否真 skill

用 GitHub trees API 取文件清单：

```
https://api.github.com/repos/OWNER/REPO/git/trees/HEAD?recursive=1
```

判定规则：
- 根目录或 `skills/<name>/` 下存在 `SKILL.md` → 真 skill。
- 只有 `.md` 文档、没有 `SKILL.md` → 纯文档仓库，不是 skill（若要改成 skill，转给 `repo-to-skill`）。
- 是独立 App（有 Electron 结构、release 安装包、无 skills 目录）→ 不是 skill，明确告诉用户。

注意：`SKILL.md` 的 frontmatter 至少要有 `name` 和 `description`；校验时逐行 split 解析，不要在 bash 双引号里塞含 `\s` 的正则（会被转义弄坏，误报 MISSING）。

### Step 3: 处理网络与下载

本机 GitHub 可能走代理返回 502。清空代理环境变量后直连：

```bash
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY \
    -u ALL_PROXY -u all_proxy -u NO_PROXY -u no_proxy <cmd>
```

- `raw.githubusercontent.com` 直连通常正常；release 资产会 302 到 `release-assets.githubusercontent.com`，也可直连。
- 批量下载用线程池（12 并发）+ 跳过已存在文件（断点续传）。串行下载几百个文件会撞 120 秒超时被 SIGTERM。
- 保留中文文件名，不要用 ASCII 重命名。

### Step 4: 安全审计

读 `references/audit-checklist.md`，重点检查：
- 有无 `.py` / `.js` / `.sh` / `.bat` / `.ps1`；
- 有无 `eval` / `exec` / `subprocess` / `socket` / `requests` / `urllib.request` / `os.system` / `shutil.rmtree`；
- 有无外联、上传、凭据读取、删除操作；
- 网络访问是否只指向声明的只读 API。

给出 P0/P1/P2 结论后再安装。有脚本不等于不安全，但要逐条说明它实际做了什么。

### Step 5: 安装到正确位置

WorkBuddy 用户级 skill 目录是 `~/.workbuddy/skills/<name>/`，**不是** `npx skills add` 的默认路径。即使上游 README 给的是 `npx skills add ...`，也要手动把文件放到 WorkBuddy 目录。

- 真 skill：复制整个 skill 目录（含 references / scripts）。
- 市场来源：会带 `_skillhub_meta.json`，保留。
- 单文件 skill：只有 `SKILL.md` 也可以，属正常结构。
- 运行时现取正文的 skill（本地没有 book/）：检查兜底 URL 是否可用，属预期而非缺文件。

### Step 6: 生效与回报

- skill 列表在会话启动时加载，**需要新开一个对话**才出现在可用技能里。
- 汇报：装了哪些、跳过了哪些、为什么（已有 / 不是 skill / 许可不允许 / 市场无货）。
- 同名不同来源（如官方版与改编版）触发词重叠时，明确告知用户可二选一，不擅自删除。

## 资源

- `references/audit-checklist.md`：安全审计逐项清单与历史判定案例。
- `references/license.md`：常见许可对打包与分享的限制。
- `scripts/fetch_skills.py`：trees API 清单 + raw 批量下载脚本（可复用）。
- `scripts/probe_repos.py`：仓库结构、分支、许可、md 规模探查脚本。
