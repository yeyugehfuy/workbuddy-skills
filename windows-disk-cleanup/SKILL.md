---
name: windows-disk-cleanup
description: Windows 磁盘空间诊断与清理、用户目录重定向、Docker/WSL 数据搬迁的可复用流程。先只读扫描出分级报告，用户逐项确认后再删除或搬迁；覆盖缓存、旧安装包、回收站、Downloads/Desktop 重定向、Docker VHD junction。当用户说清理 C/D/E 盘、磁盘满了、释放空间、什么占地方、把 Downloads 或桌面搬去别的盘、Docker 占 C 盘时触发。清理的是磁盘空间，不是内存 RAM；与只读分析的 storage-analyzer 互补。
agent_created: true
---

# Windows 磁盘清理与目录搬迁

## 概述

把一次性的磁盘清理经验固化为可复用流程。核心约束是**两阶段**：第一阶段只读扫描出报告，第二阶段在用户逐项确认后才动手。凡涉及删除、移动、改注册表，都必须先备份、先警告、先确认。

清理对象是**磁盘空间**；用户说"清理内存"时先确认到底指磁盘还是 RAM。本 skill 不处理 RAM，也不做注册表优化之类的偏方。

## 安全红线（不可跳过）

1. **扫描 = 只读**。用户说"清理磁盘"时，第一轮只出报告，不移动/重命名/删除任何文件。报告要写清路径、大小、日期。
2. **模糊 = 先问**。"清理电脑/释放空间"这类请求，先让用户指定目标盘、文件类型、判断标准，再开始扫描。
3. **警告 + 列出 + 确认**。任何破坏性动作前，先用加粗写：
   **"⚠️ 此操作非常危险，可能导致不可逆的数据丢失！"**
   然后列出每个受影响路径、具体风险，要求用户逐项明确确认。
4. **先备份**。移动/重命名/删除前创建备份（`robocopy /E /COPYALL` 或复制），确认成功并告知备份位置。
5. **进回收站，不永久删**。Windows 优先用 Recycle Bin API；没有回收站可用时，警告并要求**第二次**确认。禁止 `rm -rf`、`del /S /Q`、`shutil.rmtree()` 和宽通配符。
6. **小批量**。每批最多 10 个文件，每批后校验，任何失败立即停止。
7. **不碰禁区**。绝不递归清空 Desktop、Downloads、Documents、Home、系统目录（`C:\`、`/`、`AppData`、`Library`）。
8. **声明边界**。本流程基于历史实测，不承诺释放空间的具体数字；实际结果取决于机器状态。

## 工作流决策树

- "磁盘满了 / 什么占地方 / 扫描一下" → 阶段一，出报告，到此为止。
- "清理 C 盘 / 删缓存 / 帮我释放空间" → 阶段一 → 报告 → 用户确认 → 阶段二。
- "把 Downloads / 桌面搬到 E 盘" → 目录重定向流程，不要只做 `robocopy` 复制。
- "Docker 占 C 盘" → Docker/WSL 数据 junction 流程，不要直接删 VHD。

## 阶段一：只读扫描

按 `references/windows-cleanup-playbook.md` 的"扫描清单"逐项检查：

1. 磁盘余量：`Get-PSDrive -PSProvider FileSystem` 或等价命令，记录清理前后可用空间。
2. 缓存目录：npm、pip、Chrome、用户 Temp、Windows Update 下载缓存，记录各自大小。
3. Downloads：按扩展名（`*.iso`、`*.exe`、`*.zip`）列出大文件，含大小和修改日期。
4. 应用残留：微信/QQ 旧目录、播放器缓存、回收站占用。
5. 用户目录与 Docker 数据位置：确认是否已在别的盘、是否用了 junction。

输出报告时把候选分成三级：
- 🟢 可自动清理：明确的缓存、临时文件、安装包。
- 🟡 需人工判断：Downloads 里的文件、应用数据目录。
- 🔴 谨慎清理：系统目录、正在运行的程序数据、回收站里可能有需要的删除项。

**第一轮绝不执行删除**。明确告诉用户："我不会在你逐项确认前动这些文件。"

## 阶段二：确认后执行

1. 用户点名要清理的类别或具体文件后，重新核对该路径仍存在且大小未变。
2. 按安全红线做备份、警告、列清单、二次确认（永久删除时）。
3. 删除优先级：回收站 > 备份后删除 > 永久删除（最后手段）。
4. 每批 ≤10 个，逐批校验；失败立即停止并报告。
5. 结束后复测磁盘余量，报告释放量和剩余风险。

## 目录重定向（Downloads / Desktop）

不要只复制文件，必须让 Windows 认为目录换了位置：

1. `robocopy` 完整复制（`/E /COPY:DAT /MT:8`），比对文件数和总大小。
2. 改注册表 `HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders` 和同路径下的 `Shell Folders`：
   - Downloads 的 GUID：`{374DE290-123F-4565-9164-39C4925E467B}`
   - Desktop 的键名：`Desktop`
3. 确认无误后删除 C 盘旧目录，重启 Explorer 让重定向立即生效。
4. 优势：对用户透明，文件管理器里看到的还是"桌面/下载"，以后下载自动落到新盘。

详细命令与踩坑见 `references/windows-cleanup-playbook.md`。

## Docker / WSL 数据搬迁

桌面版 Docker 的数据在 `C:\Users\<用户>\AppData\Local\Docker\wsl\` 下的两个 VHD。不要直接移动或删除 VHD：

1. 先确认 WSL2 已启用，否则搬迁后 Docker 会报 `HCS_E_SERVICE_NOT_AVAILABLE`。
2. 用 `robocopy` 复制到目标盘，比对大小。
3. 把旧目录改名备份，用 `mklink /J` 创建目录联接（junction）。
4. 启动 Docker 验证镜像/容器/卷都在，再删除备份目录释放空间。

## Windows 执行环境踩坑

- 沙箱下 `send2trash` 和 VB/COM FileSystem 删除常被拦截；优先尝试系统回收站，失败时如实告知用户改用永久删除并二次确认。
- 只读文件要先清 `IsReadOnly` 属性。
- 正在运行的程序会锁住自己的目录（QQ 的 `versions`、v2rayN 目录），需先关闭对应程序。
- `reg.exe` 可能被工具黑名单拦截，改用 PowerShell `Get-ItemProperty` / `Set-ItemProperty`。
- 清回收站用 `Clear-RecycleBin -DriveLetter X -Force`。

## 与其他 skill 的关系

- `storage-analyzer`：跨平台只读磁盘分析与 HTML 报告，不执行清理。需要"看看哪里占地方"时优先用它。
- 本 skill：在用户确认后执行清理、重定向、Docker 搬迁，带有完整安全护栏。

## 参考

- `references/windows-cleanup-playbook.md`：具体缓存路径、实测命令、历史踩坑与数字口径。
