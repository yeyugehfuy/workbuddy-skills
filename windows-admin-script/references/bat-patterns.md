# 批处理模板与编码转换

## UTF-8 → GBK + CRLF 转换

写完 UTF-8 源后必须转码，否则 cmd 936 下中文乱码、甚至 ASCII 行都被误解析：

```bash
python -c "s=open(p,encoding='utf-8').read(); open(p,'wb').write(s.replace(chr(10),chr(13)+chr(10)).encode('gbk'))"
```

在 git-bash 里执行；`p` 换成实际路径。转换后用 `cmd //c <script>` 实测输出，确认中文正常。

## PowerShell 调用的正确姿势

```bat
:: 正确：外层双引号，内部字符串用单引号
powershell -NoProfile -ExecutionPolicy Bypass -Command "$p = 'C:\path\file.js'; $m = Select-String -Path $p -Pattern 'VERSION\s*=\s*.(\d[0-9.]+)' | Select-Object -First 1; $want = $m.Matches[0].Groups[1].Value; Write-Output $want"

:: 错误：单引号包裹整个 -Command，| 会被 cmd 当管道拆开，脚本静默 exit 255
powershell -Command 'Get-Content x | Select-String y'
```

## 检测版本是否陈旧（STALE）

```bat
powershell -NoProfile -ExecutionPolicy Bypass -Command "$p = '%LOCALAPPDATA%\Programs\App\scripts\daemon.js'; $want = ''; try { $m = Select-String -Path $p -Pattern 'DAEMON_VERSION\s*=\s*.(\d[0-9.]+)' | Select-Object -First 1; $want = $m.Matches[0].Groups[1].Value } catch {}; $got = ''; try { $got = (Invoke-RestMethod -Uri 'http://127.0.0.1:47832/api/status' -TimeoutSec 3).version } catch {}; if ($want -and $got -and ($got -ne $want)) { 'STALE' } else { 'OK' }"
```

## 提权清理 + 普通权限启动模板

```bat
@echo off
chcp 936 >nul
title MyApp Launcher

set "LAUNCHER=%LOCALAPPDATA%\Programs\MyApp\MyAppLauncher.exe"

:: 检测（省略：写成 %STATE% 环境变量）
if "%STATE%"=="STALE" goto CLEANUP

start "" "%LAUNCHER%"
exit /b 0

:CLEANUP
echo 需要清理旧进程，即将请求管理员权限...
powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs -ArgumentList '--cleanup'"
exit /b 0

:--cleanup
:: 这里已在提权上下文
set "PIDFILE=%APPDATA%\MyApp\watchdog.pid"
if exist "%PIDFILE%" (
  set /p WPID=<"%PIDFILE%"
  taskkill /PID %WPID% /F
)
for /f "tokens=5" %%P in ('netstat -ano ^| findstr :47832') do taskkill /PID %%P /F
:: 关键：用 explorer 派发，回到普通权限
start "" explorer.exe "%LAUNCHER%"
exit /b 0
```

注意 `findstr` 前的管道在 bat 里要用 `^|` 转义。

## 实测记录（WorkDaddy）

- `WorkDaddy.bat` 正确识别 `want=1.2.11`、`got=1.0.17` → STALE
- 清理分支语法自检通过，`targets=19560`
- 中文显示正常，最终用普通权限启动
- 旧脚本归档到 `桌面\WorkDaddy-旧脚本\`，只留一个入口

## 原则

- 提权只用于清理，不用于启动用户的日常程序。
- 进程身份不匹配时（如旧版用托管 Node、新版只认自带 Node），新版会拒绝停止旧进程并报错；不要试图绕过，清理或重启。
- 任何提权操作前告诉用户需要他点 UAC，AI 不能代点。
