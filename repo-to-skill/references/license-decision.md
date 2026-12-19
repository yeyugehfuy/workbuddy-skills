# 许可判定与历史案例

把文档仓库变成 skill 前，先读 LICENSE。以下三个是实际处理过的案例，可作为判例参考。

## 案例 1：HowToCook — Unlicense（可全量打包）

- 仓库：`Anduin2017/HowToCook`，master / `308cc8b7dab1`
- 处理：本地全量打包 394 篇菜谱到 `references/`，约 970 KB
- 保留：LICENSE、`_SOURCE.json`、`_INDEX.md`
- 结果：索引零断链；冒烟测试能定位 `dishes/vegetable_dish/西红柿炒鸡蛋.md` 并读出原料/步骤

## 案例 2：up — CC BY-NC 4.0（署名 + 非商业）

- 仓库：`byoungd/up`，main / `ddc96d37a7bd`
- 正文作者：韩先凯
- 处理：打包 138 篇中文正文到 `references/`，约 1.13 MB
- 排除：`docs/en/` 英文重复版、`.en.md` 工作表（避免同一内容两份）
- 必须保留：`LICENSE-CONTENT.md`、`ATTRIBUTIONS.md`、`CITATION.cff`
- 结果：索引零断链

## 案例 3：investing-for-beginners — Proprietary（不打包正文）

- 仓库：`xuchonglang/investing-for-beginners`，main
- 许可：Proprietary Content License v1.0
- **明文禁止**：复制/镜像全部或实质部分、爬虫批量抓取下载、整理建库；第 5 条专门禁止"用于训练 AI、RAG、向量数据库、搜索语料库及类似系统"——这正好是本地知识库型 skill 的本质。
- **允许**：GitHub 在线阅读、分享原始链接、合理有限引用（须署名 + 附链接）。
- 处理：只做"按需在线查阅型"薄 skill，目录里仅 1 个 `SKILL.md`，不放任何正文副本。
- SKILL.md 里写明：运行时只在线取 `content/README.md` 做目录定位 + 按需打开 1–3 篇词条，用自己的话概括并附原文链接；拒绝"批量导出 / 建知识库 / RAG"类请求并提示联系作者授权。
- 验证：raw 目录与单篇词条均 HTTP 200；本地确实只有 SKILL.md。

## 判定流程

1. 读 LICENSE 全文，不要只看文件名。
2. 找"禁止"条款，尤其是批量下载、镜像、数据库、AI/RAG/向量库。
3. 有禁止 → 只做在线查阅型；无禁止 → 按署名要求全量打包。
4. 拿不准时选择更保守的一边（薄 skill），并在回报里说明原因。
5. 打包分享给朋友前复核一次许可（见 `github-skill-installer/references/license.md`）。
