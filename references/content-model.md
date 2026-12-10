# 内容模型

v2.0 起生成器默认使用 `readingMode: "tabs"`（现代顶栏＋常驻决策 KPI＋横排多 Tab＋悬停气泡＋右侧详情抽屉＋暗亮双主题），同时完整兼容旧 `readingMode: "focus"`（左侧短目录）与 `"continuous"`（连续正文）及所有历史 JSON 字段。图解模型见 [图解模型](diagram-model.md)，图片与旧共享组件见 [原生模型](native-model.md)。

生成器仅依赖 Python 标准库，输入为 UTF-8 JSON，输出单文件离线 HTML（0 外部脚本／字体／CDN）。

## 顶层基本字段

| 字段 | 要求／用途 |
| --- | --- |
| `title`、`generatedAt` | 必填非空字符串；报告标题与生成时间 |
| `subtitle`、`audience`、`scope` | 可选；副标题、目标读者、范围／环境限定数组 |
| `reportType` | `audit`（默认）、`brief` 或 `handoff`；展示为“审计评估”“技术方案简报”“场景交接” |
| `readingMode` | `tabs`（v2.0 默认，现代多 Tab 渐进披露）、`focus`（左侧短目录切换）或 `continuous`（连续正文＋浮层） |
| `theme` | `auto`（默认，随系统暗/亮）、`dark`（默认暗色卡片风）或 `light`（亮色）；读者可在界面右上角一键切换 |
| `badge` | 可选；顶栏状态徽章，支持字符串或 `{label, tone}`（`tone`: `primary \| ok \| warn \| danger \| muted`） |
| `verdict` | 必填 `label`、`summary`；可选 `impact`、`next`、`blocker`、`diagramId`、`topics`、`progress` 及富文本字段 |
| `findings`、`evidence` | 必填数组，允许为空；普通简报保持 `findings: []` |
| `metrics` | 可选；跨 Tab 常驻决策 KPI 卡带，每项 `{label, value, note?, tone?, detailId?, target?}`，建议不超过 4 项 |
| `details` | 可选；渐进披露详情登记表，为第二层悬停气泡与第三层右侧抽屉提供内容（见下文） |
| `highlights` | 可选 `{label, value, target?}`；`focus` 模式下在左栏常驻；`tabs` 模式下如无 `metrics` 则复用为决策 KPI 卡 |

### 核心结论（`verdict`）

- `verdict.label`：一句可直接拍板的短结论（可用 `VERDICTS` 标准英文枚举自动转中文）。
- `verdict.summary`：简短背景（`tabs` 模式下建议 ≤ 140 字），可用 `[[E1]]` 引用首要依据。
- `verdict.topics`：引用具备非空 `summary` 的正文章节 ID，自动复用其一句话结论并生成卡片，不单独维护副本。
- `verdict.progress`：`[{title, status, summary?, evidence?}]`，明确区分 `历史通过`、`待实施`、`待验收`、`未知`，不以文件存在或单测通过推断上线。
- `verdict.impact`／`next`／`blocker`：依次交代业务影响、近期动作与关键限制；其中 `blocker` 以醒目边界框常显。

```json
{
  "theme": "dark",
  "badge": {"label": "多 Tab 渐进披露样例", "tone": "primary"},
  "metrics": [
    {"label": "推荐方案", "value": "同底座三期演进", "note": "保留现有入口", "tone": "primary", "detailId": "kpi-arch", "target": "overview"}
  ],
  "verdict": {
    "label": "沿用统一网关底座，按三阶段渐进交付",
    "summary": "首期先统一网关鉴权与路由规则，保留原有接入入口。[[E1]]",
    "impact": "业务接入方无需在首期修改协议。",
    "next": "先完成 Stage 1 鉴权回放校验，再启动 Stage 2 灰度联动。",
    "blocker": "当前仅有设计评审与单测记录；高并发压测待执行。[[E2]]"
  }
}
```

## 渐进披露详情登记表（`details[]`）

`details[]` 让主屏保持短名称和清晰结构，把完整痛点、边界、验收重点与出处收进第二层 **悬停气泡（`#detail-popover`）**、第三层 **右侧抽屉（`#detail-drawer`）**，并在附录自动生成静态可读、可打印的 `#details-inventory`。

| 字段 | 说明 |
| --- | --- |
| `id` | 必填唯一标识（仅含字母、数字、中文、下划线或短横线），供矩阵胶囊、图表节点、卡片等通过 `detailId` 引用 |
| `title` | 必填条目名称 |
| `tag`、`tone` | 可选状态标签与色调（`primary \| ok \| warn \| danger \| muted`） |
| `summary` | 一句话概述；悬停气泡优先展示，不宜冗长 |
| `rows[]` | 结构化细节行 `{label, value, tone?}`；气泡显示前 2 行，右侧抽屉展示全部行 |
| `target` | 可选；点击详情内跳转或配合胶囊实现页签定位（须指向合法主题／附录 ID） |
| `paragraphs[]`、`bullets[]`、`links[]`、`evidence[]` | 可选富文本补充与绑定的依据 ID，在右侧抽屉与附录全表中展开 |

## 胶囊、同源演进矩阵与横向提示条

- **交互胶囊状态（`state`）**：`new`（绿色·本阶新增）、`upgrade`（琥珀·联动升级）、`carried`（灰蓝·前期沿用）、`planned`（虚线·后置预留）、`core`（蓝·核心能力）、`danger`（红·风险边界）。
- **胶囊对象（`pill`）**：`{label, state?, detailId?, target?}`。同时带 `detailId` 时，支持鼠标悬停／键盘聚焦出气泡、点击滑出右侧抽屉；禁用脚本时作为 `<a href="#detail-entry-N">` 直接跳到附录条目清单。
- **`kind: "matrix"`（同源多列演进矩阵）**：
  - `columns[]`（2–5 列）：`[{id, title, badge?}]`，定义各阶段或方案列名。
  - `legend[]`：可选图例覆写 `[{state, label}]`；省略时根据矩阵实际使用的状态自动生成图例，并提示交互方式。
  - `groups[]`：`[{title, note?, items[]}]`；每项 `{label, states: {colId: state}, labels?: {colId: "列内简称"}, details?: {colId: "detailId"}, detailId?, target?}`。
  - 同一组能力在不同阶段列保留相同排序位置，`states` 控制该阶段呈现色标（某阶段无需出现时省略对应 `colId` 即可），390 px 移动端自动按阶段纵向堆叠并补充 `.col-mob-label` 列头。
- **`kind: "capsules"`**：独立交互胶囊集，`pills[]` 为非空胶囊数组。
- **`kind: "callout"`（及任意节上的 `section.callout`）**：横向结论或可复制话术/命令卡，含 `{title?, body (或 summary/text), tone?: "info|ok|warn|danger", copyable?: bool, copyLabel?}`。

## 正文章节（`sections[]`）与卡片扩展

顶层 `sections[]` 必填 `id`、`title`，推荐填写 `navTitle`（过长标题在 Tab 上的简写）、`subtitle`（问句或短说明）、`summary`（一句话结论）及 `kind`。除了既有的 `cards`、`checklist`、`comparison`、`table`、`flow`、`diagram` 以及原生 `figure`、`graph`、`explorer` 外，v2.0 新增以下通用增强字段：

- `badge`：章节右上角徽章（字符串或 `{label, tone}`）。
- `columns`：对 `cards`／`checklist`／`comparison` 指定桌面列数 `2` 或 `3`；不填时自适应布局，390 px 自动回落单列。
- `filters`：分段筛选条 `[{id, label}]`；与卡片的 `filterTag` 配合，在同一 Tab 内按阶段或模块动态过滤。
- `callout`：在当前章节顶部附带一条横向提醒或可复制卡。
- `blocks[]`：在同一 Tab 内纵向组合多个不同形态的子块（例如先放卡片网格，再放矩阵或折叠明细；子块可省略 `title`，嵌套深度不超过 2 层）。
- 卡片对象 `items[]` 新增可选：`tone`（左侧语义强调条）、`badge`、`detailId`（底部提供「查看详情 ↗」触发悬停/抽屉）、`target`、`pills[]`（卡内嵌入一排交互胶囊）、`filterTag`（对应所属 `section.filters[].id`）。

```json
{
  "id": "changes",
  "title": "关键改造",
  "subtitle": "哪些环节有实质修改，依赖什么前提？",
  "summary": "鉴权、切流与审计都有清楚动作；并发压测仍在等待实测窗口。",
  "badge": {"label": "卡片 + 折叠契约", "tone": "warn"},
  "filters": [{"id": "s1", "label": "Stage 1 · 占稳"}, {"id": "s2", "label": "Stage 2 · 增效"}],
  "columns": 3,
  "items": [
    {
      "title": "网关鉴权收口",
      "filterTag": "s1",
      "tone": "ok",
      "badge": {"label": "Stage 1", "tone": "ok"},
      "body": "下线旧校验脚本，统一校验签名与有效期。[[E1]]",
      "pills": [{"label": "单活跃密钥约束", "state": "upgrade", "detailId": "cap-auth"}],
      "detailId": "cap-auth"
    }
  ],
  "folds": [
    {"title": "查看接口契约与系统示意图（展开详情）", "kind": "table", "columns": ["字段", "说明"], "rows": [["X-Tenant-Id", "租户隔离标识"]]}
  ]
}
```

## 问题、证据、段落与历史兼容

- `findings[]`：`id`、`title`、`status`、`summary` 必填，`priority`、`owner`、`assessment[]`、`actions[]`、`evidence[]`（或非空 `evidenceGap`）、`factKind` 可选。在 `tabs` 模式下仍可在独立「发现与行动」Tab 中筛选、搜索与滑出详情。
- `evidence[]`：`id`、`level`、`source`、`summary` 必填；`label`、`href`、`locator`、`date`、`scope`、`limitation`、`accessNote`、`factKind`、`items[]` 可选。
- 正文行内可用 `[[E1]]` 引用依据，用 `**重点**`、`==边界==` 与 `` `原文` `` 高亮，支持 `paragraphs[]`、`bullets[]`、`links[]`。所有内容统一转义，阻止命令协议／含凭据链接，不支持原始 HTML。
- `glossary[]` 与 `requiredTerms[]`：支持下划线术语与单字母代码匹配（`matchMode: "code"`）。
- `responsibilities[]`、`modules[]`、`evidenceLayers[]`、`appendices[]`、`sources[]` 继续完整支持；在 `tabs` 模式下，范围背景、条目清单（`#details-inventory`）、完整依据索引与术语表统一收口至「附录」Tab。

## 可读性与反套话非阻塞提醒（`readability_warnings`）

生成器除原有主题／指标数量检查外，新增基于 STE-zh 与平实中文原则的非阻塞提醒（写入 stderr，不阻断旧报告生成）：

- `tabs` 模式 `verdict.summary` 超过 140 字（其他模式超过 180 字）；
- 摘要或正文单段超过 160 字或超过 4 句；
- 单条中文句长超过 55 字（提示拆短句、先动作后结果）；
- 同句出现 ≥ 4 次“的”字连用；
- 摘要内连续引用 ≥ 4 处 `[[...]]` 角标；
- 演进矩阵胶囊文字超过 28 字（建议保留短名、说明移入 `details`）；
- 命中“综上所述 / 总而言之 / 下面我们来 / 充分彰显 / 全面赋能 / 进行优化”等空转套话。

`--strict` 校验未识别字段但**不阻止**可读性提醒；若需严格校验 JSON 结构，开发与交付前始终运行 `python scripts/build_report.py --strict <input.json> <output.html>`。
