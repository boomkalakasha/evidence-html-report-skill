"""现代多 Tab 渐进披露组件、校验与可读性提醒；仅依赖标准库。"""
from __future__ import annotations

import html
import re


THEMES = {"auto", "light", "dark"}
TONES = {"primary", "ok", "warn", "danger", "muted"}
CALLOUT_TONES = {"info", "ok", "warn", "danger"}
PILL_STATES = {
    "new": "本阶新增",
    "upgrade": "联动升级",
    "carried": "前期沿用",
    "planned": "后置预留",
    "core": "核心能力",
    "danger": "风险边界",
}
DEFAULT_MATRIX_LEGEND = [
    {"state": "new", "label": "本阶新增"},
    {"state": "upgrade", "label": "联动升级"},
    {"state": "carried", "label": "前期沿用"},
    {"state": "planned", "label": "后置预留"},
]
FILLER_PATTERNS = (
    ("综上所述", "「综上所述」等套话收尾"),
    ("总而言之", "「总而言之」等套话收尾"),
    ("下面我们来", "「下面我们来……」起跑式铺垫"),
    ("接下来让我们", "「接下来让我们……」起跑式铺垫"),
    (r"标志着.{0,12}新时代", "「标志着……新时代」拔高套话"),
    ("充分彰显", "「充分彰显」空泛拔高"),
    (r"进行(?:优化|完善|提升|改造)", "「进行＋动词」冗余表达，建议改用直接动词"),
    ("全面赋能", "「赋能」类高频空泛词"),
)


def _esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def _valid_id(value) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r"[\w-]+", value))


def _nonempty(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _badge_info(badge, default_tone="primary"):
    if isinstance(badge, str):
        return badge, default_tone
    if isinstance(badge, dict):
        return badge.get("label", ""), badge.get("tone", default_tone)
    return "", default_tone


def render_badge(badge, default_tone="primary") -> str:
    label, tone = _badge_info(badge, default_tone)
    if not _nonempty(label):
        return ""
    safe_tone = tone if tone in TONES else default_tone
    return f'<span class="pill-badge tone-{safe_tone}">{_esc(label)}</span>'


def _detail_preview_title(entry: dict) -> str:
    parts = [entry.get("title", "")]
    if entry.get("tag"):
        parts[0] = f'{parts[0]}（{entry["tag"]}）'
    if entry.get("summary"):
        parts.append(entry["summary"])
    for row in entry.get("rows", [])[:2]:
        parts.append(f'{row["label"]}：{row["value"]}')
    return "\n".join(part for part in parts if part)


def render_pill(r, pill: dict, state_override=None, label_override=None, detail_override=None, show_print_state=False) -> str:
    label = label_override if _nonempty(label_override) else pill.get("label", "")
    state = state_override or pill.get("state", "core")
    if state not in PILL_STATES:
        state = "core"
    detail_id = detail_override if detail_override is not None else pill.get("detailId")
    target = pill.get("target")
    attrs = [f'class="cap-pill state-{state}"']
    inner = (
        f'<span class="dot" aria-hidden="true"></span>'
        f'<span class="cap-text">{r.text(label, False)}</span>'
    )
    if show_print_state:
        inner += f'<span class="print-state">[{_esc(PILL_STATES[state])}]</span>'
    if detail_id and detail_id in r.detail_anchors:
        attrs.append(f'href="#{_esc(r.detail_anchors[detail_id])}"')
        attrs.append(f'data-detail="{_esc(detail_id)}"')
        if target:
            attrs.append(f'data-jump="{_esc(target)}"')
        preview = _detail_preview_title(r.details[detail_id]).replace("\n", "&#10;")
        attrs.append(f'title="{_esc(preview)}"')
        return f'<a {" ".join(attrs)}>{inner}</a>'
    if target:
        attrs.append(f'href="#{_esc(target)}"')
        attrs.append(f'data-jump="{_esc(target)}"')
        return f'<a {" ".join(attrs)}>{inner}</a>'
    return f'<span {" ".join(attrs)}>{inner}</span>'


def render_pills(r, pills: list, wrap=True) -> str:
    if not pills:
        return ""
    cls = "cap-wrap" if wrap else "cap-list"
    return f'<div class="{cls}">' + "".join(render_pill(r, pill) for pill in pills) + "</div>"


def render_callout(r, callout: dict, copy_id=None) -> str:
    tone = callout.get("tone", "info")
    if tone not in CALLOUT_TONES:
        tone = "info"
    title = callout.get("title", "")
    body = callout.get("body") or callout.get("summary") or callout.get("text") or ""
    body_id = f' id="{_esc(copy_id)}"' if copy_id else ""
    title_html = f'<strong class="callout-title">{r.text(title)}</strong>' if _nonempty(title) else ""
    body_html = f'<div class="callout-body"{body_id}>{title_html}{r.rich(body)}</div>'
    copy_btn = ""
    if callout.get("copyable") and copy_id:
        btn_label = callout.get("copyLabel") or "复制内容"
        copy_btn = (
            f'<button type="button" class="btn copy-btn js-only no-print" '
            f'data-copy-target="{_esc(copy_id)}" data-copy-label="{_esc(btn_label)}">'
            f'{_esc(btn_label)}</button>'
        )
    return f'<div class="callout tone-{tone}">{body_html}{copy_btn}</div>'


def render_matrix(r, section: dict) -> str:
    columns = section["columns"]
    groups = section["groups"]
    used_states = []
    for group in groups:
        for item in group["items"]:
            for col in columns:
                st = item.get("states", {}).get(col["id"])
                if st and st not in used_states:
                    used_states.append(st)
    legend = section.get("legend")
    if not legend:
        legend = [entry for entry in DEFAULT_MATRIX_LEGEND if entry["state"] in used_states]
    legend_items = "".join(
        f'<span class="legend-item"><i class="legend-dot state-{_esc(entry["state"])}" aria-hidden="true"></i>{_esc(entry["label"])}</span>'
        for entry in legend
    )
    legend_bar = (
        '<div class="legend-bar" aria-label="状态图例">'
        f'<div class="legend-items">{legend_items}</div>'
        '<span class="legend-tip">悬停或聚焦条目看摘要 · 点击查看详情</span>'
        "</div>"
    )
    head_cells = ['<div class="matrix-cell-h">模块分类</div>']
    for col in columns:
        badge_html = f'<span class="matrix-col-badge">{_esc(col["badge"])}</span>' if col.get("badge") else ""
        head_cells.append(f'<div class="matrix-cell-h"><span>{_esc(col["title"])}</span>{badge_html}</div>')
    rows_html = []
    for group in groups:
        note_html = f'<span>{r.text(group["note"], False)}</span>' if group.get("note") else ""
        group_cell = f'<div class="matrix-group"><strong>{r.text(group["title"], False)}</strong>{note_html}</div>'
        col_cells = []
        for col in columns:
            cid = col["id"]
            pills_html = []
            for item in group["items"]:
                states = item.get("states", {})
                if cid not in states:
                    continue
                st = states[cid]
                lbl = (item.get("labels") or {}).get(cid) or item["label"]
                did = (item.get("details") or {}).get(cid)
                if did is None:
                    did = item.get("detailId")
                pill_obj = {"label": lbl, "state": st, "detailId": did, "target": item.get("target")}
                pills_html.append(
                    render_pill(
                        r,
                        pill_obj,
                        state_override=st,
                        label_override=lbl,
                        detail_override=did,
                        show_print_state=True,
                    )
                )
            col_cells.append(
                '<div class="matrix-col">'
                f'<div class="col-mob-label">{_esc(col["title"])}</div>'
                f'<div class="cap-list">{"".join(pills_html)}</div>'
                "</div>"
            )
        rows_html.append(f'<div class="matrix-row">{group_cell}{"".join(col_cells)}</div>')
    style = f' style="--matrix-cols:{len(columns)}"'
    return (
        f'{legend_bar}<div class="matrix"{style}>'
        f'<div class="matrix-head">{"".join(head_cells)}</div>'
        f'{"".join(rows_html)}</div>'
    )


def render_detail_inventory(r) -> str:
    details = r.data.get("details", [])
    if not details:
        return ""
    cards = []
    for entry in details:
        anchor = r.detail_anchors[entry["id"]]
        tag_html = render_badge({"label": entry["tag"], "tone": entry.get("tone", "primary")}) if entry.get("tag") else ""
        summary_html = f'<p class="detail-inv-summary">{r.text(entry["summary"])}</p>' if entry.get("summary") else ""
        rows_html = "".join(
            f'<div class="d-card tone-{_esc(row.get("tone", "muted"))}">'
            f'<div class="d-label">{_esc(row["label"])}</div>'
            f'<div>{r.text(row["value"])}</div></div>'
            for row in entry.get("rows", [])
        )
        rich_html = r.rich(entry)
        cards.append(
            f'<article class="detail-inventory-card" id="{_esc(anchor)}" tabindex="-1">'
            f'<div class="detail-inv-head"><h3>{r.text(entry["title"])}</h3>{tag_html}</div>'
            f'{summary_html}{rows_html}{rich_html}</article>'
        )
    return '<div class="detail-inventory-list" id="details-inventory">' + "".join(cards) + "</div>"


def validate_modern(
    data: dict,
    evidence_ids: set[str],
    target_ids: set[str],
    text_fields,
    string_list,
    rich_fields,
    safe_url,
    validate_block,
) -> set[str]:
    theme = data.get("theme", "auto")
    if theme not in THEMES:
        raise ValueError("theme 应为 auto、light 或 dark")

    def validate_badge(badge, location):
        if badge is None:
            return
        if isinstance(badge, str):
            if not badge.strip():
                raise ValueError(f"{location}.badge 不能为空")
            return
        text_fields(badge, ("label", "tone"), f"{location}.badge", ("label",))
        if badge.get("tone", "primary") not in TONES:
            raise ValueError(f"{location}.badge.tone 无效")

    validate_badge(data.get("badge"), "报告")

    details = data.get("details", [])
    if not isinstance(details, list):
        raise ValueError("details 必须是数组")
    detail_ids: set[str] = set()
    for index, entry in enumerate(details):
        loc = f"details[{index}]"
        text_fields(entry, ("id", "title", "tag", "tone", "summary", "target"), loc, ("id", "title"))
        if not _valid_id(entry["id"]) or entry["id"] in detail_ids:
            raise ValueError(f"{loc}.id 需唯一且仅含字母、数字、中文、下划线或短横线")
        detail_ids.add(entry["id"])
        if entry.get("tone", "primary") not in TONES:
            raise ValueError(f"{loc}.tone 无效")
        if entry.get("target") and entry["target"] not in target_ids:
            raise ValueError(f"{loc}.target 需指向实际主题：{entry['target']}")
        rows = entry.get("rows", [])
        if not isinstance(rows, list):
            raise ValueError(f"{loc}.rows 必须是数组")
        for r_idx, row in enumerate(rows):
            r_loc = f"{loc}.rows[{r_idx}]"
            text_fields(row, ("label", "value", "tone"), r_loc, ("label", "value"))
            if row.get("tone", "muted") not in TONES:
                raise ValueError(f"{r_loc}.tone 无效")
        rich_fields(entry, loc)
        if any(ref not in evidence_ids for ref in entry.get("evidence", [])):
            raise ValueError(f"{loc} 引用了不存在的证据")

    for index, metric in enumerate(data.get("metrics", [])):
        loc = f"metrics[{index}]"
        text_fields(metric, ("label", "note", "tone", "target", "detailId"), loc, ("label",))
        if metric.get("tone", "primary") not in TONES:
            raise ValueError(f"{loc}.tone 无效")
        if metric.get("target") and metric["target"] not in target_ids:
            raise ValueError(f"{loc}.target 需指向实际主题")
        if metric.get("detailId") and metric["detailId"] not in detail_ids:
            raise ValueError(f"{loc}.detailId 引用了不存在的详情：{metric['detailId']}")

    for d_idx, diagram in enumerate(data.get("diagrams", [])):
        for n_idx, node in enumerate(diagram.get("nodes", [])):
            loc = f"diagrams[{d_idx}].nodes[{n_idx}]"
            text_fields(node, ("detailId", "target"), loc)
            if node.get("detailId") and node["detailId"] not in detail_ids:
                raise ValueError(f"{loc}.detailId 引用了不存在的详情：{node['detailId']}")
            if node.get("target") and node["target"] not in target_ids:
                raise ValueError(f"{loc}.target 需指向实际主题：{node['target']}")

    def validate_pill(pill, loc):
        text_fields(pill, ("label", "state", "detailId", "target"), loc, ("label",))
        if pill.get("state", "core") not in PILL_STATES:
            raise ValueError(f"{loc}.state 无效：{pill.get('state')}")
        if pill.get("detailId") and pill["detailId"] not in detail_ids:
            raise ValueError(f"{loc}.detailId 引用了不存在的详情：{pill['detailId']}")
        if pill.get("target") and pill["target"] not in target_ids:
            raise ValueError(f"{loc}.target 需指向实际主题：{pill['target']}")

    def validate_callout_obj(callout, loc):
        text_fields(callout, ("title", "body", "summary", "text", "tone", "copyLabel"), loc)
        if "copyable" in callout and not isinstance(callout["copyable"], bool):
            raise ValueError(f"{loc}.copyable 必须是布尔值")
        if callout.get("tone", "info") not in CALLOUT_TONES:
            raise ValueError(f"{loc}.tone 无效")
        body = callout.get("body") or callout.get("summary") or callout.get("text")
        if not _nonempty(body):
            raise ValueError(f"{loc} 必须包含非空 body")

    def walk_block(section, loc, depth=0):
        validate_badge(section.get("badge"), loc)
        kind = section.get("kind", "cards")
        if kind not in ("table", "matrix") and "columns" in section:
            cols = section["columns"]
            if type(cols) is not int or cols not in (2, 3):
                raise ValueError(f"{loc}.columns 应为整数 2 或 3")
        if "filters" in section:
            filters = section["filters"]
            if not isinstance(filters, list):
                raise ValueError(f"{loc}.filters 必须是数组")
            seen_f = set()
            for fi, flt in enumerate(filters):
                text_fields(flt, ("id", "label"), f"{loc}.filters[{fi}]", ("id", "label"))
                if flt["id"] in seen_f:
                    raise ValueError(f"{loc}.filters id 重复：{flt['id']}")
                seen_f.add(flt["id"])
        if "callout" in section and section["callout"] is not None:
            validate_callout_obj(section["callout"], f"{loc}.callout")
        if kind == "callout":
            validate_callout_obj(section, loc)
        elif kind == "capsules":
            pills = section.get("pills")
            if not isinstance(pills, list) or not pills:
                raise ValueError(f"{loc}.pills 必须是非空数组")
            for pi, pill in enumerate(pills):
                validate_pill(pill, f"{loc}.pills[{pi}]")
        elif kind == "matrix":
            cols = section.get("columns")
            groups = section.get("groups")
            if not isinstance(cols, list) or not (2 <= len(cols) <= 5):
                raise ValueError(f"{loc}.columns 需包含 2 至 5 列定义")
            col_ids = set()
            for ci, col in enumerate(cols):
                c_loc = f"{loc}.columns[{ci}]"
                text_fields(col, ("id", "title", "badge"), c_loc, ("id", "title"))
                if not _valid_id(col["id"]) or col["id"] in col_ids:
                    raise ValueError(f"{c_loc}.id 必须唯一且格式合法")
                col_ids.add(col["id"])
            if "legend" in section:
                legend = section["legend"]
                if not isinstance(legend, list):
                    raise ValueError(f"{loc}.legend 必须是数组")
                for li, entry in enumerate(legend):
                    text_fields(entry, ("state", "label"), f"{loc}.legend[{li}]", ("state", "label"))
                    if entry["state"] not in PILL_STATES:
                        raise ValueError(f"{loc}.legend[{li}].state 无效")
            if not isinstance(groups, list) or not groups:
                raise ValueError(f"{loc}.groups 必须是非空数组")
            for gi, group in enumerate(groups):
                g_loc = f"{loc}.groups[{gi}]"
                text_fields(group, ("title", "note"), g_loc, ("title",))
                items = group.get("items")
                if not isinstance(items, list) or not items:
                    raise ValueError(f"{g_loc}.items 必须是非空数组")
                for ii, item in enumerate(items):
                    i_loc = f"{g_loc}.items[{ii}]"
                    text_fields(item, ("label", "detailId", "target"), i_loc, ("label",))
                    if item.get("detailId") and item["detailId"] not in detail_ids:
                        raise ValueError(f"{i_loc}.detailId 引用了不存在的详情：{item['detailId']}")
                    if item.get("target") and item["target"] not in target_ids:
                        raise ValueError(f"{i_loc}.target 需指向实际主题：{item['target']}")
                    states = item.get("states")
                    if not isinstance(states, dict) or not states:
                        raise ValueError(f"{i_loc}.states 必须是非空映射")
                    for cid, st in states.items():
                        if cid not in col_ids:
                            raise ValueError(f"{i_loc}.states 引用了未定义的列：{cid}")
                        if st not in PILL_STATES:
                            raise ValueError(f"{i_loc}.states[{cid}] 无效：{st}")
                    labels = item.get("labels") if "labels" in item else {}
                    if not isinstance(labels, dict):
                        raise ValueError(f"{i_loc}.labels 必须是对象")
                    for cid, lbl in labels.items():
                        if cid not in col_ids or not _nonempty(lbl):
                            raise ValueError(f"{i_loc}.labels[{cid}] 需对应已定义列且非空")
                    details_map = item.get("details") if "details" in item else {}
                    if not isinstance(details_map, dict):
                        raise ValueError(f"{i_loc}.details 必须是对象")
                    for cid, did in details_map.items():
                        if cid not in col_ids or did not in detail_ids:
                            raise ValueError(f"{i_loc}.details[{cid}] 需引用有效列和已定义 detailId")
        if kind in ("cards", "checklist", "comparison"):
            for ii, item in enumerate(section.get("items", [])):
                if isinstance(item, str):
                    continue
                i_loc = f"{loc}.items[{ii}]"
                text_fields(item, ("tone", "detailId", "target", "filterTag"), i_loc)
                validate_badge(item.get("badge"), i_loc)
                if item.get("tone", "primary") not in TONES:
                    raise ValueError(f"{i_loc}.tone 无效")
                if item.get("detailId") and item["detailId"] not in detail_ids:
                    raise ValueError(f"{i_loc}.detailId 引用了不存在的详情：{item['detailId']}")
                if item.get("target") and item["target"] not in target_ids:
                    raise ValueError(f"{i_loc}.target 需指向实际主题")
                if "pills" in item:
                    if not isinstance(item["pills"], list):
                        raise ValueError(f"{i_loc}.pills 必须是数组")
                    for pi, pill in enumerate(item["pills"]):
                        validate_pill(pill, f"{i_loc}.pills[{pi}]")

        blocks = section.get("blocks", [])
        if not isinstance(blocks, list) or (blocks and depth >= 2):
            raise ValueError(f"{loc}.blocks 应为数组，且嵌套不超过两层")
        for bi, sub in enumerate(blocks):
            b_loc = f"{loc}.blocks[{bi}]"
            validate_block(sub, b_loc, depth + 1, require_title=False)
            walk_block(sub, b_loc, depth + 1)

        for fi, fold in enumerate(section.get("folds", [])):
            walk_block(fold, f"{loc}.folds[{fi}]", depth + 1)

    for si, section in enumerate(data.get("sections", [])):
        walk_block(section, f"sections[{si}]", 0)
    return detail_ids


def modern_unknown_fields(data: dict) -> list[str]:
    warnings: list[str] = []
    rich = {"paragraphs", "bullets", "links", "evidence"}

    def check(value, allowed, where):
        if not isinstance(value, dict):
            return
        for key in sorted(value.keys() - allowed):
            warnings.append(f"{where}.{key}：未识别字段，不保证显示在正文")

    if isinstance(data.get("badge"), dict):
        check(data["badge"], {"label", "tone"}, "报告.badge")

    for i, entry in enumerate(data.get("details", [])):
        where = f"details[{i}]"
        check(entry, {"id", "title", "tag", "tone", "summary", "rows", "target"} | rich, where)
        for ri, row in enumerate(entry.get("rows", [])):
            check(row, {"label", "value", "tone"}, f"{where}.rows[{ri}]")

    def walk(section, where):
        if not isinstance(section, dict):
            return
        if isinstance(section.get("badge"), dict):
            check(section["badge"], {"label", "tone"}, f"{where}.badge")
        for fi, flt in enumerate(section.get("filters", [])):
            check(flt, {"id", "label"}, f"{where}.filters[{fi}]")
        if isinstance(section.get("callout"), dict):
            check(section["callout"], {"title", "body", "summary", "text", "tone", "copyable", "copyLabel"} | rich, f"{where}.callout")
        for pi, pill in enumerate(section.get("pills", [])):
            check(pill, {"label", "state", "detailId", "target"}, f"{where}.pills[{pi}]")
        for ii, item in enumerate(section.get("items", [])):
            if isinstance(item, dict):
                if isinstance(item.get("badge"), dict):
                    check(item["badge"], {"label", "tone"}, f"{where}.items[{ii}].badge")
                for pi, pill in enumerate(item.get("pills", [])):
                    check(pill, {"label", "state", "detailId", "target"}, f"{where}.items[{ii}].pills[{pi}]")
        if section.get("kind") == "matrix":
            for ci, col in enumerate(section.get("columns", [])):
                check(col, {"id", "title", "badge"}, f"{where}.columns[{ci}]")
            for li, leg in enumerate(section.get("legend", [])):
                check(leg, {"state", "label"}, f"{where}.legend[{li}]")
            for gi, grp in enumerate(section.get("groups", [])):
                check(grp, {"title", "note", "items"}, f"{where}.groups[{gi}]")
                for ii, item in enumerate(grp.get("items", [])):
                    check(item, {"label", "detailId", "target", "states", "labels", "details"}, f"{where}.groups[{gi}].items[{ii}]")
        for bi, sub in enumerate(section.get("blocks", [])):
            walk(sub, f"{where}.blocks[{bi}]")
        for fi, fold in enumerate(section.get("folds", [])):
            walk(fold, f"{where}.folds[{fi}]")

    for i, section in enumerate(data.get("sections", [])):
        walk(section, f"sections[{i}]")
    return warnings


def _strip_markup(text: str) -> str:
    cleaned = re.sub(r"`[^`\n]+`", "", text)
    cleaned = re.sub(r"https?://\S+", "", cleaned)
    cleaned = re.sub(r"\[\[[^\]\n]+\]\]", "", cleaned)
    cleaned = re.sub(r"\*\*|==", "", cleaned)
    return cleaned.strip()


def style_readability_warnings(data: dict) -> list[str]:
    """基于 STE-zh 与平实中文原则给出非阻塞可读性提醒。"""
    warnings: list[str] = []
    mode = data.get("readingMode", "tabs")
    verdict = data.get("verdict", {})
    verdict_summary = _strip_markup(str(verdict.get("summary", "")))
    limit = 140 if mode == "tabs" else 180
    if len(verdict_summary) > limit:
        warnings.append(f"核心结论摘要超过 {limit} 字；建议拆成简短总判断＋KPI 卡或下沉至正文")

    long_prose: list[str] = []
    long_sentences: list[str] = []
    stacked_de: list[str] = []
    filler_hits: list[str] = []
    dense_citations: list[str] = []
    long_matrix_labels: list[str] = []

    def inspect_text(raw: str, loc: str, check_citations=False):
        if not isinstance(raw, str) or not raw.strip():
            return
        if check_citations and len(re.findall(r"\[\[[^\]\n]+\]\]", raw)) >= 4:
            dense_citations.append(loc)
        plain = _strip_markup(raw)
        if not plain:
            return
        sentences = [s.strip() for s in re.split(r"[。！？；\n]+", plain) if s.strip()]
        if len(plain) > 160 or len(sentences) > 4:
            long_prose.append(f"{loc}（{len(plain)} 字/{len(sentences)} 句）")
        for sent in sentences:
            cjk = len(re.findall(r"[\u3400-\u9fff]", sent))
            if cjk >= 20 and len(sent) > 55:
                long_sentences.append(f"{loc}「{sent[:18]}…」")
            if cjk >= 15 and sent.count("的") >= 4:
                stacked_de.append(f"{loc}「{sent[:18]}…」")
        for pat, desc in FILLER_PATTERNS:
            if re.search(pat, plain):
                filler_hits.append(f"{loc} 命中{desc}")

    inspect_text(verdict.get("summary", ""), "verdict.summary", check_citations=True)

    def walk_block(block: dict, loc: str):
        inspect_text(block.get("summary", ""), f"{loc}.summary", check_citations=True)
        inspect_text(block.get("text", ""), f"{loc}.text")
        for pi, p in enumerate(block.get("paragraphs", [])):
            inspect_text(p, f"{loc}.paragraphs[{pi}]")
        for ii, item in enumerate(block.get("items", [])):
            if isinstance(item, str):
                inspect_text(item, f"{loc}.items[{ii}]")
            elif isinstance(item, dict):
                inspect_text(item.get("body") or item.get("summary") or "", f"{loc}.items[{ii}]")
                for pi, p in enumerate(item.get("paragraphs", [])):
                    inspect_text(p, f"{loc}.items[{ii}].paragraphs[{pi}]")
        if block.get("kind") == "matrix":
            for gi, grp in enumerate(block.get("groups", [])):
                for ii, item in enumerate(grp.get("items", [])):
                    lbl = _strip_markup(str(item.get("label", "")))
                    if len(lbl) > 28:
                        long_matrix_labels.append(f"{loc}.groups[{gi}].items[{ii}]「{lbl[:16]}…」")
        for bi, sub in enumerate(block.get("blocks", [])):
            walk_block(sub, f"{loc}.blocks[{bi}]")

    for si, section in enumerate(data.get("sections", [])):
        walk_block(section, f"sections[{si}]")

    if long_prose:
        warnings.append("部分正文段落偏长，建议拆为要点或下沉到悬停/抽屉详情：" + "、".join(long_prose[:2]))
    if long_sentences:
        warnings.append("部分中文句子偏长（>55字），建议拆短句先说动作与结果：" + "、".join(long_sentences[:2]))
    if stacked_de:
        warnings.append("存在「的」字连用（>=4次），建议改为短语并列：" + "、".join(stacked_de[:2]))
    if dense_citations:
        warnings.append("摘要行内角标较密（>=4处），次要出处建议放到本节来源或详情抽屉：" + "、".join(dense_citations[:2]))
    if long_matrix_labels:
        warnings.append("演进矩阵胶囊文字较长（>28字），建议保留短名称并将说明移入 details：" + "、".join(long_matrix_labels[:2]))
    if filler_hits:
        warnings.append("表达含模板化或空转用语（如属原文引语或领域专有词请忽略）：" + "；".join(filler_hits[:2]))
    return warnings
