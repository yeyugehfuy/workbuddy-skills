---
name: skill-inventory-export
description: 扫描本机所有 WorkBuddy skill 并导出功能汇总 Excel 的复用流程。当用户说"总结我的全部 skill""导出 skill 清单/功能表""看看我有哪些技能""把 skill 整理成表格"时触发。产出含分类概览（公式+图表）与技能清单（筛选+冻结+下拉+分类底色）两个工作表，并包含 Windows 上 buildxlsx 保存后文件被锁的已知处理方式。
agent_created: true
---

# Skill 清单汇总导出

## 概述

把"我有哪些 skill、分别干什么"做成一份可筛选、可整理的 Excel。数据源是本机 `~/.workbuddy/skills/` 下的真实文件，**现场扫描，不靠记忆转写**。

## 工作流

### Step 1: 现场扫描

遍历用户级 skill 目录（`~/.workbuddy/skills/`），也检查项目级 `.workbuddy/skills/`。对每个 skill 读取：
- `SKILL.md` 的 frontmatter：`name`、`description`、版本（若有）
- 文件总数、代码文件数（`.py/.js/.sh/.bat/.ps1`）
- 市场元信息（`_skillhub_meta.json`）里的显示名、版本、来源
- 触发方式：从 description 里提取，必要时人工补读多行 YAML

输出字段固定 9 列：技能名、类别、功能说明、触发方式、来源、版本、文件数、代码文件、备注。

注意：
- frontmatter 校验用逐行 split 解析，不要在 bash 双引号里用含 `\s` 的正则（转义会弄坏，误报 MISSING）。
- 有些"skill"是非标准结构（容器目录、无根 SKILL.md、插件安装文档），在备注里说明，不要漏掉。

### Step 2: 归类

按用途分类，历史用过的 6 类：
内容创作与传播 / 人生决策与成长 / 工程与 AI 协作 / 文件与系统工具 / 创业与商业 / 生活实用

分类是人工判断，不是机械规则；同类触发词相近的（如两个人生指南 skill）在备注里标出"同源，建议二选一"，但不擅自删除。

### Step 3: 落素材

在 `$CWD/.sheet-materials/<YYYYMMDD_HHMMSS>/` 下写：
- `skills_data.json`：扫描结果，UTF-8，字段与上面 9 列一致
- `index.md`：说明数据来源、数字写法、用户偏好（中文表头、按类别筛选、功能说明列够宽）

数据由脚本扫描写入，**不要手抄进 spec**。

### Step 4: 走表格生成流程

按 `workbuddy-sheetagent` → `workbuddy-sheet-generation` 流程：
1. 创建工作目录 `.<文件名>.ref/`
2. 读 `schema_principle.md` + `build_spec.md` + `stats.md` 范式
3. 写 `spec.mjs`：从 `skills_data.json` 读入，生成两个 sheet
   - `分类概览`：COUNTIF / SUMIF 引用明细 + 占比（带分母空值/0 保护）+ 柱状图
   - `技能清单`：自动筛选、冻结表头+首列、类别/来源下拉、分类底色条件格式、长文本列 wrap
4. 跑 `buildxlsx.mjs`

### Step 5: Windows 保存坑（必读）

在本机 Windows 上，`buildxlsx.mjs` 的 `save_file` 会锁住 `.building-<pid>.xlsx` 临时文件，`rename` 到正式名必然报 `EBUSY: resource busy or locked`。换文件名重试也一样，不是中文路径问题。

处理办法：
1. 看到日志出现 `STAGE:GATE`（公式全部算出且无错误）和 `STAGE:AIGC`，说明临时文件已是完整成品。
2. 进程退出（finally 会 `close_file` 释放锁）后，手动把 `.building-*.xlsx` 改名为正式文件名。
3. 用 `unzip -t` 检查压缩包完整性。
4. 用 sheetagent 回读校验：工作表名、行数、关键公式结果。
5. **不要因为脚本 exit=1 就判定产物损坏**，也不要删掉临时文件。

### Step 6: 交付

- 文件名带日期后缀（如 `我的Skill功能汇总_YYYYMMDD.xlsx`），避免覆盖旧版。
- 汇报：skill 总数、分类计数、总文件数/代码文件数、新增了哪些。
- 提醒用户：新增/删除 skill 后需要重新导出才会同步。

## 资源

- `scripts/scan_skills.py`：扫描用户级 skill 目录，输出 JSON + 逐项详情。
- `references/spec-template.md`：spec.mjs 的两个 sheet 结构模板与字段映射。
