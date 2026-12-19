# Windows 清理实操手册

本文件是 `windows-disk-cleanup` 的详细参考。所有路径和命令基于 Windows 10/11 + PowerShell 5.1 实测；执行前按 SKILL.md 的安全红线走，不要跳过确认。

## 1. 只读扫描命令

```powershell
# 磁盘余量
Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{n='UsedGB';e={[math]::Round($_.Used/1GB,1)}}, @{n='FreeGB';e={[math]::Round($_.Free/1GB,1)}}

# 用户目录占用（顶层，只读）
Get-ChildItem C:\Users\<用户> -Directory -Force | ForEach-Object {
  $s = (Get-ChildItem $_.FullName -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
  [pscustomobject]@{ Path=$_.FullName; MB=[math]::Round($s/1MB,1) }
} | Sort-Object MB -Descending | Format-Table -Auto
```

大目录递归扫描可能很慢，先用顶层占用定位，再对 Top N 深入。

## 2. 常见缓存位置（🟢 可自动清理）

| 缓存 | 典型路径 | 清理方式 |
|---|---|---|
| npm | `%AppData%\npm-cache` | `npm cache clean --force` |
| pip | `%LOCALAPPDATA%\pip\Cache` | `pip cache purge` |
| Chrome | `%LOCALAPPDATA%\Google\Chrome\User Data\Default\Cache` | 关浏览器后删 Cache 目录内容 |
| 用户 Temp | `%LOCALAPPDATA%\Temp` | 删里面内容，不删 Temp 本身 |
| Windows Update | `C:\Windows\SoftwareDistribution\Download` | 需停 `wuauserv` 服务，谨慎 |

历史实测：这几项合计约 2.5 GB（npm 1.17 GB、pip 303 MB、Chrome 597 MB、Temp 631 MB）。数字仅作量级参考，实际以扫描为准。

## 3. Downloads 旧安装包（🟡 需人工判断）

按扩展名列出大文件，交用户逐项确认：

```powershell
Get-ChildItem C:\Users\<用户>\Downloads -File -Include *.iso,*.exe,*.zip -Recurse |
  Sort-Object Length -Descending |
  Select-Object FullName, @{n='MB';e={[math]::Round($_.Length/1MB,1)}}, LastWriteTime
```

历史实测：筛出 11 个旧安装包/ISO（Win10 ISO、旧版 WorkBuddy、微信开发者工具、v2rayN 压缩包等）共约 6.6 GB。

## 4. 应用残留与回收站（🟡 / 🔴）

- 旧版微信 `WeChat Files` 可能几十 GB，但要先确认新版 `xwechat_files` 的备份是否已迁移，不能盲删。
- 播放器 Temp 缓存（如酷狗）需先关闭程序，否则文件被锁。
- 清回收站：`Clear-RecycleBin -DriveLetter E -Force`。回收站里有用户可能还要的东西，属于 🔴，必须先问。

历史实测：E 盘一次清理 = 旧微信 38.51 GB + 酷狗 Temp 11.8 GB + 回收站 21.96 GB + 几个压缩包，合计约 53 GB。

## 5. 删除方法与环境坑

**优先级**：系统回收站 > 备份后删除 > 永久删除。

| 方法 | 环境表现 | 备注 |
|---|---|---|
| `send2trash` / PowerShell COM FileSystem | 沙箱 + 安全策略下常被拦截 | 先试，失败就说明情况 |
| `os.remove` 逐文件 | 可成功，但慢 | 适合小批量 |
| `[System.IO.Directory]::Delete(path, $true)` | 成功率高，速度快 | 永久删除，需二次确认 |
| `Clear-RecycleBin -DriveLetter X -Force` | 可用 | 指定盘符，别清全部 |

- 只读文件：`Get-ChildItem -Recurse | Where-Object IsReadOnly | ForEach-Object { $_.IsReadOnly = $false }`。
- 运行中程序会锁目录：QQ 的 `versions`、v2rayN 目录，先关闭程序再删。
- `reg.exe` 可能被程序黑名单拦截，改用 PowerShell cmdlet 读写注册表。
- 永久删除属于高风险，必须先警告 + 列出路径 + 单独确认，不可因为"之前这么干过"就默认跳过。

## 6. 用户目录重定向（robocopy + 注册表）

```powershell
# 1. 完整复制（示例：Downloads → E:\Downloads）
robocopy "C:\Users\<用户>\Downloads" "E:\Downloads" /E /COPY:DAT /MT:8

# 2. 比对文件数和总大小后再改注册表
$base = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders'
Set-ItemProperty -Path $base -Name '{374DE290-123F-4565-9164-39C4925E467B}' -Value 'E:\Downloads'
Set-ItemProperty -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders' -Name '{374DE290-123F-4565-9164-39C4925E467B}' -Value 'E:\Downloads'

# Desktop 用键名 Desktop，同样改两处

# 3. 重启 Explorer 生效
Stop-Process -Name explorer -Force
```

注意：
- `robocopy /MT:8` 多线程，9 GB 约 18 秒，比单线程快很多。
- 改完注册表必须重启 Explorer，否则用户看到的还是旧路径。
- 删除 C 盘旧目录前确认复制完整；有只读文件先清属性。
- 重定向后对用户透明：文件名不变、下载默认落新盘，是最省心的方案。

## 7. Docker / WSL 数据搬迁（junction）

Docker Desktop 数据在 `C:\Users\<用户>\AppData\Local\Docker\wsl\`：
- `disk\docker_data.vhdx` — 镜像/容器数据，约 10 GB
- `main\ext4.vhdx` — WSL 系统盘，约 0.1 GB

流程：

```powershell
# 1. 确认 WSL2 可用
wsl --status

# 2. 复制到目标盘
robocopy "C:\Users\<用户>\AppData\Local\Docker\wsl" "E:\DockerData\wsl" /E /COPY:DAT /MT:8

# 3. 旧目录改名备份，创建 junction
ren "C:\Users\<用户>\AppData\Local\Docker\wsl" wsl_backup
mklink /J "C:\Users\<用户>\AppData\Local\Docker\wsl" "E:\DockerData\wsl"
```

- 若 WSL2 未启用，Docker 会报 `HCS_E_SERVICE_NOT_AVAILABLE`——这是系统功能问题，不是搬迁失败，先在"启用或关闭 Windows 功能"里打开"虚拟机平台"/"适用于 Linux 的 Windows 子系统"。
- 启动 Docker 验证镜像、容器、卷都在，再删除 `wsl_backup`。
- 注册表里 WSL 的 BasePath 可能是 `\\?\C:\...\wsl\main`，junction 创建后仍可正常访问。

## 8. 历史成果口径（仅参考，不是承诺）

- 7/26–7/27 两天：C 盘已用 183.8 GB → 139.7 GB，累计释放约 44 GB。
- Downloads + Desktop 重定向到 E 盘释放 C 盘约 13.7 GB。
- Docker 数据 junction 后删除 `wsl_backup` 释放约 10 GB。
- 重启后 C 盘额外释放约 16 GB（系统临时文件自动清理）。

这些数字是特定机器的一次性结果，不能作为其他机器的预期值。
