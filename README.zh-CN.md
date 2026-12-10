# Evidence HTML Report · 证据型 HTML 报告

![BOOMKALAKASHA](docs/assets/brand/watermark-auto.svg)

[English](README.md) · [示例成品](#你会看到什么) · [快速体验](#快速体验) · [安装](#安装) · [使用手册](#使用手册) · [更新记录](CHANGELOG.md) · [贡献](CONTRIBUTING.md) · [支持](SUPPORT.md) · [安全](SECURITY.md)

> **报告是给人看的——15 秒看清重点，三层渐进披露，每个重要判断都有可核对出处。**

`evidence-html-report` 是一个 Codex Skill，用来把技术评估、分阶段方案、审计复盘和团队交接做成**高对比、易扫读的离线单文件 HTML**。默认启用 `readingMode: "tabs"` 现代布局（顶栏＋常驻决策 KPI＋横排多 Tab＋暗/亮主题一键切换＋同源演进矩阵＋悬停气泡＋点击右侧详情抽屉），彻底告别白底长段落堆砌；同时 100% 兼容历史 `focus`（左侧短目录）与 `continuous`（连续滚动）报告。

<!-- icarus-release-fact: dynamic -->
安装包与校验文件见 [GitHub 最新正式版](https://github.com/boomkalakasha/evidence-html-report-skill/releases/latest)和[发布记录](https://github.com/boomkalakasha/evidence-html-report-skill/releases)。团队需要固定版本时，从发布记录下载对应版本的 ZIP 与 `SHA256SUMS.txt`。

## 一览

| 你想做什么 | Skill 怎样帮你 | 你会得到什么 |
| --- | --- | --- |
| 汇报或评审分阶段架构演进 | 用同源三列矩阵对齐能力、色标区分新增／升级／沿用／预留，细节下沉到悬停气泡与抽屉 | 含决策 KPI、暗亮双主题切换、双主题 SVG 与渐进抽屉的现代多 Tab 报告（[输入样例](examples/modern-tabs-matrix.json)） |
| 让评审决定一个接入方案（侧栏模式） | 先讲推荐做法，再用三态变化图说明范围、接口与职责 | 可对照改前、变更、改后的侧栏方案报告（[输入样例](examples/focus-changes.json)） |
| 复盘一次发布准备 | 按问题整理状态、影响、依据与责任 | 支持搜索、筛选与逐项展开的核验报告（[输入样例](examples/audit.json)） |
| 把任务交给另一组人员 | 按主题写清现状、分工、工作顺序与验收 | 接手人可直接执行的交接报告（[输入样例](examples/reading-layout.json)） |

一两句话或一张小表就能讲清楚时，直接用 Markdown 即可。这个 Skill 更适合决策者需要一眼看懂大局、执行与评审人员需要悬停看边界或点击查原文的场景。

## 快速体验

想先体验交互效果，可以[下载现代多 Tab 示例 ZIP](https://github.com/boomkalakasha/evidence-html-report-skill/raw/refs/heads/main/examples/modern-tabs-matrix-demo.zip)，解压后直接用浏览器打开 `modern-tabs-matrix.html`（也可对比体验侧栏样例 [focus-changes-demo.zip](https://github.com/boomkalakasha/evidence-html-report-skill/raw/refs/heads/main/examples/focus-changes-demo.zip)）。阅读无需安装 Python，全程零外部请求、完全离线运行。

自己生成时，下载并解压正式版 ZIP，进入含 `SKILL.md` 的 `evidence-html-report/` 目录，用 Python 3 运行（无需额外第三方依赖）：

```text
python scripts/build_report.py --strict examples/modern-tabs-matrix.json output-modern.html
```

打开 `output-modern.html`：顶部用横排药丸 Tab 切换范围（支持键盘 `←` / `→`），右上角一键切换 **暗色 / 亮色** 主题；切到「**演进矩阵**」页签，鼠标悬停任意胶囊即可就地弹出第二层摘要气泡，点击滑出第三层右侧详情抽屉查看痛点、边界与关联依据。

## 你会看到什么

[下载现代多 Tab 示例 ZIP](https://github.com/boomkalakasha/evidence-html-report-skill/raw/refs/heads/main/examples/modern-tabs-matrix-demo.zip) · [查看可编辑 JSON 输入](examples/modern-tabs-matrix.json) · [旧版侧栏示例 ZIP](https://github.com/boomkalakasha/evidence-html-report-skill/raw/refs/heads/main/examples/focus-changes-demo.zip)

![暗色总览视图：顶栏主题切换、常驻 KPI 卡带、横排多 Tab 与双主题 SVG 架构对比图](docs/images/report-preview.png)

![亮色演进矩阵视图：三列同源能力对齐、语义色标区分与第二层悬停轻量气泡](docs/images/report-matrix-preview.png)

两张截图均由 v2.0.0 生成器渲染自虚构样例「开放网关平台 v3 分阶段演进评估与交付方案」。同源矩阵将相同能力固定在同一位置，只用色彩与边框表达各阶段状态；长段解释从主屏移出，按“首屏概要 → Hover 气泡 → Click 抽屉”三层按需获取。图中「待实施 / 压测待执行」均为样例状态标示，如实保留未验证边界。

- **给读者：** 一份单文件离线 HTML（0 外部 CDN／字体／脚本），暗亮主题一键切换；点击「打印 / PDF」自动转为白底高对比纸张版并展开全部页签、折叠明细与矩阵文字状态标；禁用 JavaScript 仍可按静态目录与附录完整阅读。
- **给作者：** 保留输入 JSON 即可随时修订重生成。内置基于 STE-zh 与平实中文原则的非阻塞 `readability_warnings`，当摘要过长、长句过多、“的”字连用、角标过密或出现“综上所述／全面赋能”等空转套话时主动提醒，同时不破坏旧 JSON 兼容。

## 安装

1. 下载并解压正式版 ZIP。校验包体可用 `Get-FileHash <安装包> -Algorithm SHA256` 或 `sha256sum <安装包>` 对照 `SHA256SUMS.txt`。
2. 把含 `SKILL.md` 的完整 `evidence-html-report/` 目录放入 Codex 技能目录：单项目放到 `.agents/skills/`；当前用户通用放到 `~/.agents/skills/`（若原已安装至 `~/.codex/skills/`，同步覆盖更新即可）。
3. 在能访问材料的项目打开新会话，调用 `$evidence-html-report`。生成端仅需 Python 3；其他宿主请从 [`SKILL.md`](SKILL.md) 开始并确认加载与脚本执行正常。

升级前备份原目录及自定义配置；升级后跑一次快速体验确认。如需回退，恢复备份或解压上一版本 ZIP 即可。

## 使用手册

### 用 Codex 从材料生成报告

先明确告诉 Codex **给谁看、要做什么决定、有哪些依据可用**。例如：

> 用 $evidence-html-report 把这份分阶段架构方案与本地记录整理成离线 HTML：顶部保留 4 个关键 KPI 与暗/亮主题切换，横排多 Tab 组织重点，演进部分做同源多列矩阵＋悬停气泡＋右侧抽屉，用平实短句说清结论和未压测边界，并附上可追查出处。

分享前请顺手验证一条关键路径：从 KPI 或矩阵胶囊悬停看边界 → 点击打开右侧抽屉 → 查到对应来源与限定条件；同时确认没有把静态评审或局部单测写成“生产已上线”。

### 通过 JSON 自主定制与生成

1. 以 UTF-8 复制 [modern-tabs-matrix.json](examples/modern-tabs-matrix.json) 等 [样例](examples/)。
2. 用 `metrics[]` 和 `verdict` 写清首屏决策，用 `kind: "matrix"` 对齐阶段演进，把痛点、前置条件和验收要点写进 `details[]` 并通过 `detailId` 绑定；用 `filters`＋`blocks` 组合卡片与折叠明细。
3. 在 `evidence[]` 登记出处与限制，通过 `[[E1]]` 或 `details[].evidence` 引用。交付前加上 `--strict` 运行，拦截未识别字段。详细语法见[内容模型](references/content-model.md)、[组织原则](references/report-design.md)与[图解模型](references/diagram-model.md)。

### 常见问题

- **历史 v1.x 的 JSON 还能直接生成吗？** 完全兼容，无需改字段即可直接用 `tabs` 外壳打开，也可以显式指定 `readingMode: "focus"`（左侧短目录）或 `"continuous"`（连续正文）；暗/亮主题切换按钮在三种模式下均已支持。
- **`--strict` 通过等于结论一定正确吗？** 不等于。严格模式只验证字段类型、证据／详情引用完整性与声明结果节点可见性，并给出平实中文提醒；内容事实和证据证明范围仍需人眼复核。
- **手机 390 px、无脚本和打印表现如何？** 屏幕 ≤ 900 px 时演进矩阵自动按阶段纵向堆叠并补充列标题；≤ 620 px 自动隐藏桌面快捷键提示、卡片收敛为单列，保证全程零横向溢出。禁用 JS 时展示全部页签，胶囊链接直达附录 `#details-inventory`；打印自动展开全部页签与折叠块并保留文字状态标。

## 项目结构与验证

| 路径 | 用途 |
| --- | --- |
| [`SKILL.md`](SKILL.md)、[`references/`](references/) | 平实中文渐进披露写作规范、字段 schema 与图解指导 |
| [`examples/`](examples/) | 虚构技术样例 JSON、可下载交互 HTML 与示例包 |
| [`scripts/`](scripts/) | 生成器入口（`build_report.py`）、现代组件校验/渲染（`report_modern.py`）与三态图引擎 |
| [`assets/`](assets/) | 离线样式与脚本，含 `modern.css` / `modern.js`、双主题 `diagrams.css` 及兼容资源 |
| [`tests/`](tests/) | 单元测试（`unittest`）与无头 Chromium 多视口／交互回归 |

```text
python -m unittest discover -s tests -v
python scripts/build_report.py --self-test
```

浏览器自动化回归需先安装 `requirements-dev.txt` 并具备 Chrome 或 Playwright Chromium：

```text
python tests/modern_browser_checks.py --output <输出目录>
python tests/focus_browser_checks.py --output <输出目录>
python tests/browser_checks.py --output <输出目录>
```

问题排查见 [支持](SUPPORT.md)，贡献流程见 [贡献](CONTRIBUTING.md)，安全漏洞见 [安全说明](SECURITY.md)。本项目遵循 [Apache License 2.0](LICENSE)。
