# Skill 安全审计清单

安装任何来自 GitHub / 第三方收藏库的 skill 前，逐项检查。输出 P0（危险，不装）、P1（需确认）、P2（安全）结论。

## 1. 文件盘点

列出 skill 目录内所有文件类型，重点标出可执行代码：
- `.py` / `.js` / `.sh` / `.bat` / `.ps1` / `.cmd`
- 无脚本的纯 Markdown skill 风险面最小，直接 P2。

## 2. 危险模式扫描

在所有脚本中搜索：

```
eval(  exec(  subprocess  socket  requests  urllib.request
os.system  shutil.rmtree  rm -rf  del /S  curl  wget
```

命中不代表危险，但必须读完上下文，说明它**实际做了什么**。

## 3. 行为判定

| 检查项 | 安全表现 | 危险信号 |
|---|---|---|
| 网络 | 只读访问声明的 API / raw 文件 | 上传文件、回传数据、未知域名 |
| 凭据 | 不读环境变量里的 token / key | 读 `.env`、SSH key、浏览器 cookie、账号 token |
| 删除 | 不删文件，或只删自己创建的临时文件 | 递归删用户目录、清回收站 |
| 安装 | 只写自己的 skill 目录或明确的输出目录 | 改系统目录、注册表、开机启动 |
| 长期记忆 | 明确声明需用户同意才启用 | 悄悄写用户目录持久化数据 |

## 4. 历史判定案例

| Skill | 判定 | 依据 |
|---|---|---|
| `dashun-life-decision-guide`（市场） | P2 | 纯提示词+文档，无脚本/无联网/无凭据访问 |
| `goutoujunshi` | P2 | `memory_store.py` 只用本地 SQLite `%LOCALAPPDATA%`，无网络；`validate_skill.py` 只跑本地 `git ls-files` |
| `neat-freak` | P2 | `audit-inventory.sh` 只读；`validate.py` 仅结构验证 |
| `punk-ip-article-illustrations` | P2 | Python 纯标准库，本地文件复制 + JSON 清单，无网络/eval/shell |
| `howtolivelonger` | P2 | 仅 1 个 SKILL.md，运行时在线取只读 JSON |

## 5. 报告格式

给出：判定等级 + 脚本清单 + 每个脚本的一句话作用 + 用户需要注意的边界（如"长期记忆需明确同意"）。
