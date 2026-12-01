from __future__ import annotations

import html

PALETTE = {
    "present": ("--c-workflow", "#89cff0"),
    "channel": ("--c-case", "#4ecdc4"),
    "engine": ("--c-device", "#6bcb77"),
    "external": ("--c-report", "#7c6f83"),
}

CARD_HEX = "#f7f3e8"
PAPER_HEX = "#f3efe2"

LAYER_LABEL_X = 40
LAYER_LABEL_W = 110


def _esc(text) -> str:
    return html.escape(str(text), quote=True)


def _blend(hex_color: str, weight: float) -> str:
    r = int(hex_color[1:3], 16)
    g = int(hex_color[3:5], 16)
    b = int(hex_color[5:7], 16)
    br = int(CARD_HEX[1:3], 16)
    bg = int(CARD_HEX[3:5], 16)
    bb = int(CARD_HEX[5:7], 16)
    mixed = (
        round(r * weight + br * (1 - weight)),
        round(g * weight + bg * (1 - weight)),
        round(b * weight + bb * (1 - weight)),
    )
    return "#{:02x}{:02x}{:02x}".format(*mixed)


def _tone(node) -> tuple[str, str]:
    return PALETTE.get(node.get("tone", "channel"), PALETTE["channel"])


def _orth_path(points, radius=8.0) -> str:
    if len(points) < 2:
        return ""
    parts = [f"M{points[0][0]:.1f} {points[0][1]:.1f}"]
    for index in range(1, len(points) - 1):
        x0, y0 = points[index - 1]
        x1, y1 = points[index]
        x2, y2 = points[index + 1]
        d1 = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        d2 = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        if d1 == 0 or d2 == 0:
            continue
        cut = min(radius, d1 / 2, d2 / 2)
        ax = x1 - (x1 - x0) / d1 * cut
        ay = y1 - (y1 - y0) / d1 * cut
        bx = x1 + (x2 - x1) / d2 * cut
        by = y1 + (y2 - y1) / d2 * cut
        parts.append(f"L{ax:.1f} {ay:.1f}")
        parts.append(f"Q{x1:.1f} {y1:.1f} {bx:.1f} {by:.1f}")
    parts.append(f"L{points[-1][0]:.1f} {points[-1][1]:.1f}")
    return " ".join(parts)


def _route(a, b, port=0.5):
    if a["row"] == b["row"]:
        if b["x"] >= a["x"]:
            return [(a["x"] + a["w"], a["cy"]), (b["x"], b["cy"])]
        return [(a["x"], a["cy"]), (b["x"] + b["w"], b["cy"])]
    entry_x = b["x"] + b["w"] * port
    if b["row"] > a["row"]:
        start = [(a["cx"], a["y"] + a["h"])]
        corridor = (a["y"] + a["h"] + b["y"]) / 2
        end = [(entry_x, b["y"])]
        if abs(entry_x - a["cx"]) < 1:
            return start + end
        return start + [(a["cx"], corridor), (entry_x, corridor)] + end
    start = [(a["cx"], a["y"])]
    corridor = (b["y"] + b["h"] + a["y"]) / 2
    end = [(entry_x, b["y"] + b["h"])]
    if abs(entry_x - a["cx"]) < 1:
        return start + end
    return start + [(a["cx"], corridor), (entry_x, corridor)] + end


def _polyline_mid(points):
    segments = []
    total = 0.0
    for index in range(len(points) - 1):
        x0, y0 = points[index]
        x1, y1 = points[index + 1]
        length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        segments.append((length, x0, y0, x1, y1))
        total += length
    if total == 0:
        return points[0]
    target = total / 2
    walked = 0.0
    for length, x0, y0, x1, y1 in segments:
        if walked + length >= target and length > 0:
            ratio = (target - walked) / length
            return (x0 + (x1 - x0) * ratio, y0 + (y1 - y0) * ratio)
        walked += length
    return points[-1]


def _edge_class(edge) -> str:
    if edge.get("emphasis"):
        return "edge edge--strong"
    if edge.get("kind") == "http":
        return "edge edge--http"
    return "edge"


def _edge_markup(edge, pos):
    a = pos.get(edge["from"])
    b = pos.get(edge["to"])
    if not a or not b:
        return ""
    points = _route(a, b, edge.get("to_port", 0.5))
    label = edge.get("label", "")
    markup = [f'<path class="{_edge_class(edge)}" d="{_orth_path(points)}" />']
    if label:
        mx, my = _polyline_mid(points)
        markup.append(
            f'<text class="edge__label" x="{mx:.1f}" y="{my - 6:.1f}" '
            f'text-anchor="middle">{_esc(label)}</text>'
        )
    return "".join(markup)


def _node_markup(node, box) -> str:
    _, tone_hex = _tone(node)
    weight = 0.38 if node.get("tone") == "external" else 0.58
    fill = _blend(tone_hex, weight)
    x, y, w, h = box["x"], box["y"], box["w"], box["h"]
    parts = [
        f'<g class="nd" data-node="{_esc(node["id"])}">',
        f'<rect class="nd__shadow" x="{x + 5:.1f}" y="{y + 5:.1f}" '
        f'width="{w}" height="{h}" rx="3" />',
        f'<rect class="nd__box" x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="3" '
        f'fill="{fill}" />',
        f'<rect class="nd__bar" x="{x + 12:.1f}" y="{y + 14:.1f}" width="8" '
        f'height="{h - 28}" rx="2" fill="{tone_hex}" />',
        f'<text class="nd__title" x="{x + 34:.1f}" y="{y + 34:.1f}">{_esc(node["title"])}</text>',
        f'<text class="nd__sub" x="{x + 34:.1f}" y="{y + 56:.1f}">{_esc(node["sub"])}</text>',
    ]
    if node.get("quant"):
        parts.append(
            f'<text class="nd__quant" x="{x + 34:.1f}" y="{y + 74:.1f}">'
            f"{_esc(node['quant'])}</text>"
        )
    parts.append("</g>")
    return "".join(parts)


def _boundary_markup(boundary, pos) -> str:
    boxes = [pos[node_id] for node_id in boundary.get("nodes", []) if node_id in pos]
    if not boxes:
        return ""
    pad = boundary.get("pad", 14)
    left = min(box["x"] for box in boxes) - pad
    top = min(box["y"] for box in boxes) - pad
    right = max(box["x"] + box["w"] for box in boxes) + pad
    bottom = max(box["y"] + box["h"] for box in boxes) + pad
    return (
        f'<rect class="boundary" x="{left:.1f}" y="{top:.1f}" '
        f'width="{right - left:.1f}" height="{bottom - top:.1f}" rx="4" />'
        f'<text class="boundary__label" x="{left + 2:.1f}" y="{top - 8:.1f}">'
        f"{_esc(boundary.get('label', ''))}</text>"
    )


def _diagram_svg(diagram, layers) -> str:
    cols = diagram["cols"]
    rows = diagram["rows"]
    node_w = diagram["node_w"]
    node_h = diagram["node_h"]
    view = diagram["view"]

    pos = {}
    for node in diagram["nodes"]:
        x = cols[node["col"]]
        y = rows[node["row"]]["y"]
        pos[node["id"]] = {
            "x": x,
            "y": y,
            "w": node_w,
            "h": node_h,
            "cx": x + node_w / 2,
            "cy": y + node_h / 2,
            "row": node["row"],
            "col": node["col"],
        }

    layer_names = {layer["id"]: layer["name"] for layer in layers}
    row_boxes = {node["id"]: pos[node["id"]] for node in diagram["nodes"]}

    layer_gutter = []
    previous_layer = None
    for index, row in enumerate(rows):
        layer_id = row.get("layer")
        if not layer_id or layer_id == previous_layer:
            previous_layer = layer_id
            continue
        previous_layer = layer_id
        cy = row["y"] + node_h / 2
        layer_gutter.append(
            f'<text class="layer__name" x="{LAYER_LABEL_X}" y="{cy + 4:.1f}">'
            f"{_esc(layer_names.get(layer_id, layer_id))}</text>"
            f'<line class="layer__rule" x1="{LAYER_LABEL_X}" y1="{cy + 18:.1f}" '
            f'x2="{LAYER_LABEL_X + LAYER_LABEL_W - 10}" y2="{cy + 18:.1f}" />'
        )

    edges = "".join(_edge_markup(edge, pos) for edge in diagram["edges"])
    nodes = "".join(_node_markup(node, row_boxes[node["id"]]) for node in diagram["nodes"])
    boundary = ""
    if diagram.get("boundary"):
        boundary += _boundary_markup(diagram["boundary"], pos)
    for item in diagram.get("boundaries") or []:
        boundary += _boundary_markup(item, pos)

    return (
        f'<figure class="figure">'
        f'<svg class="diagram" viewBox="0 0 {view["w"]} {view["h"]}" '
        f'role="img" aria-label="{_esc(diagram["title"])}">'
        f"{''.join(layer_gutter)}"
        f"{boundary}{edges}{nodes}"
        f"</svg>"
        f'<figcaption class="figure__cap">{_esc(diagram["caption"])}</figcaption>'
        f"</figure>"
    )


def _legend() -> str:
    return (
        '<div class="legend">'
        '<span class="legend__item"><i class="line line--strong"></i>主链路</span>'
        '<span class="legend__item"><i class="line line--dep"></i>依赖 / 装配 / 调用</span>'
        '<span class="legend__item"><i class="line line--http"></i>HTTP 跨系统</span>'
        '<span class="legend__item"><i class="box box--present"></i>展示层</span>'
        '<span class="legend__item"><i class="box box--channel"></i>通道与记账</span>'
        '<span class="legend__item"><i class="box box--engine"></i>能力核心</span>'
        '<span class="legend__item"><i class="box box--external"></i>外部 / 存储</span>'
        "</div>"
    )


def _kpi(value, label, tone: str, note: str = "") -> str:
    note_markup = f'<div class="kpi__note">{_esc(note)}</div>' if note else ""
    return (
        f'<div class="kpi kpi--{tone}">'
        f'<div class="kpi__value">{_esc(value)}</div>'
        f'<div class="kpi__label">{_esc(label)}</div>'
        f"{note_markup}"
        "</div>"
    )


KIND_LABELS = {
    "django_app": "个 App",
    "backend_infra": "个基础设施",
    "engine": "个引擎包",
    "frontend_module": "个页面模块",
    "frontend_shared": "个共享层",
}


def _layer_cards(data) -> str:
    layers = data["layers"]["layers"]
    cards = []
    for index, layer in enumerate(layers):
        modules = [item for item in data["modules"] if item["layer"] == layer["id"]]
        kinds = {}
        for item in modules:
            kinds[item["kind"]] = kinds.get(item["kind"], 0) + 1
        kind_text = " · ".join(
            f"{count} {KIND_LABELS.get(name, name)}" for name, count in sorted(kinds.items())
        )
        tone = {"present": "present", "channel": "channel", "engine": "engine"}.get(
            layer["id"], "external"
        )
        tilt = ["-0.5deg", "0.6deg", "-0.4deg"][index % 3]
        cards.append(
            f'<div class="lcard lcard--{tone}" style="--tilt:{tilt}">'
            f'<div class="lcard__head"><span class="lcard__name">{_esc(layer["name"])}</span>'
            f'<span class="lcard__count">{len(modules)} 个模块</span></div>'
            f'<div class="lcard__path">{_esc(layer["path_hint"])}</div>'
            f'<div class="lcard__rule">{_esc(layer["rule"])}</div>'
            f'<div class="lcard__kinds">{_esc(kind_text)}</div>'
            "</div>"
        )
    return "".join(cards)


def _gate_chip(label, value, ok: bool) -> str:
    state = "ok" if ok else "bad"
    return (
        f'<div class="gate gate--{state}">'
        f'<span class="gate__value">{_esc(value)}</span>'
        f'<span class="gate__label">{_esc(label)}</span>'
        "</div>"
    )


def _module_table(data) -> str:
    layer_names = {layer["id"]: layer["name"] for layer in data["layers"]["layers"]}
    rows = []
    for module in sorted(data["modules"], key=lambda item: (item["layer"], item["id"])):
        stats = module["stats"]
        scale = f"{stats['loc']} 行 / {stats['files']} 文件"
        schema = ""
        if stats["tables"] or stats["endpoints"]:
            schema = f"{stats['tables']} 表 / {stats['endpoints']} 端点"
        status = "ok" if stats["exists"] and stats["entry_ok"] else "bad"
        status_text = "在位" if status == "ok" else "缺文件"
        rows.append(
            f'<tr data-search="{_esc(module["id"] + " " + module["short"] + " " + module["responsibility"] + " " + module["path"])}">'
            f"<td><code>{_esc(module['short'])}</code></td>"
            f'<td><span class="tag tag--{module["layer"]}">{_esc(layer_names.get(module["layer"], module["layer"]))}</span></td>'
            f'<td class="cell--wide">{_esc(module["responsibility"])}'
            f'<div class="cell__path">{_esc(module["path"])}</div></td>'
            f'<td class="cell--num">{_esc(scale)}</td>'
            f'<td class="cell--num">{_esc(schema) or "—"}</td>'
            f'<td class="cell--num">{stats["tests"] or "—"}</td>'
            f'<td><span class="dot dot--{status}">{_esc(status_text)}</span></td>'
            "</tr>"
        )
    return (
        '<table class="sheet" id="module-table">'
        "<thead><tr>"
        "<th>模块</th><th>层</th><th>职责 / 路径</th>"
        "<th>规模</th><th>表 / 端点</th><th>用例引用</th><th>状态</th>"
        "</tr></thead>"
        f"<tbody>{''.join(rows)}</tbody>"
        "</table>"
    )


def _matrix(data) -> str:
    apps = [item["id"] for item in data["modules"] if item["kind"] == "django_app"]
    lookup = {}
    for edge in data["edges"]:
        if edge["from"] in apps and edge["to"] in apps:
            lookup[(edge["from"], edge["to"])] = edge["count"]
    head = "".join(f'<th class="mtx__col"><span>{_esc(app)}</span></th>' for app in apps)
    body = []
    for src in apps:
        cells = []
        for dst in apps:
            count = lookup.get((src, dst), 0)
            level = "zero" if count == 0 else ("low" if count <= 2 else "high")
            cells.append(f'<td class="mtx__cell mtx__cell--{level}">{count or ""}</td>')
        body.append(f'<tr><th class="mtx__row">{_esc(src)}</th>{"".join(cells)}</tr>')
    return (
        '<div class="mtx"><table class="mtx__table">'
        f"<thead><tr><th class='mtx__corner'>被依赖 →</th>{head}</tr></thead>"
        f"<tbody>{''.join(body)}</tbody></table></div>"
    )


def _engine_edges(data) -> str:
    rows = [edge for edge in data["edges"] if edge["to"].startswith("eng.")]
    rows.sort(key=lambda item: item["count"], reverse=True)
    if not rows:
        return '<p class="muted">没有任何 backend → engines 的 import。</p>'
    body = []
    for edge in rows:
        samples = "".join(
            f'<li><code class="path">{_esc(sample)}</code></li>' for sample in edge["samples"]
        )
        body.append(
            f"<tr><td><code>{_esc(edge['from'])}</code></td>"
            f"<td><code>{_esc(edge['to'])}</code></td>"
            f'<td class="cell--num">{edge["count"]}</td>'
            f'<td><ul class="samples">{samples}</ul></td></tr>'
        )
    return (
        '<table class="sheet sheet--compact">'
        "<thead><tr><th>从</th><th>到</th><th>次数</th><th>样例</th></tr></thead>"
        f"<tbody>{''.join(body)}</tbody></table>"
    )


def _gates_view(data) -> str:
    boundary = data["gates"]["boundary"]
    size = data["gates"]["size"]
    model = data["gates"]["model"]

    chips = [
        _gate_chip(
            "跨 App ORM 写（新）",
            boundary["orm_new"],
            boundary["orm_new"] == 0,
        ),
        _gate_chip(
            "跨 App 内部 import（新）",
            boundary["import_new"],
            boundary["import_new"] == 0,
        ),
        _gate_chip(
            "引擎能力泄露（新）",
            boundary["engine_new"],
            boundary["engine_new"] == 0,
        ),
        _gate_chip(
            "engines 反向依赖 django",
            len(boundary["reverse"]),
            not boundary["reverse"],
        ),
        _gate_chip("文件体积超限", size["count"], size["count"] == 0),
        _gate_chip(
            "模型未登记模块",
            len(model["unregistered"]),
            not model["unregistered"],
        ),
    ]
    chips_html = "".join(chips)

    reverse_rows = "".join(
        f'<tr><td><code class="path">{_esc(item["file"])}</code></td>'
        f'<td class="cell--num">{item["line"]}</td>'
        f"<td><code>{_esc(item['target'])}</code></td></tr>"
        for item in boundary["reverse"]
    )
    reverse_block = (
        '<p class="muted">零违规：engines 下没有任何 django / backend.apps 的 import。</p>'
        if not boundary["reverse"]
        else '<table class="sheet sheet--compact"><thead><tr><th>文件</th><th>行</th><th>目标</th></tr></thead>'
        f"<tbody>{reverse_rows}</tbody></table>"
    )

    size_rows = "".join(
        f'<tr><td><code class="path">{_esc(item["file"])}</code></td>'
        f'<td class="cell--num">{item["lines"]}</td>'
        f'<td class="cell--num">{item["limit"]}</td>'
        f'<td class="cell--num" style="color:var(--app-status-danger-text)">+{item["excess"]}</td></tr>'
        for item in size["items"]
    )

    return (
        '<section class="view" id="view-gates">'
        f'<div class="gates">{chips_html}</div>'
        '<div class="panel"><h3 class="panel__title">engines 反向依赖扫描</h3>'
        f"{reverse_block}</div>"
        '<div class="panel"><h3 class="panel__title">文件体积超限</h3>'
        '<p class="muted">py 上限 400 行、vue 上限 500 行；豁免清单在 utils/frontend-whitelist.json。</p>'
        '<table class="sheet sheet--compact"><thead><tr>'
        "<th>文件</th><th>行数</th><th>上限</th><th>超出</th></tr></thead>"
        f"<tbody>{size_rows}</tbody></table></div>"
        "</section>"
    )


def _model_issues(data) -> str:
    model = data["gates"]["model"]
    blocks = []
    mapping = (
        ("unregistered", "代码里有、模型未登记"),
        ("dangling", "模型登记了、代码不存在"),
        ("missing_entry", "对外入口不存在"),
        ("bad_layer", "层 id 未声明"),
        ("diagram", "图引用问题"),
    )
    for key, label in mapping:
        items = model.get(key) or []
        if not items:
            continue
        lis = "".join(f"<li><code>{_esc(item)}</code></li>" for item in items)
        blocks.append(f'<div class="issue"><b>{_esc(label)}</b><ul>{lis}</ul></div>')
    if not blocks:
        return (
            '<div class="banner banner--ok">'
            "<b>模型与代码一致</b>"
            "<span>没有未登记的模块，也没有悬空登记或图引用问题。</span>"
            "</div>"
        )
    return f'<div class="banner banner--bad"><b>模型与代码有偏差</b>{"".join(blocks)}</div>'


def _deep_links(data) -> str:
    items = [
        ("ARCH-AGENT业务关系图.html", "AGENT 业务关系图 · archify 原图"),
        ("ARCH-AGENT代码设计图.html", "AGENT 代码设计图 · 前端 / 后端 / 数据库"),
        ("ARCH-AGENT运行流程图.html", "AGENT 真实运行流程 · 含异常分支"),
        ("ARCH-AGENT运行时序.html", "AGENT 真实运行时序 · 一次任务"),
        ("ARCH-平台架构图.html", "archify 原图 · 深读 / 导出 / 对外演示"),
        ("ARCH-助手数据链路.html", "archify 原图 · 深读 / 导出"),
        ("ARCH-平台架构设计.md", "叙述型说明书（其表格数字以本页为准）"),
        ("ARCH-Engines架构.md", "engines 真相源"),
        ("GUIDE-创建Agent清单.md", "新建 Agent 角色的落地步骤"),
        ("arch-model/modules.json", "模块台账 · 人手改这里"),
        ("arch-model/layers.json", "层与禁止依赖方向"),
        ("arch-hub.data.json", "数据快照（页面注入的同一份）"),
    ]
    rows = "".join(
        f'<li><a href="{_esc(href)}" target="_blank" rel="noopener">{_esc(href)}</a>'
        f"<span>{_esc(desc)}</span></li>"
        for href, desc in items
    )
    return (
        '<div class="panel"><h3 class="panel__title">仓库内文件</h3>'
        f'<ul class="links">{rows}</ul></div>'
        '<div class="panel"><h3 class="panel__title">重新生成</h3>'
        '<pre class="code">python -m utils.arch_hub build\n'
        "python -m utils.arch_hub check</pre>"
        '<p class="muted">build 覆盖本页与 arch-hub.data.json；check 只校验模型与代码是否一致，不写文件。</p>'
        "</div>"
    )


def _overview(data) -> str:
    totals = data["totals"]
    boundary = data["gates"]["boundary"]
    cards = [
        _kpi(totals["apps"], "Django App", "present", f"{totals['endpoints']} 个端点"),
        _kpi(totals["tables"], "数据库表", "channel", f"{totals['prefixes']} 组前缀"),
        _kpi(
            totals["modules"],
            "前端模块",
            "present",
            f"直连 api-client ×{totals.get('fe_with_client', 0)}",
        ),
        _kpi(
            len([m for m in data["modules"] if m["kind"] == "engine"]),
            "engines 包",
            "engine",
            "零 django",
        ),
        _kpi(len(data["edges"]), "依赖边", "channel", "静态解析实测"),
        _kpi(data["gates"]["size"]["count"], "体积超限", "external", "py 400 · vue 500"),
    ]
    return (
        '<section class="view is-active" id="view-overview">'
        f'<div class="kpis">{"".join(cards)}</div>'
        '<div class="panel"><h3 class="panel__title">三层分工</h3>'
        '<p class="muted">层按依赖方向人工划分；每层的模块数与禁令见卡片。</p>'
        f'<div class="lcards">{_layer_cards(data)}</div></div>'
        f"{_model_issues(data)}"
        '<div class="panel"><h3 class="panel__title">当前边界状态</h3>'
        '<div class="gates">'
        + _gate_chip("跨 App ORM 写", boundary["orm_new"], boundary["orm_new"] == 0)
        + _gate_chip("跨 App 内部 import", boundary["import_new"], boundary["import_new"] == 0)
        + _gate_chip("引擎能力泄露", boundary["engine_new"], boundary["engine_new"] == 0)
        + _gate_chip("engines 反向依赖", len(boundary["reverse"]), not boundary["reverse"])
        + "</div></div>"
        "</section>"
    )


def _layers_view(data) -> str:
    platform = next((item for item in data["diagrams"] if item["id"] == "platform"), None)
    if not platform:
        return '<section class="view" id="view-layers"></section>'
    return (
        '<section class="view" id="view-layers">'
        '<div class="panel"><h3 class="panel__title">平台分层与依赖方向</h3>'
        f"{_diagram_svg(platform, data['layers']['layers'])}"
        f"{_legend()}"
        "</div>"
        '<div class="panel"><h3 class="panel__title">跨 App import 矩阵</h3>'
        '<p class="muted">行 = import 来源，列 = 被依赖的 App；数字来自静态解析，空白为 0。</p>'
        f"{_matrix(data)}</div>"
        '<div class="panel"><h3 class="panel__title">backend → engines 的实际引用</h3>'
        f"{_engine_edges(data)}</div>"
        "</section>"
    )


def _agent_view(data) -> str:
    figures = []
    for diagram_id in ("agent-chain", "agent-map"):
        diagram = next((item for item in data["diagrams"] if item["id"] == diagram_id), None)
        if diagram:
            figures.append(_diagram_svg(diagram, data["layers"]["layers"]))
    if not figures:
        return '<section class="view" id="view-agent"></section>'
    return (
        '<section class="view" id="view-agent">'
        '<div class="panel"><h3 class="panel__title">AGENT 功能业务逻辑</h3>'
        '<p class="muted">两张图同一拓扑：第一张是业务口径（模块与流转），第二张是同一套关系的代码落点，'
        "标题一一对应，副标换成真实表与函数，便于逐格对照。</p>"
        f"{''.join(figures)}"
        f"{_legend()}"
        "</div>"
        '<div class="notes">'
        '<div class="note"><b>预设与实现的唯一分叉</b><p>预设里用例管理接工作流；代码里用例管理不依赖工作流，'
        "是提交任务时由 task_list 编译成里程碑 YAML 注入，图二该条边因此改指任务清单。</p></div>"
        '<div class="note"><b>运营模块的边界</b><p>业务上 Agent 配置与模型配置属运营模块；代码里这两张表在 '
        "ai_assistant 内，由运营角色经 api.create_role / create_model_config 写入，助手只引用 role_id。</p></div>"
        '<div class="note"><b>平台助手模块的两条产品线</b><p>AI 助手是单一智能体、面向对话；工作流是多智能体编排、'
        "面向长任务。工作流绑名片时要求名片已发布，二者是引用关系而非包含关系。</p></div>"
        "</div>"
        "</section>"
    )


def _chain_view(data) -> str:
    chain = next((item for item in data["diagrams"] if item["id"] == "assistant-chain"), None)
    if not chain:
        return '<section class="view" id="view-chain"></section>'
    return (
        '<section class="view" id="view-chain">'
        '<div class="panel"><h3 class="panel__title">建卡 → 发布 → 两条运行路径</h3>'
        f"{_diagram_svg(chain, data['layers']['layers'])}"
        f"{_legend()}"
        "</div>"
        '<div class="notes">'
        '<div class="note"><b>建卡只写一行</b><p>ai_assistants 记录编号、名称、头像、笔色、role_id 与工具勾选；role_id 是字符串引用，不是外键。</p></div>'
        '<div class="note"><b>发布才冻快照</b><p>publish 把提示词、工具与模型元数据写进 ai_assistant_releases；对话在首次发送时冻结。</p></div>'
        '<div class="note"><b>两条运行路径</b><p>对话：冻 snapshot → 后台线程 + 事件循环；任务：记 release_version → run_bound_sop。两者都写 HTML 报告与用量。</p></div>'
        "</div>"
        "</section>"
    )


def _modules_view(data) -> str:
    return (
        '<section class="view" id="view-modules">'
        '<div class="panel"><h3 class="panel__title">模块台账</h3>'
        '<p class="muted">职责是人工声明；规模、表、端点由代码实测注入。'
        "「用例引用」= tests/ 下正文提到该模块的用例文件数，不是覆盖率。</p>"
        '<input class="filter" id="module-filter" type="search" '
        'placeholder="按模块名 / 职责 / 路径过滤" aria-label="过滤模块" />'
        f"{_module_table(data)}</div>"
        "</section>"
    )


def _css() -> str:
    return """
:root {
  --color-white: #f7f3e8;
  --color-lime-94: #f3efe2;
  --color-orange-76: #d8d2c4;
  --color-indigo-13: #1e1e24;
  --color-indigo-76: #a78bfa;
  --color-yellow-70: #fcdc6b;
  --color-yellow-63: #f7c948;
  --color-green-61: #6bcb77;
  --color-green-87: #c8f5d0;
  --color-green-33: #2d7a31;
  --color-teal-49: #4ecdc4;
  --color-cyan-74: #89cff0;
  --color-red-83: #ffb5a7;
  --color-red-69: #f56b6a;
  --color-red-95: #ffe9e8;
  --color-red-46: #b23838;
  --color-purple-73: #e879f9;
  --color-ink-47: #7c6f83;
  --color-ink-57: #96918c;
  --color-ink-79: #c9cacc;
  --color-ink-34: #5d5950;
  --ink: var(--color-indigo-13);
  --paper: var(--color-lime-94);
  --app-bg-card: var(--color-white);
  --app-bg-subtle: var(--color-lime-94);
  --app-highlight: var(--color-yellow-70);
  --app-text-secondary: var(--color-ink-57);
  --app-stat-text: var(--color-ink-34);
  --c-dashboard: var(--color-yellow-63);
  --c-device: var(--color-green-61);
  --c-element: var(--color-indigo-76);
  --c-case: var(--color-teal-49);
  --c-runner: var(--color-red-83);
  --c-report: var(--color-ink-47);
  --c-ai: var(--color-purple-73);
  --c-workflow: var(--color-cyan-74);
  --app-status-success-bg: var(--color-green-87);
  --app-status-success-text: var(--color-green-33);
  --app-status-danger-bg: var(--color-red-95);
  --app-status-danger-text: var(--color-red-46);
  --app-marker-red: var(--color-red-69);
  --app-font: "HarmonyOS Sans SC", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui,
    sans-serif;
  --app-font-mono: "Consolas", "Cascadia Mono", ui-monospace, monospace;
  --app-size-xs: 12px;
  --app-size-sm: 14px;
  --app-size-md: 16px;
  --app-size-lg: 20px;
  --app-size-xl: 24px;
  --app-size-2xl: 32px;
  --app-size-3xl: 48px;
  --app-space-xs: 4px;
  --app-space-sm: 8px;
  --app-space-md: 16px;
  --app-space-lg: 24px;
  --app-space-xl: 32px;
  --app-space-2xl: 48px;
  --app-radius-sm: 4px 8px;
  --app-radius-md: 6px 10px;
  --app-radius-lg: 8px 14px;
  --app-radius-pill: 4px 10px 6px 8px;
  --app-shadow-sm: 2px 2px 0 rgba(0,0,0,.04);
  --app-shadow-md: 2px 3px 0 rgba(0,0,0,.05);
  --app-shadow-lg: 3px 4px 0 rgba(0,0,0,.06);
  --app-duration-fast: .12s;
  --app-duration: .15s;
  --app-duration-slow: .25s;
  --app-ease: cubic-bezier(.25,.1,.25,1);
  --side-w: 248px;
}

* { box-sizing: border-box; }

body {
  margin: 0;
  font-family: var(--app-font);
  font-size: var(--app-size-md);
  color: var(--ink);
  background: var(--paper);
  -webkit-font-smoothing: antialiased;
}

.shell { display: flex; min-height: 100vh; }

.sidebar {
  width: var(--side-w);
  flex-shrink: 0;
  height: 100vh;
  position: sticky;
  top: 0;
  background: var(--paper);
  border-right: 2.5px solid var(--ink);
  display: flex;
  flex-direction: column;
  padding: var(--app-space-lg) var(--app-space-md);
  gap: var(--app-space-lg);
}

.brand { display: flex; align-items: center; gap: var(--app-space-sm); }
.brand__mark {
  width: 28px; height: 28px; border: 2.5px solid var(--ink);
  border-radius: var(--app-radius-sm); background: var(--c-dashboard);
  box-shadow: 3px 3px 0 0 var(--ink); flex-shrink: 0;
}
.brand b { display: block; font-size: var(--app-size-md); letter-spacing: .02em; }
.brand small { display: block; font-size: var(--app-size-sm); color: var(--app-text-secondary); }

.nav { display: flex; flex-direction: column; gap: var(--app-space-xs); }
.nav__item {
  display: flex; align-items: center; justify-content: space-between;
  gap: var(--app-space-sm);
  padding: 10px 12px;
  border: 1px solid transparent;
  border-radius: var(--app-radius-sm);
  background: none;
  font: 700 var(--app-size-md)/1.2 var(--app-font);
  color: var(--ink);
  cursor: pointer;
  text-align: left;
  transition: background var(--app-duration-fast) var(--app-ease),
              border-color var(--app-duration-fast) var(--app-ease);
}
.nav__item:hover { background: color-mix(in srgb, var(--ink) 6%, transparent); }
.nav__item.is-active {
  background: var(--app-bg-card);
  border-color: var(--ink);
  box-shadow: 3px 3px 0 0 var(--ink);
}
.nav__item span:first-child { display: flex; align-items: center; gap: var(--app-space-sm); }
.nav__dot { width: 8px; height: 8px; border-radius: 50%; border: 1.5px solid var(--ink); }
.nav__count { font: 700 var(--app-size-sm)/1 var(--app-font-mono); color: var(--app-text-secondary); }

.sidebar__foot {
  margin-top: auto;
  font-size: var(--app-size-sm);
  color: var(--app-text-secondary);
  line-height: 1.7;
  border-top: 1px solid color-mix(in srgb, var(--ink) 10%, transparent);
  padding-top: var(--app-space-md);
}
.sidebar__foot code { font-family: var(--app-font-mono); color: var(--ink); }

.main { flex: 1 1 auto; min-width: 0; display: flex; flex-direction: column; position: relative; }
.main__doodles { position: absolute; inset: 0; overflow: hidden; pointer-events: none; z-index: 0; opacity: .5; }
.main__body { position: relative; z-index: 1; flex: 1 1 0; min-height: 0; overflow-y: auto; }

.topbar {
  position: sticky; top: 0; z-index: 10;
  min-height: 88px;
  padding: var(--app-space-sm) var(--app-space-lg);
  background: var(--paper);
  border-bottom: 2.5px solid var(--ink);
  display: flex; align-items: center; justify-content: space-between; gap: var(--app-space-md);
}
.topbar h1 { margin: 0; font-size: var(--app-size-xl); letter-spacing: .01em; }
.topbar p { margin: 4px 0 0; font-size: var(--app-size-sm); color: var(--app-text-secondary); }
.chips { display: flex; flex-wrap: wrap; gap: var(--app-space-sm); justify-content: flex-end; }
.chip {
  font: 700 var(--app-size-sm)/1 var(--app-font-mono);
  padding: 6px 10px;
  border: 1px solid color-mix(in srgb, var(--ink) 22%, transparent);
  border-radius: var(--app-radius-pill);
  background: var(--app-bg-card);
}
.chip b { color: var(--ink); }

.doc-body { padding: var(--app-space-lg) var(--app-space-xl) var(--app-space-2xl); max-width: 1360px; }
.view { display: none; flex-direction: column; gap: var(--app-space-lg); }
.view.is-active { display: flex; }

.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(168px, 1fr)); gap: var(--app-space-md); }
.kpi {
  background: var(--app-bg-card);
  border: 2.5px solid var(--kpi-accent);
  border-radius: 2px;
  padding: var(--app-space-md);
  box-shadow: 4px 4px 0 0 var(--kpi-accent);
  text-align: center;
}
.kpi--present { --kpi-accent: var(--c-workflow); }
.kpi--channel { --kpi-accent: var(--c-case); }
.kpi--engine { --kpi-accent: var(--c-device); }
.kpi--external { --kpi-accent: var(--c-report); }
.kpi__value { font-size: var(--app-size-2xl); font-weight: 800; line-height: 1.1; }
.kpi__label { margin-top: 4px; font-size: var(--app-size-sm); font-weight: 700; }
.kpi__note { margin-top: 4px; font-size: var(--app-size-sm); color: var(--app-text-secondary); }

.panel {
  background: var(--app-bg-card);
  border: 1px solid color-mix(in srgb, var(--ink) 10%, transparent);
  border-radius: var(--app-radius-md);
  padding: var(--app-space-lg);
}
.panel__title {
  margin: 0 0 var(--app-space-md);
  font-size: var(--app-size-lg);
  letter-spacing: .01em;
}
.muted { margin: 0 0 var(--app-space-md); font-size: var(--app-size-sm); color: var(--app-text-secondary); line-height: 1.7; }

.lcards { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: var(--app-space-md); }
.lcard {
  background: var(--app-bg-card);
  border: 1px solid color-mix(in srgb, var(--ink) 12%, transparent);
  border-radius: 2px;
  padding: var(--app-space-md);
  box-shadow: 4px 4px 0 0 var(--lc);
  transform: rotate(var(--tilt, 0deg));
  transition: transform var(--app-duration) var(--app-ease),
              box-shadow var(--app-duration) var(--app-ease);
}
.lcard:hover { transform: rotate(0deg) translate(-1px, -1px); box-shadow: 5px 5px 0 0 var(--lc); }
.lcard--present { --lc: var(--c-workflow); }
.lcard--channel { --lc: var(--c-case); }
.lcard--engine { --lc: var(--c-device); }
.lcard--external { --lc: var(--c-report); }
.lcard__head { display: flex; align-items: baseline; justify-content: space-between; gap: var(--app-space-sm); }
.lcard__name { font-size: var(--app-size-md); font-weight: 800; }
.lcard__count { font-size: var(--app-size-sm); color: var(--app-text-secondary); }
.lcard__path { margin-top: 6px; font-family: var(--app-font-mono); font-size: var(--app-size-sm); }
.lcard__rule { margin-top: var(--app-space-sm); font-size: var(--app-size-md); line-height: 1.6; }
.lcard__kinds { margin-top: var(--app-space-sm); font-size: var(--app-size-sm); color: var(--app-text-secondary); }

.gates { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: var(--app-space-sm); }
.gate {
  display: flex; flex-direction: column; gap: 2px;
  padding: 12px var(--app-space-md);
  border-radius: var(--app-radius-sm);
  border: 1px solid color-mix(in srgb, var(--ink) 12%, transparent);
}
.gate--ok { background: var(--app-status-success-bg); }
.gate--bad { background: var(--app-status-danger-bg); }
.gate__value { font: 800 var(--app-size-lg)/1.1 var(--app-font-mono); }
.gate__label { font-size: var(--app-size-sm); }

.banner { border-radius: var(--app-radius-md); padding: var(--app-space-md); }
.banner--ok { background: var(--app-status-success-bg); border: 1px solid var(--color-green-61); }
.banner--bad { background: var(--app-status-danger-bg); border: 1px solid var(--c-runner); }
.banner b { display: block; font-size: var(--app-size-lg); margin-bottom: 6px; }
.banner span { font-size: var(--app-size-sm); }
.issue { margin-top: var(--app-space-sm); font-size: var(--app-size-sm); }
.issue ul { margin: 6px 0 0; padding-left: var(--app-space-lg); }

.figure { margin: 0; }
.diagram { width: 100%; height: auto; display: block; font-family: var(--app-font); }
.diagram .nd__box { stroke: color-mix(in srgb, var(--ink) 26%, transparent); stroke-width: 1.5; }
.diagram .nd__shadow { fill: var(--ink); opacity: .10; }
.diagram .nd__bar { stroke: none; }
.diagram .nd__title { font-size: 16px; font-weight: 800; fill: var(--ink); }
.diagram .nd__sub { font-size: 14px; fill: var(--app-stat-text); }
.diagram .nd__quant { font-size: 14px; fill: var(--app-stat-text); font-family: var(--app-font-mono); }
.diagram .layer__name { font-size: 14px; font-weight: 700; fill: var(--app-text-secondary); }
.diagram .layer__rule { stroke: color-mix(in srgb, var(--ink) 16%, transparent); stroke-width: 1; }
.diagram .boundary {
  fill: none;
  stroke: color-mix(in srgb, var(--ink) 42%, transparent);
  stroke-width: 1.5;
  stroke-dasharray: 8 4;
}
.diagram .boundary__label {
  font-size: 14px; font-family: var(--app-font-mono);
  fill: var(--app-text-secondary);
  stroke: var(--app-bg-card); stroke-width: 4; paint-order: stroke;
}
.diagram .edge {
  fill: none;
  stroke: var(--c-element);
  stroke-width: 2;
  stroke-dasharray: 6 5;
}
.diagram .edge--http { stroke: var(--c-runner); stroke-width: 2.2; }
.diagram .edge--strong { stroke: var(--ink); stroke-width: 2.4; stroke-dasharray: none; }
.diagram .edge__label {
  font-size: 14px; font-family: var(--app-font-mono);
  fill: var(--app-stat-text);
  stroke: var(--app-bg-card); stroke-width: 4; paint-order: stroke;
}
.figure__cap { margin-top: var(--app-space-sm); font-size: var(--app-size-sm); color: var(--app-text-secondary); }

.legend { display: flex; flex-wrap: wrap; gap: var(--app-space-md); margin-top: var(--app-space-sm); font-size: var(--app-size-sm); color: var(--app-text-secondary); }
.legend__item { display: inline-flex; align-items: center; gap: 6px; }
.line { display: inline-block; width: 22px; height: 0; border-top: 2px dashed var(--c-element); }
.line--strong { border-top: 2.5px solid var(--ink); }
.line--dep { border-top: 2px dashed var(--c-element); }
.line--http { border-top: 2.2px dashed var(--c-runner); }
.box { display: inline-block; width: 12px; height: 12px; border: 1.5px solid var(--ink); border-radius: 2px; }
.box--present { background: var(--c-workflow); }
.box--channel { background: var(--c-case); }
.box--engine { background: var(--c-device); }
.box--external { background: var(--c-report); }

.sheet { width: 100%; border-collapse: collapse; font-size: var(--app-size-md); }
.sheet th {
  text-align: left;
  font-size: var(--app-size-sm);
  font-weight: 700;
  letter-spacing: .04em;
  padding: var(--app-space-sm);
  background: var(--app-bg-subtle);
  border-bottom: 2px solid var(--ink);
  white-space: nowrap;
}
.sheet td { padding: 10px var(--app-space-sm); border-bottom: 1px solid color-mix(in srgb, var(--ink) 8%, transparent); vertical-align: top; }
.sheet tbody tr:hover { background: var(--paper); }
.sheet--compact td { padding: 8px var(--app-space-sm); }
.cell--wide { min-width: 300px; line-height: 1.6; }
.cell--num { font-family: var(--app-font-mono); font-size: var(--app-size-sm); white-space: nowrap; }
.cell__path { margin-top: 4px; font-family: var(--app-font-mono); font-size: var(--app-size-sm); color: var(--app-text-secondary); }
.path { font-family: var(--app-font-mono); font-size: var(--app-size-sm); color: var(--app-stat-text); word-break: break-all; }
code { font-family: var(--app-font-mono); font-size: var(--app-size-sm); }

.tag { display: inline-block; padding: 2px 8px; border-radius: var(--app-radius-pill); font-size: var(--app-size-sm); font-weight: 700; border: 1px solid color-mix(in srgb, var(--ink) 20%, transparent); white-space: nowrap; }
.tag--present { background: color-mix(in srgb, var(--c-workflow) 22%, var(--app-bg-card)); }
.tag--channel { background: color-mix(in srgb, var(--c-case) 22%, var(--app-bg-card)); }
.tag--engine { background: color-mix(in srgb, var(--c-device) 22%, var(--app-bg-card)); }

.dot { font-size: var(--app-size-sm); font-weight: 700; white-space: nowrap; }
.dot--ok { color: var(--app-status-success-text); }
.dot--bad { color: var(--app-status-danger-text); }

.filter {
  width: 100%;
  margin-bottom: var(--app-space-md);
  padding: 10px var(--app-space-md);
  border: 2px solid var(--ink);
  border-radius: var(--app-radius-sm);
  background: var(--app-bg-card);
  font: var(--app-size-md)/1.4 var(--app-font);
  color: var(--ink);
}
.filter:focus { outline: none; border-color: var(--c-dashboard); box-shadow: 0 0 0 3px color-mix(in srgb, var(--c-dashboard) 25%, transparent); }

.mtx { overflow-x: auto; }
.mtx__table { border-collapse: collapse; font-family: var(--app-font-mono); font-size: var(--app-size-sm); }
.mtx__table th { padding: 4px; font-weight: 700; }
.mtx__corner { text-align: left; font-family: var(--app-font); color: var(--app-text-secondary); }
.mtx__col { height: 112px; width: 34px; vertical-align: bottom; }
.mtx__col span { display: block; writing-mode: vertical-rl; transform: rotate(180deg); white-space: nowrap; color: var(--app-stat-text); }
.mtx__row { text-align: right; padding-right: 8px; white-space: nowrap; color: var(--ink); }
.mtx__cell { width: 34px; height: 28px; text-align: center; border: 1px solid color-mix(in srgb, var(--ink) 8%, transparent); }
.mtx__cell--zero { background: transparent; }
.mtx__cell--low { background: color-mix(in srgb, var(--c-case) 30%, var(--app-bg-card)); }
.mtx__cell--high { background: color-mix(in srgb, var(--c-case) 62%, var(--app-bg-card)); }

.samples { margin: 0; padding-left: var(--app-space-md); }
.samples li { font-size: var(--app-size-sm); }

.notes { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: var(--app-space-md); }
.note { background: var(--paper); border: 1px solid color-mix(in srgb, var(--ink) 14%, transparent); border-radius: var(--app-radius-md); padding: var(--app-space-md); }
.note b { display: block; font-size: var(--app-size-md); margin-bottom: 6px; }
.note p { margin: 0; font-size: var(--app-size-md); line-height: 1.7; color: var(--app-stat-text); }

.links { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: var(--app-space-sm); }
.links li { display: flex; flex-wrap: wrap; align-items: baseline; gap: var(--app-space-sm); }
.links a { font-family: var(--app-font-mono); font-size: var(--app-size-md); color: var(--ink); text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 3px; }
.links a:hover { background: var(--app-highlight); }
.links span { font-size: var(--app-size-sm); color: var(--app-text-secondary); }

.code { margin: 0 0 var(--app-space-sm); padding: var(--app-space-md); background: var(--app-bg-subtle); border: 1px solid color-mix(in srgb, var(--ink) 10%, transparent); border-radius: var(--app-radius-sm); font-family: var(--app-font-mono); font-size: var(--app-size-sm); line-height: 1.8; overflow-x: auto; }

@media (prefers-reduced-motion: reduce) {
  .lcard, .lcard:hover, .nav__item { transition: none; transform: none; }
}

@media (max-width: 980px) {
  .shell { flex-direction: column; }
  .sidebar { width: 100%; height: auto; position: static; border-right: none; border-bottom: 2.5px solid var(--ink); }
  .nav { flex-direction: row; flex-wrap: wrap; }
  .main__body { overflow-y: visible; }
  .doc-body { padding: var(--app-space-md); }
}
"""


def _js() -> str:
    return """
(function () {
  var nav = document.querySelectorAll('.nav__item');
  var views = document.querySelectorAll('.view');
  function activate(id) {
    views.forEach(function (view) { view.classList.toggle('is-active', view.id === id); });
    nav.forEach(function (item) { item.classList.toggle('is-active', item.dataset.target === id); });
    var body = document.querySelector('.main__body');
    if (body) { body.scrollTop = 0; }
  }
  nav.forEach(function (item) {
    item.addEventListener('click', function () { activate(item.dataset.target); });
  });
  var filter = document.getElementById('module-filter');
  if (filter) {
    filter.addEventListener('input', function () {
      var needle = filter.value.trim().toLowerCase();
      var rows = document.querySelectorAll('#module-table tbody tr');
      rows.forEach(function (row) {
        var hay = (row.dataset.search || '').toLowerCase();
        row.style.display = !needle || hay.indexOf(needle) >= 0 ? '' : 'none';
      });
    });
  }
  document.querySelectorAll('.nd').forEach(function (node) {
    node.addEventListener('click', function () {
      var active = node.classList.contains('is-picked');
      document.querySelectorAll('.nd.is-picked').forEach(function (other) { other.classList.remove('is-picked'); });
      if (!active) { node.classList.add('is-picked'); }
    });
  });
})();
"""


def render(data) -> str:
    agent_count = len(
        [item for item in data["diagrams"] if item["id"] in ("agent-chain", "agent-map")]
    )
    chain_count = len([item for item in data["diagrams"] if item["id"] == "assistant-chain"])
    nav_items = [
        ("view-overview", "总览", "", "var(--c-dashboard)"),
        ("view-layers", "分层与依赖", len(data["edges"]), "var(--c-workflow)"),
        ("view-agent", "AGENT功能业务逻辑", agent_count, "var(--c-ai)"),
        ("view-chain", "数据链路", chain_count, "var(--c-ai)"),
        ("view-modules", "模块台账", len(data["modules"]), "var(--c-case)"),
        ("view-gates", "体检与债", data["gates"]["size"]["count"], "var(--c-runner)"),
        ("view-deep", "深读与导出", "", "var(--c-report)"),
    ]
    nav = "".join(
        f'<button class="nav__item{" is-active" if index == 0 else ""}" '
        f'data-target="{target}" type="button">'
        f'<span><i class="nav__dot" style="background:{dot}"></i>{label}</span>'
        f'<span class="nav__count">{count}</span>'
        "</button>"
        for index, (target, label, count, dot) in enumerate(nav_items)
    )

    doodles = (
        '<svg viewBox="0 0 600 600" width="100%" height="100%" aria-hidden="true">'
        '<path d="M40 90 L120 70 L100 140" fill="none" stroke="#1e1e24" stroke-opacity=".10" stroke-width="2"/>'
        '<circle cx="520" cy="120" r="26" fill="none" stroke="#1e1e24" stroke-opacity=".08" stroke-width="2"/>'
        '<path d="M470 430 q40 -30 80 0" fill="none" stroke="#1e1e24" stroke-opacity=".09" stroke-width="2"/>'
        '<path d="M60 520 L60 470 L110 470" fill="none" stroke="#1e1e24" stroke-opacity=".08" stroke-width="2"/>'
        "</svg>"
    )

    totals = data["totals"]
    return (
        "<!doctype html>\n"
        '<html lang="zh-CN">\n<head>\n<meta charset="utf-8" />\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1" />\n'
        "<title>ARCH-Hub · 平台架构总览</title>\n"
        "<!-- generated by utils/arch_hub.py — 请勿手动编辑，改 arch-model/ 后重跑 build -->\n"
        f"<style>{_css()}</style>\n</head>\n<body>\n"
        '<div class="shell">\n'
        '<aside class="sidebar">\n'
        '<div class="brand"><span class="brand__mark"></span>'
        "<div><b>ARCH-Hub</b><small>平台架构总览</small></div></div>\n"
        f'<nav class="nav">{nav}</nav>\n'
        '<div class="sidebar__foot">'
        f"snapshot <code>{_esc(data['git_rev'])}</code><br />"
        f"time {_esc(data['generated_at'])}<br />"
        f"modules {len(data['modules'])} · edges {len(data['edges'])}"
        "</div>\n</aside>\n"
        '<div class="main">\n'
        f'<div class="main__doodles">{doodles}</div>\n'
        '<div class="main__body">\n'
        '<header class="topbar"><div>'
        "<h1>平台架构总览</h1>"
        "<p>数字全部由代码实测注入；层与职责是人工声明。</p>"
        '</div><div class="chips">'
        f'<span class="chip">rev <b>{_esc(data["git_rev"])}</b></span>'
        f'<span class="chip">app <b>{totals["apps"]}</b></span>'
        f'<span class="chip">table <b>{totals["tables"]}</b></span>'
        f'<span class="chip">endpoint <b>{totals["endpoints"]}</b></span>'
        f'<span class="chip">module <b>{len(data["modules"])}</b></span>'
        "</div></header>\n"
        '<div class="doc-body">\n'
        f"{_overview(data)}\n"
        f"{_layers_view(data)}\n"
        f"{_agent_view(data)}\n"
        f"{_chain_view(data)}\n"
        f"{_modules_view(data)}\n"
        f"{_gates_view(data)}\n"
        f'<section class="view" id="view-deep">{_deep_links(data)}</section>\n'
        "</div>\n</div>\n</div>\n</div>\n"
        f"<script>{_js()}</script>\n"
        "</body>\n</html>\n"
    )
