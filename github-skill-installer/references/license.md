# 常见许可对打包与分享的限制

把仓库内容做成 skill、或把 skill 打包分享给别人前，先确认许可。**不可一刀切全量打包**。

## 判定表

| 许可 | 能否本地打包正文 | 能否分享 | 必须做的事 |
|---|---|---|---|
| Unlicense / 公有领域 | 可以 | 可以 | 无特别要求 |
| MIT / Apache-2.0 | 可以 | 可以 | 保留 LICENSE 与版权声明 |
| CC BY / CC BY-NC | 可以 | 可以（NC 限非商业） | 署名、说明是否修改、附原链接 |
| CC BY-NC-SA | 可以 | 可以但须同样协议 | 署名 + 相同方式共享 |
| Proprietary / 自定义内容许可 | 看条款 | 通常不允许 | 逐条读，尤其"禁止 AI 训练/RAG/建库"条款 |

## 历史案例

### Anduin2017/HowToCook — Unlicense
可全量打包。已本地打包 394 篇菜谱，保留 LICENSE 与 `_SOURCE.json`。

### byoungd/up — CC BY-NC 4.0
可打包但必须署名、非商业、说明修改。已保留 `LICENSE-CONTENT.md`、`ATTRIBUTIONS.md`、`CITATION.cff`；排除 `docs/en/` 英文重复版与 `.en.md` 工作表，避免冗余。

### xuchonglang/investing-for-beginners — Proprietary Content License v1.0
**明文禁止**：复制/镜像实质部分、爬虫批量抓取下载、建立数据库，以及"用于训练 AI、RAG、向量数据库、搜索语料库"。
这些正好是本地知识库型 skill 的本质，所以**不打包任何正文**。
合规做法：只做"按需在线查阅型"薄 skill（仅 SKILL.md），运行时在线取目录定位 + 按需打开 1–3 篇词条，用自己的话概括并附原文链接；拒绝"批量导出 / 建知识库 / RAG"类请求。

## 分享 skill 给朋友时的检查

1. 看 skill 目录里有没有 `LICENSE`、`_skillhub_meta.json`、`ATTRIBUTIONS.md`。
2. 来源市场的 skill 注意其分发条款；不确定的只分享链接，不打包文件。
3. 含第三方正文的 skill，按上表处理，别直接 zip 了事。
4. 自己新建的 skill（agent_created: true）可以自由分享。
