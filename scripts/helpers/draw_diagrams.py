"""Helper: draw the two diagrams of the project as SVG.

* models/theoretical-model.svg      – mind map of the theoretical model (natural language)
* models/conceptual-model-graffoo.svg – the conceptual model in Graffoo notation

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
        ("Latif Karimov", "the collection is named after him; led the acquisitions", "wd:Q4219598 · VIAF 39812506 · LC n84159852", "born in Shusha (1906), died in Baku (1991)"),
        ("Franz Janz", "Austrian architect of the new building", "wd:Q117751882", None),
        ("Aziz Aliyev · Amina Malikova", "first director · current director", "local entities", None),
        ("Roya Taghiyeva and other scholars", "built the collection; Taghiyeva wrote a cited article", "local entities", None),
        ("Schiltz, Tahirov, Cattai, Bottini, Konukchu…", "collectors and donors of carpets (2013–2024)", "local entities", None),
        ("Heydar Aliyev · Ilham Aliyev", "state support (1967) · visit to the new building (2013)", "wd:Q157451 · wd:Q57371", None),
        ("Fuzûlî", "poet, subject of the UNESCO exhibition (1998)", "wd:Q178379 · VIAF 124239930", None),
        ("Ali Mozaffari · James Barry", "authors of the critical study of the museum", "wd:Q59150690", None),
    ]),
    ("Concepts & classification", "concepts", 580, 20, [
        ("Azerbaijani carpet", "main subject of the museum", "wd:Q186413 · AAT 300244674", None),
        ("Azerbaijani carpet weaving", "the tradition the museum preserves", "wd:Q4203998", "inscribed by UNESCO as Intangible Cultural Heritage (2010)"),
        ("Karimov's classification", "Karabakh · Shirvan · Guba · Gazakh · Baku groups", "wd:Q5114646 · wd:Q12849599", "criticised as a nationalist taxonomy (Mozaffari & Barry)"),
        ("Object types", "pile and flat-woven carpets, kilim, embroidery, metalwork, jewellery", "AAT 300185756 · 300186972 · 300053653 · LCSH", None),
        ("Periods", "from the Bronze Age to the 20th century", "wd:Q11761 · AAT 300019275", None),
    ]),
    ("Organisations", "orgs", 1140, 20, [
        ("UNESCO", "organised the exhibitions in Paris (1998, 1999)", "wd:Q7809 · VIAF 139500314", "lists carpet weaving (2010) and the Old City of Baku (2000)"),
        ("ICOM → CIDOC", "award for intangible heritage databases (2018)", "wd:Q653054 · VIAF 124987637", None),
        ("NEMO", "inclusive programmes presented to it", "wd:Q31086292", None),
        ("Heydar Aliyev Foundation", "donated carpets and an 18th-c. embroidery", "wd:Q2072588 · VIAF 153446884", None),
        ("Ministry of Culture", "gifts; co-organised the 2024 event", "wd:Q4294446 · VIAF 305129618", None),
        ("Academy of Sciences · Azerkhalcha", "supplied finds and carpets to the museum", "wd:Q129207 · wd:Q31292948", None),
        ("Sotheby's · Austria Auction Co.", "sold Qajar jewellery (2019) · a Shamakhi carpet (2017)", "wd:Q654762 · ULAN 500304344", None),
        ("Shusha Museum of History", "600 carpets moved to Baku in 1992", "wd:Q12130612", None),
    ]),
    ("Places", "places", 20, 470, [
        ("Baku", "city of the museum", "wd:Q9248 · GeoNames 587081 · LC n79110308", None),
        ("Icheri Sheher › Juma Mosque", "first seat of the museum (1967–1992)", "wd:Q344569 · wd:Q4160569", "the Old City is a UNESCO World Heritage Site"),
        ("Neftchiler Ave. › Museum Center", "second seat (1992–2014), former Lenin Museum", "wd:Q4381302 · wd:Q14942756", None),
        ("Baku Boulevard › new building", "seat since 2014, shaped like a rolled carpet", "wd:Q2665945", None),
        ("Shusha (Karabakh)", "origin of carpets; seat of the Shusha museum", "wd:Q158903 · GeoNames 147105", None),
        ("Shirvan · Guba · Gazakh · Shamakhi · Nakhchivan", "places of origin of the carpets", "wd:Q638064 · Q359822 · Q586758 · Q388224 · Q410112", None),
        ("Paris", "UNESCO exhibitions", "wd:Q90 · GeoNames 2988507", None),
    ]),
    ("Events", "events", 1140, 470, [
        ("1967 · foundation", "the museum is founded in the Juma Mosque", "first exhibition in 1972", None),
        ("1992 · relocation", "after the collapse of the USSR, to the Museum Center", "same year: carpets removed from Shusha", None),
        ("1998 · 1999 · UNESCO, Paris", "exhibitions on Fuzûlî and the Book of Dede Korkut", "Book of Dede Korkut: wd:Q903320", None),
        ("2014 · new building", "opening on 26 August 2014", "", None),
        ("2017 · 50th anniversary", "exhibition “New Pearls of the Collection”", "", None),
        ("2018 · awards", "CIDOC award · EMYA nomination", "EMYA: wd:Q1378151", None),
        ("2019 · National status", "decision of the Cabinet of Ministers; inclusive programmes", "Braille wd:Q79894", None),
        ("2013–2024 · acquisitions", "donations and purchases of carpets", "19 acquisition events", None),
        ("2024 · 10 years of the building", "“Contemporary Space for an Ancient Art”", "", None),
    ]),
    ("Sources", "sources", 20, 920, [
        ("Wikipedia article", "rev. 1378031691 (2 Oct 2026); cites 55 sources", "en.wikipedia.org/wiki/Azerbaijan_Carpet_Museum", None),
        ("Mozaffari & Barry (2022)", "International Journal of Heritage Studies 28(3) – quoted", "DOI 10.1080/13527258.2021.1993965 · wd:Q112054891", None),
        ("Museum catalogue (2017, 2022)", "Azerbaijan National Carpet Museum, Baku", "ISBN 978-9952-8349-3-2", None),
        ("Taghiyeva (2017)", "“Музей Ковра: Новое видение традиции”", "museumstudy.ru", None),
        ("News articles", "AzerNews, Azertag, CNN, Curbed…", "51 web sources", None),
    ]),
    ("Cultural objects", "objects", 580, 920, [
        ("The collection", "more than 10,000 items in seven collections", "", None),
        ("Ajdahali (Dragon) carpet", "Karabakh, late 17th c. – donated in 2013", "", None),
        ("Salyan Khilasi carpet", "Shirvan, 19th c. – donated in 2013", "", None),
        ("Baghchada Gullar carpet", "Karabakh group – donated in 2017", "azcarpetmuseum.az/en/single/993", None),
        ("Shamakhi carpet", "late 17th – early 18th c. – bought in 2017", "", None),
        ("Sor-sor carpet", "Shirvan, 1811 – donated in 2020", "", None),
        ("Lampa carpet", "woven in Shusha in the 1930s – 2022", "", None),
        ("Garagoyunlu kilim", "included in 2020", "wd:Q16415114 (type)", None),
        ("Carpet with heroes of the Constitutional Revolution", "depicts an event of Iranian history", "wd:Q1368440", None),
    ]),
]
PANEL_W = 520
CENTER = (840, 695)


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
    W, H = 1680, 1370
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
    links = [("people", "founded, directed, donated to"), ("concepts", "is about · classifies"),
             ("orgs", "collaborates with · receives from"), ("places", "located in"),
             ("events", "took part in"), ("sources", "is described by"), ("objects", "keeps")]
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
    lx, ly = 1140, 1050
    legend = [f'<rect x="{lx}" y="{ly}" width="{PANEL_W}" height="200" rx="12" fill="#fffdf9" stroke="#2a2320" stroke-dasharray="5 4"/>',
              f'<text x="{lx + 16}" y="{ly + 30}" font-size="16" font-weight="700" fill="#2a2320">Legend</text>',
              f'<line x1="{lx + 18}" y1="{ly + 56}" x2="{lx + 60}" y2="{ly + 56}" stroke="#9b2335" stroke-width="3"/>',
              f'<text x="{lx + 72}" y="{ly + 61}" class="rel">relation stated in the Wikipedia page</text>',
              f'<line x1="{lx + 18}" y1="{ly + 86}" x2="{lx + 60}" y2="{ly + 86}" stroke="#b0441b" stroke-width="1.6" stroke-dasharray="4 3"/>',
              f'<text x="{lx + 72}" y="{ly + 91}" class="ind">indirect relation (from other sources)</text>',
              f'<text x="{lx + 18}" y="{ly + 121}" class="auth">wd: VIAF LC AAT GeoNames ULAN</text>',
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
    "extvoc": (["external concept", "Getty AAT · LCSH · Wikidata"], 1300, 70, "external"),
    "cho": (["edm:ProvidedCHO", "crm:E22_Human-Made_Object"], 860, 200, "class"),
    "concept": (["skos:Concept"], 1300, 200, "class"),
    "scheme": (["skos:ConceptScheme"], 1640, 200, "class"),
    "date_acq": (["xsd:date | xsd:gYear"], 1730, 310, "datatype"),
    "coll": (["crm:E78_Curated_Holding"], 860, 420, "class"),
    "acq": (["crm:E8_Acquisition"], 1640, 420, "class"),
    "formation": (["crm:E66_Formation"], 300, 520, "class"),
    "museum": (["schema:Museum"], 860, 640, "class"),
    "agent": (["edm:Agent", "foaf:Person | foaf:Organization", "crm:E21_Person | crm:E74_Group"], 1260, 640, "class"),
    "lit_agent": (["rdfs:Literal | xsd:date"], 1700, 700, "datatype"),
    "move": (["crm:E9_Move"], 300, 800, "class"),
    "ext": (["external entity", "Wikidata · VIAF · LC · GND · GeoNames · ULAN"], 1672, 860, "external"),
    "place": (["edm:Place", "crm:E53_Place", "schema:City | schema:LandmarksOrHistoricalBuildings"], 860, 930, "class"),
    "event": (["edm:Event", "schema:ExhibitionEvent | crm:E7_Activity | crm:E5_Event"], 1450, 1060, "class"),
    "dec": (["xsd:decimal"], 720, 1140, "datatype"),
    "page": (["fabio:WebPage", "(the Wikipedia article)"], 420, 1250, "class"),
    "expr": (["fabio:JournalArticle | fabio:Book", "fabio:WebPage | fabio:NewspaperArticle"], 1100, 1250, "class"),
    "cont": (["fabio:Journal | fabio:WebSite"], 1580, 1250, "class"),
    "lit_expr": (["rdfs:Literal | xsd:date"], 1100, 1370, "datatype"),
}

# edges: (from, to, label, kind, control point(s) or loop name or None, label position t)
# kind: obj = object property, data = datatype property, sub = rdfs:subClassOf
EDGES = [
    ("concept", "extvoc", "skos:exactMatch", "obj", None, .5),
    ("concept", "scheme", "skos:inScheme", "obj", None, .5),
    ("concept", "concept", "skos:broader", "obj", "loop-top", .5),
    ("scheme", "agent", "dcterms:creator", "obj", None, .5),
    ("cho", "concept", "dcterms:type", "obj", None, .5),
    ("cho", "lit_cho", "dcterms:title · dcterms:created", "data", None, .5),
    ("cho", "timespan", "dcterms:temporal", "obj", None, .5),
    ("timespan", "year", "edm:begin · edm:end", "data", None, .5),
    ("cho", "coll", "crm:P46i_forms_part_of", "obj", None, .5),
    ("cho", "museum", "crm:P50_has_current_keeper", "obj", (1250, 420), .5),
    ("cho", "place", "schema:locationCreated", "obj", (600, 300, 600, 900), .5),
    ("acq", "cho", "crm:P24_transferred_title_of", "obj", None, .5),
    ("acq", "agent", "crm:P23_transferred_title_from", "obj", None, .5),
    ("acq", "museum", "crm:P22_transferred_title_to", "obj", None, .56),
    ("acq", "date_acq", "dcterms:date", "data", None, .5),
    ("museum", "coll", "crm:P109i_is_current_or_former_curator_of", "obj", None, .5),
    ("coll", "agent", "wdt:P138 (named after)", "obj", None, .3),
    ("museum", "agent", "", "sub", None, .5),
    ("museum", "place", "schema:location", "obj", None, .5),
    ("museum", "concept", "dcterms:subject", "obj", (1200, 480), .5),
    ("museum", "event", "wdt:P166 · wdt:P1411", "obj", None, .5),
    ("move", "coll", "crm:P25_moved", "obj", None, .3),
    ("move", "place", "crm:P26_moved_to · crm:P27_moved_from", "obj", None, .3),
    ("formation", "museum", "crm:P95_has_formed", "obj", None, .3),
    ("formation", "place", "crm:P7_took_place_at", "obj", None, .3),
    ("agent", "place", "schema:birthPlace", "obj", None, .5),
    ("agent", "lit_agent", "foaf:name · schema:birthDate", "data", None, .5),
    ("agent", "ext", "owl:sameAs", "obj", None, .5),
    ("agent", "agent", "schema:spouse · schema:memberOf", "obj", "loop-right", .5),
    ("place", "place", "schema:containedInPlace", "obj", "loop-below", .5),
    ("place", "dec", "wgs84:lat · wgs84:long", "data", None, .5),
    ("place", "ext", "owl:sameAs", "obj", None, .5),
    ("event", "place", "schema:location", "obj", None, .5),
    ("event", "agent", "schema:organizer · crm:P14_carried_out_by", "obj", None, .5),
    ("page", "expr", "cito:cites · cito:includesQuotationFrom", "obj", None, .5),
    ("page", "museum", "dcterms:subject · schema:mentions", "obj", None, .33),
    ("expr", "agent", "dcterms:creator", "obj", None, .5),
    ("expr", "cont", "frbr:partOf", "obj", None, .5),
    ("expr", "lit_expr", "dcterms:title · dcterms:issued · prism:doi", "data", None, .5),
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


def label_box(x, y, label, color):
    tw = text_width(label, 11) + 14
    return (f'<rect x="{x - tw / 2:.0f}" y="{y - 10:.0f}" width="{tw:.0f}" height="19" rx="4" fill="#fff" stroke="{color}" stroke-width="1.2"/>'
            f'<text x="{x:.0f}" y="{y + 4:.0f}" text-anchor="middle" font-size="11" fill="{color}" font-weight="600">{escape(label)}</text>')


def check_overlaps(boxes):
    """Warn about property labels that overlap each other or a node."""
    rects = [(f"label {l!r}", x - (text_width(l, 11) + 14) / 2, y - 10, text_width(l, 11) + 14, 19) for l, x, y in boxes]
    rects += [(f"node {n}", cx - w / 2, cy - h / 2, w, h) for n in NODES for cx, cy, w, h in [node_box(n)]]
    for i, (na, xa, ya, wa, ha) in enumerate(rects):
        for nb, xb, yb, wb, hb in rects[i + 1:]:
            if na.startswith("node") and nb.startswith("node"):
                continue
            if xa < xb + wb and xb < xa + wa and ya < yb + hb and yb < ya + ha:
                print(f"  overlap: {na} / {nb}")


def draw_graffoo():
    W, H = 1840, 1520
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
             f'<text x="24" y="56" font-size="12.5" fill="#555">Prefixes: crm = CIDOC-CRM 7.1 · edm = Europeana · schema = schema.org · foaf · dcterms · skos · fabio, cito = SPAR · prism · wdt = Wikidata properties · wgs84</text>']
    out += ['<g transform="translate(0 50)">'] + edges + nodes + labels + legend + ["</g>"] + title + ["</svg>"]
    (OUT / "conceptual-model-graffoo.svg").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    draw_mindmap()
    draw_graffoo()
    print("diagrams written to", OUT)
