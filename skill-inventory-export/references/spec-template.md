# spec.mjs 模板要点

以下是关键结构，按此写 `spec.mjs` 即可，无需依赖任何本机路径。

## 数据读入

```js
import { readFileSync } from "node:fs";
const data = JSON.parse(readFileSync("<素材目录>/skills_data.json", "utf8"));
const categories = [...new Set(data.map((d) => d["类别"]))];
const sources = [...new Set(data.map((d) => d["来源"]))];
const firstDataRow = 2, lastDataRow = firstDataRow + data.length - 1;
```

**必须从 JSON 读入，不要手抄数组**。新增 skill 时只改素材，公式范围自动跟着变。

## Sheet 1：分类概览

- 第 1 行标题（合并 A1:E1），第 2 行表头：类别 / 技能数 / 占比 / 文件数合计 / 代码文件合计
- 数据行 3 起，每行一个类别，合计行在最后
- 公式（行号由 `sumDataStart` 推导）：
  - 技能数：`=COUNTIF('技能清单'!$B$2:$B$31,A3)`
  - 占比：`=IF(OR($B$9="",$B$9=0),"",B3/$B$9)`（分母空值/0 保护，必须写进公式）
  - 文件数：`=SUMIF('技能清单'!$B$2:$B$31,A3,'技能清单'!$G$2:$G$31)`
  - 代码文件：同上引用 H 列
- 图表：`clusteredBar`，data `A2:B<末行>`，放在 G2

## Sheet 2：技能清单

- 第 1 行表头，9 列：技能名 / 类别 / 功能说明 / 触发方式 / 来源 / 版本 / 文件数 / 代码文件 / 备注
- `freeze: { rows: 1, cols: 1 }`
- `filter: A1:I<末行>`
- 列宽：技能名 26、类别 20、功能说明 64、触发方式 42、来源 14、版本 10、文件数 10、代码文件 11、备注 52
- 长文本列（功能说明/触发方式/备注）必须 `wrap: true`
- `validations`：B 列 = categories，E 列 = sources（新增来源值会自动进列表）
- `conditionalFormats`：B 列按 6 类配色，范围 `B2:B<末行>`

## 样式

商务蓝：表头 `#4472C4` + 白字，标题 `#2F5597`，浅底 `#D9E2F3`；分类底色用柔和色（绿/橙/蓝/紫/黄/浅绿）。

## 校验

构建后核对：条件格式范围 `B2:B末行`、筛选 `A1:I末行`、下拉 `sqref="B2:B末行"` / `E2:E末行`、图表 refs 是否覆盖全部类别行、公式结果合计是否等于行数。
