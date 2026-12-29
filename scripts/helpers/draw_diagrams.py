"""Helper: draw the three diagrams of the project as SVG.

* models/theoretical-model.svg      – the theoretical model in natural language, drawn with circles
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
# 1. Theoretical model: circles
# =====================================================================
COLORS = {"museum": "#5a0f1c", "person": "#9b2335", "org": "#24406b", "place": "#3d6b4a", "event": "#6b3d73",
          "object": "#a56a0c", "concept": "#1f6e73", "source": "#6d625b"}
RADIUS = {"museum": 96, "source": 48, "indirect": 52, "auth": 34, "attr": 34}  # the entities: 60

# id -> (lines, x, y, kind, page of the entity or link)
BUBBLES = {
    "ancm": (["Azerbaijan", "National Carpet", "Museum"], 880, 760, "museum", "organization/ancm"),
    "azerbaijani-carpet": (["Azerbaijani", "carpet"], 760, 420, "concept", "concept/azerbaijani-carpet"),
    "carpet-weaving": (["Azerbaijani", "carpet", "weaving"], 500, 460, "concept", "concept/carpet-weaving"),
    "grp-karabakh": (["Karabakh", "group"], 1010, 280, "concept", "concept/grp-karabakh"),
    "karimov": (["Latif", "Karimov"], 1370, 390, "person", "person/karimov"),
    "janz": (["Franz Janz", "architect"], 565, 875, "person", "person/janz"),
    "shusha-museum": (["Shusha", "Museum", "of History"], 1720, 800, "org", "organization/shusha-museum"),
    "ancm-collection": (["The museum", "collection"], 1215, 720, "object", "object/ancm-collection"),
    "ajdahali": (["Ajdahali", "(Dragon)", "carpet"], 1130, 495, "object", "object/ajdahali"),
    "lampa": (["Lampa", "carpet"], 1485, 700, "object", "object/lampa"),
    "shusha-carpets": (["Carpets of", "the Shusha", "museum"], 1250, 940, "object", "object/shusha-carpets"),
    "baku": (["Baku"], 1000, 1230, "place", "place/baku"),
    "juma-mosque": (["Juma", "Mosque"], 390, 790, "place", "place/juma-mosque"),
    "museum-center": (["Baku", "Museum", "Center"], 390, 1220, "place", "place/museum-center"),
    "new-building": (["New building", "of the", "museum"], 760, 1020, "place", "place/new-building"),
    "shusha": (["Shusha"], 1650, 550, "place", "place/shusha"),
    "ev-foundation": (["1967", "foundation of", "the museum"], 570, 615, "event", "event/ev-foundation"),
    "ev-move-1992": (["1992", "relocation of", "the collection"], 390, 1005, "event", "event/ev-move-1992"),
    "ev-opening-2014": (["2014", "opening of the", "new building"], 575, 1110, "event", "event/ev-opening-2014"),
    "ev-shusha-evacuation": (["1992", "removal of", "600 carpets"], 1530, 970, "event", "event/ev-shusha-evacuation"),
    "page": (["Wikipedia", "article"], 930, 540, "source", "work/wikipedia-page"),
    "b55": (["Mozaffari", "& Barry", "(2022)"], 1200, 160, "source", "bibl/b55"),
    "ich": (["UNESCO list", "of Intangible", "Heritage"], 270, 340, "indirect", "http://www.wikidata.org/entity/Q110319947"),
    "old-city": (["Old City", "of Baku"], 170, 850, "indirect", "http://www.wikidata.org/entity/Q344569"),
    "whs": (["World", "Heritage", "Site"], 170, 1070, "indirect", "http://www.wikidata.org/entity/Q9259"),
    "battle": (["Battle", "of Shusha"], 1725, 1130, "indirect", "http://www.wikidata.org/entity/Q2621289"),
}

# (from, to, relation in natural language, position of the label along the line)
RELATIONS = [
    ("ancm", "azerbaijani-carpet", "is about", .5), ("ancm", "carpet-weaving", "is about", .55),
    ("ancm", "ancm-collection", "keeps", .5), ("ancm", "new-building", "is located in", .72),
    ("ancm-collection", "karimov", "is named after", .27),
    ("grp-karabakh", "azerbaijani-carpet", "is a group of", .5),
    ("ajdahali", "grp-karabakh", "belongs to", .5), ("ajdahali", "ancm-collection", "is part of", .5),
    ("lampa", "ancm-collection", "is part of", .5), ("lampa", "shusha", "was woven in", .5),
    ("karimov", "shusha", "was born in", .5),
    ("shusha-carpets", "ancm", "are kept by", .5),
    ("ev-foundation", "ancm", "founded", .5), ("ev-foundation", "juma-mosque", "took place in", .5),
    ("ev-move-1992", "juma-mosque", "from", .5), ("ev-move-1992", "museum-center", "to", .5),
    ("ev-opening-2014", "museum-center", "from", .5), ("ev-opening-2014", "new-building", "to", .5),
    ("new-building", "janz", "was designed by", .5), ("new-building", "baku", "is in", .5),
    ("museum-center", "baku", "is in", .5),
    ("ev-shusha-evacuation", "shusha-carpets", "moved", .5), ("ev-shusha-evacuation", "shusha", "from", .5),
    ("ev-shusha-evacuation", "baku", "to", .5), ("ev-shusha-evacuation", "shusha-museum", "carried out by", .5),
    ("page", "ancm", "describes", .5), ("page", "b55", "quotes", .74),
    ("b55", "karimov", "discusses his\nclassification", .4),
    ("carpet-weaving", "ich", "is on, since 2010", .5),
    ("juma-mosque", "old-city", "stands in", .5), ("old-city", "whs", "is a", .5),
    ("ev-shusha-evacuation", "battle", "happened before", .5),
]

# relations between two entities of the page that the page itself does not state
INDIRECT = {("karimov", "shusha")}

WD, LC = "http://www.wikidata.org/entity/", "http://id.loc.gov/authorities/names/"
# small circles around an entity: (entity, angle, lines, link); no link = a fact about the entity
SATELLITES = [
    ("ancm", 135, ["Wikidata", "Q1136822"], WD + "Q1136822"), ("ancm", 162, ["VIAF", "299708668"], "http://viaf.org/viaf/299708668"),
    ("ancm", 189, ["LC no20130", "50084"], LC + "no2013050084"),
    ("azerbaijani-carpet", 230, ["Wikidata", "Q186413"], WD + "Q186413"),
    ("azerbaijani-carpet", 275, ["Getty AAT", "300244674"], "http://vocab.getty.edu/aat/300244674"),
    ("carpet-weaving", 160, ["Wikidata", "Q4203998"], WD + "Q4203998"),
    ("grp-karabakh", 250, ["Wikidata", "Q5114646"], WD + "Q5114646"),
    ("karimov", 272, ["Wikidata", "Q4219598"], WD + "Q4219598"), ("karimov", 309, ["VIAF", "39812506"], "http://viaf.org/viaf/39812506"),
    ("karimov", 346, ["LC", "n84159852"], LC + "n84159852"), ("karimov", 74, ["GND", "104346965"], "https://d-nb.info/gnd/104346965"),
    ("karimov", 165, ["died in", "Baku, 1991"], None),
    ("janz", 250, ["Wikidata", "Q117751882"], WD + "Q117751882"),
    ("shusha-museum", 20, ["Wikidata", "Q12130612"], WD + "Q12130612"),
    ("ancm-collection", 95, ["10,000+", "items"], None), ("ajdahali", 20, ["late 17th", "century"], None),
    ("lampa", 90, ["1930s"], None),
    ("baku", 18, ["Wikidata", "Q9248"], WD + "Q9248"), ("baku", 56, ["GeoNames", "587081"], "https://sws.geonames.org/587081/"),
    ("baku", 94, ["LC", "n79110308"], LC + "n79110308"), ("baku", 132, ["GND", "4080246-2"], "https://d-nb.info/gnd/4080246-2"),
    ("juma-mosque", 240, ["Wikidata", "Q4160569"], WD + "Q4160569"),
    ("museum-center", 180, ["Wikidata", "Q14942756"], WD + "Q14942756"), ("museum-center", 135, ["former", "Lenin", "Museum"], None),
    ("new-building", 90, ["shaped like", "a carpet"], None),
    ("shusha", 266, ["Wikidata", "Q158903"], WD + "Q158903"), ("shusha", 304, ["GeoNames", "147105"], "https://sws.geonames.org/147105/"),
    ("shusha", 342, ["LC", "n87876123"], LC + "n87876123"),
    ("page", 262, ["cites 55", "sources"], None), ("b55", 200, ["DOI", "…1993965"], "https://doi.org/10.1080/13527258.2021.1993965"),
]


def bubble_check(circles, edges, labels):
    """Warn about circles, lines and labels that touch each other."""
    for i, (a, xa, ya, ra) in enumerate(circles):
        for b, xb, yb, rb in circles[i + 1:]:
            if math.hypot(xa - xb, ya - yb) < ra + rb + 4:
                print(f"  overlap: circle {a} / {b}")
    for a, b, x1, y1, x2, y2 in edges:
        for c, x, y, r in circles:
            t = max(0, min(1, ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / ((x2 - x1) ** 2 + (y2 - y1) ** 2)))
            if c not in (a, b) and math.hypot(x - x1 - t * (x2 - x1), y - y1 - t * (y2 - y1)) < r + 3:
                print(f"  overlap: line {a} -> {b} / circle {c}")
    for i, (n, x, y, w) in enumerate(labels):
        for c, cx, cy, r in circles:
            if math.hypot(max(abs(cx - x) - w / 2, 0), max(abs(cy - y) - 11, 0)) < r:
                print(f"  overlap: label {n!r} / circle {c}")
        for m, x2, y2, w2 in labels[i + 1:]:
            if abs(x - x2) < (w + w2) / 2 and abs(y - y2) < 22:
                print(f"  overlap: label {n!r} / label {m!r}")


def draw_theoretical():
    W, H, TOP = 1900, 1490, 60
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {TOP} {W} {H - TOP}" width="{W}" height="{H - TOP}" font-family="{FONT}" text-anchor="middle">',
           '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto"><path d="M0 0L10 5L0 10z" fill="#5b514b"/></marker>'
           '<marker id="arr-ind" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto"><path d="M0 0L10 5L0 10z" fill="#b0441b"/></marker></defs>',
           "<style>a:hover circle{stroke:#d8b679;stroke-width:5}</style>",
           f'<rect width="{W}" height="{H}" fill="#faf6ef"/>']

    def circle(lines, x, y, r, fill, stroke, color, size, link=None, dash="", bold=600, sw=2):
        step = size * 1.22
        top = y - step * (len(lines) - 1) / 2 + size * .35
        svg = f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>"
        svg += "".join(f'<text x="{x:.0f}" y="{top + i * step:.0f}" font-size="{size}" font-weight="{bold}" fill="{color}">{escape(l)}</text>' for i, l in enumerate(lines))
        if link:
            href = link if link.startswith("http") else f"../resource/{link}/"
            return f'<a href="{escape(href)}"><title>{escape(" ".join(lines))}</title>{svg}</a>'
        return svg

    lines_svg, labels_svg, sats_svg, nodes_svg, circles, edges, labels = [], [], [], [], [], [], []
    for n, (text, x, y, kind, link) in BUBBLES.items():
        r = RADIUS.get(kind, 60)
        circles.append((n, x, y, r))
        if kind == "indirect":
            nodes_svg.append(circle(text, x, y, r, "#fffdf9", "#b0441b", "#b0441b", 13.5, link, "6 4"))
        elif kind == "museum":
            nodes_svg.append(circle(text, x, y, r, COLORS[kind], "#d8b679", "#fff", 20, link, sw=5))
        else:
            nodes_svg.append(circle(text, x, y, r, COLORS[kind], "#fffdf9", "#fff", 13.5 if kind == "source" else 15, link))
    for n, angle, text, link in SATELLITES:
        _, x, y, kind, _ = BUBBLES[n]
        r, rs = RADIUS.get(kind, 60), RADIUS["auth"]
        d = r + rs + (30 if kind == "museum" else 20)
        sx, sy = x + d * math.cos(math.radians(angle)), y + d * math.sin(math.radians(angle))
        circles.append((f"{n} {text[0]}", sx, sy, rs))
        lines_svg.append(f'<line x1="{x}" y1="{y}" x2="{sx:.0f}" y2="{sy:.0f}" stroke="#a89c90" stroke-width="1.4"' + (' stroke-dasharray="4 3"' if link else "") + "/>")
        sats_svg.append(circle(text, sx, sy, rs, "#e4eaf3" if link else "#fffdf9", "#24406b" if link else "#a89c90", "#24406b" if link else "#2a2320", 10.5, link, sw=1.4))
    for a, b, label, t in RELATIONS:
        (_, x1, y1, ka, _), (_, x2, y2, kb, _) = BUBBLES[a], BUBBLES[b]
        d = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / d, (y2 - y1) / d
        ra, rb = RADIUS.get(ka, 60), RADIUS.get(kb, 60) + 4
        sx, sy, ex, ey = x1 + ux * ra, y1 + uy * ra, x2 - ux * rb, y2 - uy * rb
        ind = kb == "indirect" or (a, b) in INDIRECT
        color = "#b0441b" if ind else "#5b514b"
        lines_svg.append(f'<line x1="{sx:.0f}" y1="{sy:.0f}" x2="{ex:.0f}" y2="{ey:.0f}" stroke="{color}" stroke-width="2"' + (' stroke-dasharray="7 5"' if ind else "") + f' marker-end="url(#arr{"-ind" if ind else ""})"/>')
        edges.append((a, b, sx, sy, ex, ey))
        for i, row in enumerate(label.split("\n")):
            lx, w = sx + (ex - sx) * t, text_width(row, 13.5) + 8
            ly = sy + (ey - sy) * t + 18 * i - 9 * label.count("\n")
            if i == 0:
                labels.append((label, lx, ly, w))
            labels_svg.append(f'<rect x="{lx - w / 2:.0f}" y="{ly - 10:.0f}" width="{w:.0f}" height="20" rx="4" fill="#faf6ef"/>'
                              f'<text x="{lx:.0f}" y="{ly + 4.5:.0f}" font-size="13.5" font-style="italic" fill="{color}">{escape(row)}</text>')
    bubble_check(circles, edges, labels)
    # legend: a strip at the bottom
    y, x = 1450, 60
    legend = [f'<line x1="30" y1="1412" x2="{W - 30}" y2="1412" stroke="#d9cbb5"/>']
    keys = [("museum", COLORS["museum"], "", "Museum"), ("person", COLORS["person"], "", "Person"), ("org", COLORS["org"], "", "Organisation"),
            ("place", COLORS["place"], "", "Place"), ("event", COLORS["event"], "", "Event"), ("object", COLORS["object"], "", "Cultural object"),
            ("concept", COLORS["concept"], "", "Concept"), ("source", COLORS["source"], "", "Source"), ("auth", "#e4eaf3", "#24406b", "Authority record"),
            ("attr", "#fffdf9", "#a89c90", "Attribute"), ("ind", "#fffdf9", "#b0441b", "Indirect relation (not in the page, from other sources)")]
    for key, fill, stroke, name in keys:
        dash = ' stroke-dasharray="4 3"' if key == "ind" else ""
        legend.append(f'<circle cx="{x}" cy="{y}" r="11" fill="{fill}" stroke="{stroke or fill}" stroke-width="1.6"{dash}/>'
                      f'<text x="{x + 19}" y="{y + 5}" font-size="15" text-anchor="start" fill="#2a2320">{escape(name)}</text>')
        x += text_width(name, 15) + 56
    print(f"  legend ends at {x:.0f} of {W}")
    (OUT / "theoretical-model.svg").write_text("\n".join(out + lines_svg + labels_svg + sats_svg + nodes_svg + legend + ["</svg>"]), encoding="utf-8")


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
    draw_theoretical()
    draw_graffoo()
    draw_er()
    print("diagrams written to", OUT)
