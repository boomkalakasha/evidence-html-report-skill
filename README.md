# Evidence HTML Report · 证据型 HTML 报告

![BOOMKALAKASHA](docs/assets/brand/watermark-auto.svg)

[简体中文](README.zh-CN.md) · [Sample report](#what-you-get) · [Quick start](#quick-start) · [Installation](#installation) · [User guide](#user-guide) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Support](SUPPORT.md) · [Security](SECURITY.md)

> **Reports are built for people to scan in 15 seconds — conclusion first, three-layer progressive disclosure, and every claim traceable to evidence.**

`evidence-html-report` is a Codex Skill for turning technical assessments, phased roadmaps, audit reviews, and team handoffs into one scannable offline HTML report. By default (`readingMode: "tabs"`), it presents a persistent decision KPI strip, horizontal pill tabs, dual dark/light `shadcn`-inspired card styling, a same-source evolution matrix, hover popovers, and a click slide-out detail drawer — while preserving 100% compatibility with legacy `focus` (left sidebar) and `continuous` (scrollable) JSON inputs.

<!-- icarus-release-fact: dynamic -->
Get the package and its checksum file from the [latest GitHub Release](https://github.com/boomkalakasha/evidence-html-report-skill/releases/latest). If your team needs a fixed version, use the ZIP and `SHA256SUMS.txt` from that version in the [release history](https://github.com/boomkalakasha/evidence-html-report-skill/releases).

## At a glance

| If you need to… | The Skill helps you… | You get… |
| --- | --- | --- |
| Plan or review a phased architecture | Align capabilities across stages in one scannable matrix with hover previews and a detail drawer | A modern multi-tab report with KPI cards, dual-theme SVG, and evolution matrix ([input example](examples/modern-tabs-matrix.json)) |
| Review an integration proposal in sidebar mode | Lead with the recommendation, then show how scope, interfaces, and responsibilities change | A focused sidebar report with before, changes, and after views ([input example](examples/focus-changes.json)) |
| Review release readiness | Organize individual issues by status, impact, source, and owner | A readiness report with filters and expandable findings ([input example](examples/audit.json)) |
| Hand work to another team | Explain the current state, who owns each step, and how to check the result | A handoff report the receiving team can act on ([input example](examples/reading-layout.json)) |

Use Markdown when a paragraph or small table is enough. This Skill shines when executives need the conclusion at a glance and engineers need to hover for pain points or click through to source evidence.

## Quick start

To inspect the finished interactive experience first, [download the modern multi-tab sample ZIP](https://github.com/boomkalakasha/evidence-html-report-skill/raw/refs/heads/main/examples/modern-tabs-matrix-demo.zip), extract it, and open `modern-tabs-matrix.html` in a browser (or try the legacy sidebar sample [focus-changes-demo.zip](https://github.com/boomkalakasha/evidence-html-report-skill/raw/refs/heads/main/examples/focus-changes-demo.zip)). No Python is needed to read it — everything runs completely offline with zero external CDN requests.

To generate it yourself, download and extract a release ZIP. From the `evidence-html-report/` directory containing `SKILL.md`, run this command with Python 3 (no third-party packages required):

```text
python scripts/build_report.py --strict examples/modern-tabs-matrix.json output-modern.html
```

Open `output-modern.html` in a browser. Switch between tabs across the top (`←` / `→` supported), toggle Dark / Light theme in the topbar, open the **Matrix** tab, hover any capsule for a floating Layer 2 summary, and click any item to open the Layer 3 slide-out drawer with linked evidence.

## What you get

[Download modern multi-tab sample ZIP](https://github.com/boomkalakasha/evidence-html-report-skill/raw/refs/heads/main/examples/modern-tabs-matrix-demo.zip) · [View editable JSON input](examples/modern-tabs-matrix.json) · [Sidebar mode sample ZIP](https://github.com/boomkalakasha/evidence-html-report-skill/raw/refs/heads/main/examples/focus-changes-demo.zip)

![Dark overview showing topbar theme toggle, persistent KPI strip, horizontal pill tabs, and dual-theme SVG architecture diagram](docs/images/report-preview.png)

![Light evolution matrix showing same-source stage alignment, semantic color dots, and Layer 2 hover popover](docs/images/report-matrix-preview.png)

Both screenshots show the fictional Open Gateway Platform v3 sample generated with the v2.0.0 builder. Notice how every capability keeps the same vertical slot across stages while semantic colors highlight `new`, `upgrade`, `carried`, and `planned`, keeping the main screen clean and pushing details into hover popovers and the right-hand drawer. Status tags explicitly mark pending validation; nothing is falsely presented as production-verified.

- **For readers:** One self-contained offline HTML file (`0` external requests). Switch dark/light theme anytime, print full A4 PDF (expands every tab, dropdown, and matrix text status), or inspect everything sequentially with JavaScript disabled.
- **For authors:** Keep the input JSON for easy iteration. Non-blocking STE-zh and plain-Chinese `readability_warnings` flag overlong prose, stacked modifiers, dense inline citations, or template filler phrases during generation without breaking backward compatibility.

## Installation

1. Download and extract a release ZIP. To verify the archive, compare `SHA256SUMS.txt` with `Get-FileHash <archive> -Algorithm SHA256` or `sha256sum <archive>`.
2. Place the complete `evidence-html-report/` directory (including `SKILL.md`) in your Codex skills folder — project `.agents/skills/` for one repo, or `~/.agents/skills/` (or existing `~/.codex/skills/`) for user-wide availability.
3. Start a new session in a workspace with your source material and invoke `$evidence-html-report`. Generation requires Python 3. For other agent hosts, start from [`SKILL.md`](SKILL.md) and verify discovery and script execution in that host.

Back up custom files before upgrading. Run the quick-start build afterward to confirm. To roll back, restore the backup or extract a prior release ZIP.

## User guide

### Write a report with Codex

Tell Codex **who will read it, what decision they need to make, and what evidence is available**. For example:

> Use $evidence-html-report to turn this phased platform design and local test notes into an offline HTML review package. Keep conclusions concise and scannable: lead with 4 KPI cards and a clear verdict, align stage capabilities in an evolution matrix, move deep trade-offs and boundaries into hover/drawer details, toggle cleanly between dark and light themes, and cite verifiable sources honestly.

Before sharing, verify one important claim all the way from its KPI/capsule hover -> right drawer -> appendix/source entry, and make sure pending work or static reviews are never written as verified production traffic.

### Generate and customize via JSON

1. Copy an [example](examples/) (start with [modern-tabs-matrix.json](examples/modern-tabs-matrix.json)) in UTF-8.
2. Put high-level decisions in `metrics[]` and `verdict`, phased capability comparisons in `kind: "matrix"` sections, and secondary pain points/boundaries in `details[]` referenced via `detailId`.
3. Register sources in `evidence[]` and reference them inline with `[[E1]]` or inside `details[].evidence`. Run `--strict` to catch unrecognized keys before delivery. See [content model](references/content-model.md), [report design](references/report-design.md), and [diagram model](references/diagram-model.md).

### Common questions

- **Do old v1.x JSON reports still work?** Yes. All historical schemas build without modification. Set `readingMode: "focus"` to keep the classic left-sidebar layout, or `"continuous"` for linear scrolling; dark/light theme toggling works across all modes.
- **Does a passing `--strict` build prove conclusions are true?** It validates schema, references, `details[]` links, and declared diagram outcomes, and offers non-blocking readability hints. A human reviewer must still verify facts and evidence scope.
- **How are mobile 390 px, No-JS, and A4 print handled?** At `<= 900 px` matrices stack vertically with per-column headings; at `<= 620 px` desktop shortcut hints hide and grids collapse cleanly with zero overflow. With JS disabled, all tab panels render with a top anchor nav and capsules jump to `#details-inventory`. Printing switches to high-contrast light paper mode and expands all tabs and `<details>` folds.

## Repository layout and verification

| Path | What it contains |
| --- | --- |
| [`SKILL.md`](SKILL.md), [`references/`](references/) | Plain-Chinese progressive disclosure guidelines, schema, and design guides |
| [`examples/`](examples/) | Fictional JSON inputs, downloadable HTML samples, and preview ZIPs |
| [`scripts/`](scripts/) | Python builder (`build_report.py`), modern component renderer (`report_modern.py`), and diagram engine |
| [`assets/`](assets/) | Offline CSS/JS including `modern.css` / `modern.js`, `diagrams.css` / `diagrams.js`, and legacy reader assets |
| [`tests/`](tests/) | Unit tests (`unittest`) and real Chromium multi-viewport/interaction regressions |

```text
python -m unittest discover -s tests -v
python scripts/build_report.py --self-test
```

For headless Chromium checks, install `requirements-dev.txt` (with Chrome or Playwright Chromium):

```text
python tests/modern_browser_checks.py --output <directory>
python tests/focus_browser_checks.py --output <directory>
python tests/browser_checks.py --output <directory>
```

See [Support](SUPPORT.md) for troubleshooting, [Contributing](CONTRIBUTING.md) for changes, and [Security](SECURITY.md) for vulnerabilities. Licensed under [Apache License 2.0](LICENSE).
