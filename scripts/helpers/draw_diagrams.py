"""Helper: draw the two diagrams of the project as SVG.

* models/theoretical-model.svg      – mind map of the theoretical model (natural language)
* models/conceptual-model-graffoo.svg – the conceptual model in Graffoo notation
* models/er-model.svg               – the E/R model (Chen notation)

Usage:  py scripts/helpers/draw_diagrams.py
"""
import math
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "models"

FONT = "Segoe UI, Helvetica, Arial, sans-serif"
MONO = "Consolas, Menlo, monospace"


def text_width(s, size=11, mono=False):
    return len(s) * size * (0.6 if mono else 0.56)


# =====================================================================
# 1. Theoretical model: mind map
# =====================================================================
COLORS = {"people": "#9b2335", "concepts": "#1f6e73", "orgs": "#24406b", "places": "#3d6b4a",
          "events": "#6b3d73", "objects": "#b07512", "sources": "#6d625b", "legend": "#2a2320"}

# (title, color key, x, y, items); item = (name, relation, authority, indirect)
PANELS = [
    ("People", "people", 20, 20, [
        ("Latif Karimov", "the collection is named after him; author of the classification", "wd:Q4219598 · VIAF 39812506 · LC n84159852", "born in Shusha (1906), died in Baku (1991)"),
        ("Franz Janz", "Austrian architect of the new building (2014)", "wd:Q117751882", None),
    ]),
    ("Concepts", "concepts", 580, 20, [
        ("Azerbaijani carpet", "main subject of the museum", "wd:Q186413 · AAT 300244674", None),
        ("Karabakh group", "a group of Karimov's classification of carpets", "wd:Q5114646", "the classification is criticised by Mozaffari & Barry (2022)"),
        ("Azerbaijani carpet weaving", "the tradition the museum preserves", "wd:Q4203998", "UNESCO Intangible Cultural Heritage (2010)"),
    ]),
    ("Organisations", "orgs", 1140, 20, [
        ("Shusha Museum of History", "its 600 carpets were moved to Baku in 1992", "wd:Q12130612", None),
    ]),
    ("Places", "places", 20, 330, [
        ("Baku", "city of the museum", "wd:Q9248 · GeoNames 587081 · LC n79110308", None),
        ("Juma Mosque", "first seat of the museum (1967–1992)", "wd:Q4160569", "in the Old City, a UNESCO World Heritage Site"),
        ("Baku Museum Center", "second seat (1992–2014), former Lenin Museum", "wd:Q14942756", None),
        ("New building", "seat since 2014, shaped like a rolled carpet", "local entity", None),
        ("Shusha", "birthplace of Karimov; city of the Shusha museum", "wd:Q158903 · GeoNames 147105", None),
    ]),
    ("Events", "events", 1140, 330, [
        ("1967 · foundation", "the museum is founded in the Juma Mosque", "", None),
        ("1992 · relocation", "the collection moves to the Museum Center", "", None),
        ("1992 · carpets removed from Shusha", "600 carpets brought to Baku", "", "before the Battle of Shusha, wd:Q2621289"),
        ("2014 · opening of the new building", "26 August 2014", "", None),
    ]),
    ("Sources (not counted as entities)", "sources", 20, 650, [
        ("Wikipedia article", "rev. 1378031691 (2 Oct 2026); cites 55 sources", "en.wikipedia.org/wiki/Azerbaijan_Carpet_Museum", None),
        ("Mozaffari & Barry (2022)", "peer-reviewed study quoted in the article", "DOI 10.1080/13527258.2021.1993965", None),
    ]),
    ("Cultural objects", "objects", 580, 650, [
        ("The collection", "more than 10,000 items, named after Karimov", "local entity", None),
        ("Carpets of the Shusha museum", "about 600 carpets, now kept in Baku", "local entity", None),
        ("Ajdahali (Dragon) carpet", "Karabakh, late 17th c. – donated in 2013", "local entity", None),
        ("Lampa carpet", "woven in Shusha in the 1930s – exhibited in 2022", "local entity", None),
    ]),
]

PANEL_W = 520
CENTER = (840, 500)


def layout_items(x, y, items):
    """Return the SVG of the items of a panel and the y where the panel ends."""
    parts, cy = [], y + 62
    for name, rel, auth, indirect in items:
        parts.append(f'<circle cx="{x + 18}" cy="{cy - 5}" r="4" fill="COLOR"/>')
        parts.append(f'<text x="{x + 30}" y="{cy}" class="name">{escape(name)}</text>')
        parts.append(f'<text x="{x + 30}" y="{cy + 16}" class="rel">{escape(rel)}</text>')
        last = cy + 16
        if auth:
            fits = text_width(auth, 11, True) + text_width(name, 14) + 70 < PANEL_W
            if fits:
                parts.append(f'<text x="{x + PANEL_W - 14}" y="{cy}" class="auth" text-anchor="end">{escape(auth)}</text>')
            else:
                last += 15
                parts.append(f'<text x="{x + 30}" y="{last}" class="auth">{escape(auth)}</text>')
        if indirect:
            last += 17
            parts.append(f'<line x1="{x + 30}" y1="{last - 4}" x2="{x + 52}" y2="{last - 4}" stroke="#b0441b" stroke-width="1.6" stroke-dasharray="4 3"/>')
            parts.append(f'<text x="{x + 58}" y="{last}" class="ind">{escape(indirect)}</text>')
        cy = last + 24
    return parts, cy - 8


def draw_mindmap():
    W, H = 1680, 890
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">',
           "<style>.name{font-size:14px;font-weight:700;fill:#2a2320}.rel{font-size:12.5px;fill:#5b514b}"
           ".auth{font-size:11px;fill:#7a6e66;font-family:" + MONO + "}.ind{font-size:12px;fill:#b0441b;font-style:italic}"
           ".edge{font-size:13px;font-style:italic;fill:#2a2320}</style>",
           f'<rect width="{W}" height="{H}" fill="#faf6ef"/>']
    anchors = {}
    body = []
    for title, key, x, y, items in PANELS:
        color = COLORS[key]
        parts, end = layout_items(x, y, items)
        h = end - y
        anchors[key] = (x, y, PANEL_W, h)
        print(f"  panel {title!r}: y {y}–{end}")
        body.append(f'<rect x="{x}" y="{y}" width="{PANEL_W}" height="{h}" rx="12" fill="#fffdf9" stroke="{color}" stroke-width="2"/>')
        body.append(f'<path d="M{x} {y + 12} a12 12 0 0 1 12 -12 h{PANEL_W - 24} a12 12 0 0 1 12 12 v26 h-{PANEL_W} z" fill="{color}"/>')
        body.append(f'<text x="{x + 16}" y="{y + 26}" font-size="16" font-weight="700" fill="#fff">{escape(title)}</text>')
        body += [p.replace("COLOR", color) for p in parts]
    # connectors from the centre
    cx, cyc = CENTER
    links = [("people", "named after · designed by"), ("concepts", "is about"),
             ("orgs", "keeps the carpets of"), ("places", "located in"),
             ("events", "founded · moved"), ("sources", "is described by"), ("objects", "keeps")]
    edges, edge_labels = [], []
    for key, label in links:
        x, y, w, h = anchors[key]
        tx = min(max(cx, x), x + w)
        ty = min(max(cyc, y), y + h)
        if key == "concepts":
            tx, ty = x + w / 2, y + h
        if key == "objects":
            tx, ty = x + w / 2, y
        dx, dy = tx - cx, ty - cyc
        rx, ry = 210, 86
        t = 1 / math.sqrt((dx / rx) ** 2 + (dy / ry) ** 2)
        sx, sy = cx + dx * t, cyc + dy * t
        edges.append(f'<line x1="{sx:.0f}" y1="{sy:.0f}" x2="{tx:.0f}" y2="{ty:.0f}" stroke="{COLORS[key]}" stroke-width="3"/>')
        edges.append(f'<circle cx="{tx:.0f}" cy="{ty:.0f}" r="5" fill="{COLORS[key]}"/>')
        mx, my = (sx + tx) / 2, (sy + ty) / 2
        tw = text_width(label, 13) + 16
        edge_labels.append(f'<rect x="{mx - tw / 2:.0f}" y="{my - 12:.0f}" width="{tw:.0f}" height="22" rx="11" fill="#fff" stroke="{COLORS[key]}"/>')
        edge_labels.append(f'<text x="{mx:.0f}" y="{my + 4:.0f}" text-anchor="middle" class="edge">{escape(label)}</text>')
    centre = [f'<ellipse cx="{cx}" cy="{cyc}" rx="210" ry="86" fill="#9b2335" stroke="#c98a1b" stroke-width="5"/>',
              f'<text x="{cx}" y="{cyc - 18}" text-anchor="middle" font-size="22" font-weight="700" fill="#fff">Azerbaijan National</text>',
              f'<text x="{cx}" y="{cyc + 10}" text-anchor="middle" font-size="22" font-weight="700" fill="#fff">Carpet Museum</text>',
              f'<text x="{cx}" y="{cyc + 32}" text-anchor="middle" font-size="13" font-style="italic" fill="#fbefd6">Azərbaycan Milli Xalça Muzeyi · Baku · 1967</text>',
              f'<text x="{cx}" y="{cyc + 52}" text-anchor="middle" font-size="11" fill="#fbefd6" font-family="{MONO}">wd:Q1136822 · VIAF 299708668 · LC no2013050084</text>']
    # legend
    lx, ly = 1140, 650
    legend = [f'<rect x="{lx}" y="{ly}" width="{PANEL_W}" height="200" rx="12" fill="#fffdf9" stroke="#2a2320" stroke-dasharray="5 4"/>',
              f'<text x="{lx + 16}" y="{ly + 30}" font-size="16" font-weight="700" fill="#2a2320">Legend</text>',
              f'<line x1="{lx + 18}" y1="{ly + 56}" x2="{lx + 60}" y2="{ly + 56}" stroke="#9b2335" stroke-width="3"/>',
              f'<text x="{lx + 72}" y="{ly + 61}" class="rel">relation stated in the Wikipedia page</text>',
              f'<line x1="{lx + 18}" y1="{ly + 86}" x2="{lx + 60}" y2="{ly + 86}" stroke="#b0441b" stroke-width="1.6" stroke-dasharray="4 3"/>',
              f'<text x="{lx + 72}" y="{ly + 91}" class="ind">indirect relation (from other sources)</text>',
              f'<text x="{lx + 18}" y="{ly + 121}" class="auth">wd: VIAF LC AAT GeoNames</text>',
              f'<text x="{lx + 260}" y="{ly + 121}" class="rel">authority files used for reconciliation</text>',
              f'<text x="{lx + 18}" y="{ly + 151}" class="rel">“local entities” have no authority record:</text>',
              f'<text x="{lx + 18}" y="{ly + 169}" class="rel">they are identified only by the project URIs.</text>']
    out += edges + body + centre + edge_labels + legend + ["</svg>"]
    (OUT / "theoretical-model.svg").write_text("\n".join(out), encoding="utf-8")


# =====================================================================
# 2. Conceptual model: Graffoo
# =====================================================================
# node: id -> (label lines, cx, cy, kind) ; kind: class | datatype | external
NODES = {
    "lit_cho": (["rdfs:Literal"], 860, 70, "datatype"),
    "timespan": (["edm:TimeSpan"], 470, 200, "class"),
    "year": (["xsd:gYear"], 470, 70, "datatype"),
    "extvoc": (["external concept", "Getty AAT · Wikidata"], 1300, 70, "external"),
    "cho": (["edm:ProvidedCHO", "crm:E22_Human-Made_Object"], 860, 200, "class"),
    "concept": (["skos:Concept"], 1300, 200, "class"),
    "scheme": (["skos:ConceptScheme"], 1640, 200, "class"),
    "date_acq": (["xsd:gYear | rdfs:Literal"], 1730, 310, "datatype"),
    "coll": (["crm:E78_Curated_Holding"], 860, 420, "class"),
    "acq": (["crm:E8_Acquisition", "edm:Event"], 1640, 420, "class"),
    "formation": (["crm:E66_Formation", "edm:Event"], 300, 520, "class"),
    "museum": (["schema:Museum"], 860, 640, "class"),
    "agent": (["edm:Agent", "foaf:Person | foaf:Organization", "crm:E21_Person | crm:E74_Group"], 1260, 640, "class"),
    "lit_agent": (["rdfs:Literal | xsd:date"], 1790, 555, "datatype"),
    "move": (["crm:E9_Move", "edm:Event"], 300, 800, "class"),
    "ext": (["external entity", "Wikidata · VIAF · LC · GND · GeoNames"], 1672, 860, "external"),
    "place": (["edm:Place", "crm:E53_Place | schema:Place", "schema:City | schema:LandmarksOrHistoricalBuildings"], 860, 930, "class"),
    "dec": (["xsd:decimal"], 720, 1140, "datatype"),
    "page": (["fabio:WebPage", "fabio:Work | schema:WebPage", "(the Wikipedia article)"], 420, 1250, "class"),
    "expr": (["fabio:JournalArticle | fabio:Book", "fabio:WebPage | fabio:NewspaperArticle"], 1100, 1250, "class"),
    "cont": (["fabio:WebSite"], 1580, 1250, "class"),
    "lit_expr": (["rdfs:Literal | xsd:date | xsd:gYear"], 1100, 1390, "datatype"),
    "lit_concept": (["rdfs:Literal"], 1660, 70, "datatype"),
    "lit_coll": (["rdfs:Literal"], 560, 330, "datatype"),
    "lit_museum": (["rdfs:Literal"], 585, 672, "datatype"),
    "lit_event": (["xsd:gYear | xsd:date"], 100, 660, "datatype"),
    "lit_place": (["rdfs:Literal"], 1060, 1145, "datatype"),
    "lit_page": (["rdfs:Literal"], 100, 1250, "datatype"),
    "licence": (["external resource", "CC BY-SA 4.0"], 680, 1390, "external"),
    "ich": (["external resource", "UNESCO Intangible Heritage"], 1070, 70, "external"),
    "oldcity": (["external place", "Old City of Baku"], 330, 1000, "external"),
    "whs": (["external resource", "World Heritage Site"], 330, 1125, "external"),
}

# edges: (from, to, label, kind, control point(s) or loop name or None, label position t)
# kind: obj = object property, data = datatype property, sub = rdfs:subClassOf
EDGES = [
    ("concept", "extvoc", "skos:exactMatch", "obj", None, .5),
    ("concept", "scheme", "skos:inScheme\nskos:topConceptOf", "obj", None, .5),
    ("concept", "concept", "skos:broader\nskos:narrower", "obj", "loop-top", .5),
    ("scheme", "agent", "dcterms:creator", "obj", None, .5),
    ("scheme", "concept", "skos:hasTopConcept", "obj", (1500, 290), .5),
    ("concept", "lit_concept", "skos:prefLabel", "data", None, .75),
    ("concept", "ich", "wdt:P3259", "obj", None, .5),
    ("coll", "lit_coll", "dcterms:title\ndcterms:description", "data", None, .5),
    ("museum", "lit_museum", "skos:altLabel\ndcterms:description", "data", None, .5),
    ("formation", "lit_event", "dcterms:date", "data", None, .5),
    ("move", "lit_event", "dcterms:date", "data", None, .5),
    ("place", "oldcity", "schema:containedInPlace", "obj", None, .5),
    ("oldcity", "whs", "wdt:P1435", "obj", None, .5),
    ("place", "lit_place", "skos:prefLabel · skos:altLabel\nschema:address · schema:name", "data", None, .75),
    ("page", "lit_page", "dcterms:title\nschema:version\nschema:url", "data", None, .5),
    ("page", "licence", "dcterms:license", "obj", None, .5),
    ("expr", "museum", "dcterms:publisher\ndcterms:subject", "obj", (1350, 1165), .5),
    ("expr", "scheme", "cito:discusses", "obj", (1980, 1150, 1960, 420), .5),
    ("cho", "concept", "dcterms:type", "obj", None, .5),
    ("cho", "lit_cho", "dcterms:title · dcterms:created", "data", None, .5),
    ("cho", "timespan", "dcterms:temporal", "obj", None, .5),
    ("timespan", "year", "edm:begin · edm:end", "data", None, .5),
    ("cho", "coll", "crm:P46i_forms_part_of", "obj", None, .5),
    ("cho", "museum", "crm:P50_has_current_keeper", "obj", (1250, 420), .5),
    ("cho", "place", "schema:locationCreated", "obj", (600, 300, 600, 900), .5),
    ("acq", "cho", "crm:P24_transferred_title_of", "obj", None, .5),
    ("acq", "museum", "crm:P22_transferred_title_to", "obj", None, .56),
    ("acq", "date_acq", "dcterms:date · dcterms:description", "data", None, .5),
    ("museum", "coll", "crm:P109i_is_current_or_former_curator_of", "obj", None, .5),
    ("coll", "agent", "wdt:P138 (named after)", "obj", None, .3),
    ("museum", "agent", "", "sub", None, .5),
    ("museum", "place", "schema:location", "obj", None, .5),
    ("museum", "concept", "dcterms:subject", "obj", (1200, 480), .5),
    ("move", "coll", "crm:P25_moved", "obj", None, .2),
    ("move", "place", "crm:P26_moved_to · crm:P27_moved_from", "obj", None, .4),
    ("formation", "museum", "crm:P95_has_formed", "obj", None, .3),
    ("move", "agent", "crm:P14_carried_out_by", "obj", (1100, 760), .55),
    ("formation", "place", "crm:P7_took_place_at", "obj", None, .2),
    ("agent", "place", "schema:birthPlace · schema:deathPlace", "obj", None, .5),
    ("agent", "lit_agent", "foaf:name · foaf:gender\nschema:jobTitle\nschema:birthDate · schema:deathDate", "data", None, .5),
    ("agent", "ext", "owl:sameAs", "obj", None, .5),
    ("agent", "agent", "schema:affiliation", "obj", "loop-right", .5),
    ("place", "place", "schema:containedInPlace", "obj", "loop-below", .5),
    ("place", "dec", "geo:lat · geo:long", "data", None, .5),
    ("place", "ext", "owl:sameAs", "obj", None, .5),
    ("page", "expr", "cito:cites · cito:includesQuotationFrom", "obj", None, .5),
    ("page", "museum", "dcterms:subject · schema:mentions", "obj", None, .33),
    ("expr", "agent", "dcterms:creator", "obj", None, .5),
    ("expr", "cont", "frbr:partOf", "obj", None, .5),
    ("expr", "lit_expr", "dcterms:title · dcterms:issued · schema:url\nprism:doi · prism:isbn · prism:volume\nprism:issueIdentifier · prism:pageRange", "data", None, .5),
]

STYLE = {
    "class": dict(fill="#fff2a8", stroke="#2a2320", dash=""),
    "datatype": dict(fill="#c8ecc9", stroke="#2e7d32", dash=""),
    "external": dict(fill="#fffbe0", stroke="#2a2320", dash="6 4"),
}
EDGE_COLOR = {"obj": "#1f4e9c", "data": "#2e7d32", "sub": "#2a2320"}


def node_box(n):
    lines, cx, cy, kind = NODES[n]
    w = max(text_width(l, 13 if i == 0 else 11.5, False) for i, l in enumerate(lines)) + 30
    h = 26 + 17 * len(lines)
    return cx, cy, w, h


def border_point(n, tx, ty):
    cx, cy, w, h = node_box(n)
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    t = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
    return cx + dx * t, cy + dy * t


def label_size(label):
    rows = label.split("\n")
    return max(text_width(r, 11) for r in rows) + 14, 5 + 14 * len(rows)


def label_box(x, y, label, color):
    tw, th = label_size(label)
    return (f'<rect x="{x - tw / 2:.0f}" y="{y - th / 2:.0f}" width="{tw:.0f}" height="{th}" rx="4" fill="#fff" stroke="{color}" stroke-width="1.2"/>'
            + "".join(f'<text x="{x:.0f}" y="{y - th / 2 + 13.5 + 14 * i:.0f}" text-anchor="middle" font-size="11" fill="{color}" font-weight="600">{escape(l)}</text>'
                      for i, l in enumerate(label.split("\n"))))


def check_overlaps(boxes):
    """Warn about property labels that overlap each other or a node."""
    rects = [(f"label {l!r}", x - label_size(l)[0] / 2, y - label_size(l)[1] / 2, *label_size(l)) for l, x, y in boxes]
    rects += [(f"node {n}", cx - w / 2, cy - h / 2, w, h) for n in NODES for cx, cy, w, h in [node_box(n)]]
    for i, (na, xa, ya, wa, ha) in enumerate(rects):
        for nb, xb, yb, wb, hb in rects[i + 1:]:
            if na.startswith("node") and nb.startswith("node"):
                continue
            if xa < xb + wb and xb < xa + wa and ya < yb + hb and yb < ya + ha:
                print(f"  overlap: {na} / {nb}")


def draw_graffoo():
    W, H = 1960, 1540
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">',
           "<defs>"]
    for k, c in EDGE_COLOR.items():
        if k == "sub":
            out.append(f'<marker id="m-{k}" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="14" markerHeight="14" orient="auto-start-reverse">'
                       f'<path d="M0 0 L12 6 L0 12 z" fill="#fff" stroke="{c}" stroke-width="1.3"/></marker>')
        else:
            out.append(f'<marker id="m-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">'
                       f'<path d="M0 0 L10 5 L0 10 z" fill="{c}"/></marker>')
    out.append("</defs>")
    out.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    edges, labels, boxes = [], [], []
    for a, b, label, kind, ctrl, t in EDGES:
        color = EDGE_COLOR[kind]
        dash = ""
        width = 2 if kind == "sub" else 1.6
        if isinstance(ctrl, str):  # self loop
            cx, cy, w, h = node_box(a)
            if ctrl == "loop-top":
                x0, y0 = cx + w / 2 - 30, cy - h / 2
                d = f"M{x0:.0f} {y0:.0f} C{x0:.0f} {y0 - 70:.0f} {x0 + 80:.0f} {y0 - 50:.0f} {x0 + 40:.0f} {y0:.0f}"
                lx, ly = x0 + 85, y0 - 48
            elif ctrl == "loop-right":
                x0, y0 = cx + w / 2, cy - 14
                d = f"M{x0:.0f} {y0:.0f} C{x0 + 100:.0f} {y0 - 60:.0f} {x0 + 100:.0f} {y0 + 88:.0f} {x0:.0f} {y0 + 28:.0f}"
                lx, ly = x0 + 125, y0 + 14
            else:  # loop-below
                x0, y0 = cx + 80, cy + h / 2
                d = f"M{x0:.0f} {y0:.0f} C{x0 + 30:.0f} {y0 + 80:.0f} {x0 + 150:.0f} {y0 + 60:.0f} {x0 + 120:.0f} {y0:.0f}"
                lx, ly = x0 + 95, y0 + 58
            edges.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" marker-end="url(#m-{kind})"/>')
            labels.append(label_box(lx, ly, label, color))
            boxes.append((label, lx, ly))
            continue
        if ctrl and len(ctrl) == 4:  # cubic with two control points
            c1, c2 = (ctrl[0], ctrl[1]), (ctrl[2], ctrl[3])
            sx, sy = border_point(a, *c1)
            ex, ey = border_point(b, *c2)
            d = f"M{sx:.0f} {sy:.0f} C{c1[0]} {c1[1]} {c2[0]} {c2[1]} {ex:.0f} {ey:.0f}"
            lx = (1 - t) ** 3 * sx + 3 * (1 - t) ** 2 * t * c1[0] + 3 * (1 - t) * t ** 2 * c2[0] + t ** 3 * ex
            ly = (1 - t) ** 3 * sy + 3 * (1 - t) ** 2 * t * c1[1] + 3 * (1 - t) * t ** 2 * c2[1] + t ** 3 * ey
        elif ctrl:  # quadratic
            sx, sy = border_point(a, *ctrl)
            ex, ey = border_point(b, *ctrl)
            d = f"M{sx:.0f} {sy:.0f} Q{ctrl[0]} {ctrl[1]} {ex:.0f} {ey:.0f}"
            lx, ly = .25 * sx + .5 * ctrl[0] + .25 * ex, .25 * sy + .5 * ctrl[1] + .25 * ey
        else:
            bx, by = NODES[b][1], NODES[b][2]
            ax, ay = NODES[a][1], NODES[a][2]
            sx, sy = border_point(a, bx, by)
            ex, ey = border_point(b, ax, ay)
            d = f"M{sx:.0f} {sy:.0f} L{ex:.0f} {ey:.0f}"
            lx, ly = sx + (ex - sx) * t, sy + (ey - sy) * t
        edges.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{dash} marker-end="url(#m-{kind})"/>')
        if label:
            labels.append(label_box(lx, ly, label, color))
            boxes.append((label, lx, ly))
    check_overlaps(boxes)
    nodes = []
    for n, (lines, cx, cy, kind) in NODES.items():
        _, _, w, h = node_box(n)
        st = STYLE[kind]
        rx = 14 if kind == "datatype" else 3
        dash = f' stroke-dasharray="{st["dash"]}"' if st["dash"] else ""
        nodes.append(f'<rect x="{cx - w / 2:.0f}" y="{cy - h / 2:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{rx}" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="1.6"{dash}/>')
        y0 = cy - h / 2 + 13 + 13
        for i, l in enumerate(lines):
            size, weight = (13, 700) if i == 0 else (11.5, 400)
            nodes.append(f'<text x="{cx}" y="{y0 + i * 17:.0f}" text-anchor="middle" font-size="{size}" font-weight="{weight}" fill="#2a2320">{escape(l)}</text>')
    legend_x, legend_y = 20, 1330
    legend = [f'<rect x="{legend_x}" y="{legend_y}" width="400" height="125" rx="6" fill="#fafafa" stroke="#ccc"/>',
              f'<text x="{legend_x + 14}" y="{legend_y + 22}" font-size="13" font-weight="700">Graffoo legend</text>',
              f'<rect x="{legend_x + 14}" y="{legend_y + 34}" width="34" height="18" fill="#fff2a8" stroke="#2a2320"/><text x="{legend_x + 56}" y="{legend_y + 48}" font-size="11.5">class</text>',
              f'<rect x="{legend_x + 120}" y="{legend_y + 34}" width="34" height="18" rx="9" fill="#c8ecc9" stroke="#2e7d32"/><text x="{legend_x + 162}" y="{legend_y + 48}" font-size="11.5">datatype</text>',
              f'<rect x="{legend_x + 240}" y="{legend_y + 34}" width="34" height="18" fill="#fffbe0" stroke="#2a2320" stroke-dasharray="5 3"/><text x="{legend_x + 282}" y="{legend_y + 48}" font-size="11.5">external resource</text>',
              f'<line x1="{legend_x + 14}" y1="{legend_y + 76}" x2="{legend_x + 60}" y2="{legend_y + 76}" stroke="#1f4e9c" stroke-width="1.6" marker-end="url(#m-obj)"/><text x="{legend_x + 70}" y="{legend_y + 80}" font-size="11.5">object property</text>',
              f'<line x1="{legend_x + 200}" y1="{legend_y + 76}" x2="{legend_x + 246}" y2="{legend_y + 76}" stroke="#2e7d32" stroke-width="1.6" marker-end="url(#m-data)"/><text x="{legend_x + 256}" y="{legend_y + 80}" font-size="11.5">datatype property</text>',
              f'<line x1="{legend_x + 14}" y1="{legend_y + 104}" x2="{legend_x + 60}" y2="{legend_y + 104}" stroke="#2a2320" stroke-width="2" marker-end="url(#m-sub)"/><text x="{legend_x + 70}" y="{legend_y + 108}" font-size="11.5">rdfs:subClassOf</text>',
              f'<text x="{legend_x + 200}" y="{legend_y + 108}" font-size="11.5">“A | B” = the resource has both types</text>']
    title = [f'<text x="24" y="34" font-size="20" font-weight="700" fill="#9b2335">Conceptual model – Azerbaijan National Carpet Museum (Graffoo)</text>',
             f'<text x="24" y="56" font-size="12.5" fill="#555">Prefixes: crm = CIDOC-CRM 7.1 · edm = Europeana · schema = schema.org · foaf · dcterms · skos · fabio, cito = SPAR · prism · wdt = Wikidata properties (P138 named after, P3259 heritage register, P1435 heritage designation) · geo = WGS84. Every resource also has an rdfs:label.</text>']
    out += ['<g transform="translate(0 50)">'] + edges + nodes + labels + legend + ["</g>"] + title + ["</svg>"]
    (OUT / "conceptual-model-graffoo.svg").write_text("\n".join(out), encoding="utf-8")


# =====================================================================
# 3. E/R model (Chen notation: entities, relationships, cardinalities)
# =====================================================================
ER_W = 220
# name -> (centre x, top y, attributes); the first attribute is the primary key
ER_ENTITIES = {
    "PERSON": (230, 90, ["id", "name", "birth date", "death date", "occupation"]),
    "COLLECTION": (750, 90, ["id", "name", "description", "size"]),
    "OBJECT": (1270, 90, ["id", "title", "date of creation", "type", "description"]),
    "PLACE": (230, 420, ["id", "name", "type", "address", "coordinates"]),
    "MUSEUM": (750, 420, ["id", "name", "other names", "foundation date", "website"]),
    "CONCEPT": (1270, 420, ["id", "label", "concept scheme", "broader concept"]),
    "EVENT": (750, 760, ["id", "label", "type", "date"]),
    "SOURCE": (1270, 760, ["id", "title", "author", "date", "URL"]),
}
# (name, polyline points from A to B, card A, card B, diamond centre, relationship attribute)
ER_RELS = [
    ("named after", [(640, 150), (340, 150)], "N", "1", (490, 150), None),
    ("includes", [(860, 150), (1160, 150)], "1", "N", (1010, 150), None),
    ("keeps", [(750, 420), (750, 210)], "1", "N", (750, 315), None),
    ("born in", [(230, 230), (230, 420)], "N", "1", (230, 325), None),
    ("located in", [(640, 490), (340, 490)], "N", "1", (490, 490), None),
    ("has type", [(1270, 230), (1270, 420)], "N", "M", (1270, 325), None),
    ("is about", [(860, 490), (1160, 490)], "N", "M", (1010, 490), None),
    ("acquired by", [(1180, 230), (840, 420)], "N", "1", (1010, 325), "date"),
    ("made in", [(1380, 160), (1460, 160), (1460, 960), (230, 960), (230, 560)], "N", "1", (1460, 660), None),
    ("founds", [(750, 760), (750, 560)], "1", "1", (750, 660), None),
    ("moves", [(860, 800), (930, 800), (930, 190), (860, 190)], "N", "1", (930, 255), None),
    ("takes place at", [(640, 830), (330, 560)], "N", "M", (485, 695), None),
    ("describes", [(1160, 820), (840, 560)], "N", "M", (1000, 690), None),
]


def er_box(name):
    cx, top, attrs = ER_ENTITIES[name]
    return cx - ER_W / 2, top, ER_W, 34 + 20 * len(attrs) + 8


def draw_er():
    W, H = 1540, 990
    garnet, beige, ink = "#6e1a2c", "#e8d6b8", "#2b1a1d"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">',
           f'<rect width="{W}" height="{H}" fill="#fbf6ec"/>',
           f'<text x="24" y="40" font-size="20" font-weight="700" fill="{garnet}">E/R model – Azerbaijan National Carpet Museum</text>',
           '<text x="24" y="62" font-size="12.5" fill="#6e5a55">Chen notation: rectangles are entities, diamonds relationships; 1 / N / M are the cardinalities; PK = primary key</text>']
    lines, diamonds, cards = [], [], []
    for name, pts, ca, cb, (dx, dy), attr in ER_RELS:
        d = "M" + " L".join(f"{x} {y}" for x, y in pts)
        lines.append(f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="1.5"/>')
        hw = text_width(name, 12) / 2 + 22
        diamonds.append(f'<polygon points="{dx - hw},{dy} {dx},{dy - 22} {dx + hw},{dy} {dx},{dy + 22}" fill="{beige}" stroke="{garnet}" stroke-width="1.6"/>')
        diamonds.append(f'<text x="{dx}" y="{dy + 4}" text-anchor="middle" font-size="12" font-style="italic" fill="{ink}">{escape(name)}</text>')
        if attr:
            diamonds.append(f'<line x1="{dx}" y1="{dy + 22}" x2="{dx}" y2="{dy + 40}" stroke="{garnet}"/>')
            diamonds.append(f'<ellipse cx="{dx}" cy="{dy + 52}" rx="30" ry="12" fill="#fff" stroke="{garnet}"/>')
            diamonds.append(f'<text x="{dx}" y="{dy + 56}" text-anchor="middle" font-size="11" fill="{ink}">{attr}</text>')
        # cardinalities near both ends, beside the line
        for (x0, y0), (x1, y1), c in ((pts[0], pts[1], ca), (pts[-1], pts[-2], cb)):
            vx, vy = x1 - x0, y1 - y0
            n = math.hypot(vx, vy)
            px, py = x0 + vx / n * 18, y0 + vy / n * 18
            ox, oy = -vy / n * 11, vx / n * 11
            cards.append(f'<text x="{px + ox:.0f}" y="{py + oy + 5:.0f}" text-anchor="middle" font-size="14" font-weight="700" fill="{garnet}">{c}</text>')
    boxes = []
    for name, (cx, top, attrs) in ER_ENTITIES.items():
        x, y, w, h = er_box(name)
        boxes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#fff" stroke="{garnet}" stroke-width="1.8"/>')
        boxes.append(f'<path d="M{x} {y + 6} a6 6 0 0 1 6 -6 h{w - 12} a6 6 0 0 1 6 6 v28 h-{w} z" fill="{garnet}"/>')
        boxes.append(f'<text x="{cx}" y="{y + 22}" text-anchor="middle" font-size="14" font-weight="700" fill="#fff" letter-spacing=".05em">{name}</text>')
        for i, a in enumerate(attrs):
            ty = y + 54 + 20 * i
            if i == 0:
                boxes.append(f'<text x="{x + 14}" y="{ty}" font-size="12.5" font-weight="700" text-decoration="underline" fill="{ink}">{a}</text>')
                boxes.append(f'<text x="{x + w - 12}" y="{ty}" text-anchor="end" font-size="10.5" fill="#6e5a55" font-family="{MONO}">PK</text>')
            else:
                boxes.append(f'<text x="{x + 14}" y="{ty}" font-size="12.5" fill="{ink}">{a}</text>')
    out += lines + boxes + diamonds + cards + ["</svg>"]
    (OUT / "er-model.svg").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    draw_mindmap()
    draw_graffoo()
    draw_er()
    print("diagrams written to", OUT)
