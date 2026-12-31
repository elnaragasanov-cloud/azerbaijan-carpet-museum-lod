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
# 2. Conceptual model: Graffoo (https://essepuntato.it/graffoo/)
# =====================================================================
# node: id -> (label lines, cx, cy, kind) ; kind: class | datatype | entity (Graffoo's grey "any entity")
NODES = {
    "scheme": (["skos:ConceptScheme"], 230, 420, "class"),
    "expr": (["fabio:JournalArticle | fabio:Book", "fabio:NewspaperArticle | fabio:WebPage"], 800, 420, "class"),
    "cont": (["fabio:WebSite"], 1290, 420, "class"),
    "concept": (["skos:Concept"], 230, 720, "class"),
    "page": (["fabio:WebPage", "fabio:Work", "schema:WebPage"], 800, 720, "class"),
    "formation": (["crm:E66_Formation", "edm:Event"], 1290, 720, "class"),
    "place": (["edm:Place", "crm:E53_Place", "schema:City | schema:Place |", "schema:LandmarksOrHistoricalBuildings"], 1790, 720, "class"),
    "person": (["foaf:Person", "edm:Agent", "crm:E21_Person"], 2330, 720, "class"),
    "acq": (["crm:E8_Acquisition", "edm:Event"], 800, 1090, "class"),
    "museum": (["schema:Museum", "foaf:Organization", "edm:Agent", "crm:E74_Group"], 1290, 1090, "class"),
    "move": (["crm:E9_Move", "edm:Event"], 1790, 1090, "class"),
    "timespan": (["edm:TimeSpan"], 300, 1460, "class"),
    "cho": (["edm:ProvidedCHO", "crm:E22_Human-Made_Object"], 800, 1460, "class"),
    "coll": (["crm:E78_Curated_Holding"], 1790, 1460, "class"),
    # datatypes
    "lit_expr": (["rdfs:Literal | xsd:date | xsd:gYear | xsd:anyURI"], 690, 225, "datatype"),
    "lit_concept": (["rdfs:Literal"], 110, 890, "datatype"),
    "lit_page": (["rdfs:Literal |", "xsd:anyURI"], 500, 658, "datatype"),
    "lit_formation": (["xsd:gYear"], 1290, 560, "datatype"),
    "lit_place": (["rdfs:Literal"], 1520, 520, "datatype"),
    "dec": (["xsd:decimal"], 1750, 400, "datatype"),
    "lit_person": (["rdfs:Literal | xsd:date | xsd:gYear"], 2460, 970, "datatype"),
    "lit_acq": (["rdfs:Literal | xsd:gYear"], 640, 960, "datatype"),
    "lit_museum": (["rdfs:Literal | xsd:anyURI"], 1335, 1335, "datatype"),
    "lit_move": (["xsd:gYear | xsd:date"], 1985, 985, "datatype"),
    "lit_timespan": (["rdfs:Literal | xsd:gYear"], 300, 1590, "datatype"),
    "lit_cho": (["rdfs:Literal"], 800, 1610, "datatype"),
    "lit_coll": (["rdfs:Literal"], 1790, 1590, "datatype"),
    # resources of other datasets
    "doi": (["external entity", "DOI"], 400, 300, "entity"),
    "extvoc": (["external concept", "Getty AAT · Wikidata"], 110, 1030, "entity"),
    "ich": (["external entity", "UNESCO Intangible Heritage"], 380, 1150, "entity"),
    "licence": (["external entity", "CC BY-SA 4.0"], 540, 555, "entity"),
    "oldcity": (["external place", "Old City of Baku"], 1960, 500, "entity"),
    "whs": (["external entity", "World Heritage Site"], 1960, 340, "entity"),
    "ext_place": (["external entity", "Wikidata · GeoNames · LC · GND"], 2150, 580, "entity"),
    "ext_person": (["external entity", "Wikidata · VIAF · LC · GND"], 2500, 560, "entity"),
    "ext_museum": (["external entity", "Wikidata · VIAF · LC"], 1100, 1335, "entity"),
}

# edges: (from, to, label, kind, route, position of the label along the line)
# kind : obj = object property, data = data property
# route: None = straight line; number = straight line shifted sideways; list = line through these points;
#        "left" / "right" / "below" = loop on that side
EDGES = [
    ("scheme", "concept", "skos:hasTopConcept", "obj", 45, .36),
    ("concept", "scheme", "skos:inScheme\nskos:topConceptOf", "obj", 45, .36),
    ("concept", "concept", "skos:broader\nskos:narrower", "obj", "right", .5),
    ("scheme", "person", "dcterms:creator", "obj", [(230, 110), (2370, 110)], .5),
    ("concept", "lit_concept", "skos:prefLabel", "data", None, .5),
    ("concept", "extvoc", "skos:exactMatch", "obj", [(228, 860), (228, 960)], .72),
    ("concept", "ich", "wdt:P3259", "obj", None, .5),
    ("page", "expr", "cito:cites\ncito:includesQuotationFrom", "obj", None, .5),
    ("page", "museum", "dcterms:subject\nschema:mentions", "obj", None, .42),
    ("page", "lit_page", "dcterms:title\nschema:url\nschema:version", "data", None, .5),
    ("page", "licence", "dcterms:license", "obj", None, .5),
    ("expr", "scheme", "cito:discusses", "obj", None, .5),
    ("expr", "cont", "frbr:partOf", "obj", None, .5),
    ("expr", "museum", "dcterms:subject\ndcterms:publisher", "obj", None, .3),
    ("expr", "person", "dcterms:creator", "obj", [(930, 190), (2290, 190)], .45),
    ("expr", "lit_expr", "dcterms:title · dcterms:issued · schema:url\nprism:doi · prism:isbn · prism:volume\nprism:issueIdentifier · prism:pageRange", "data", None, .5),
    ("expr", "doi", "owl:sameAs", "obj", None, .8),
    ("formation", "museum", "crm:P95_has_formed", "obj", None, .4),
    ("formation", "place", "crm:P7_took_place_at", "obj", None, .5),
    ("formation", "lit_formation", "dcterms:date", "data", None, .5),
    ("place", "person", "dcterms:creator", "obj", 26, .5),
    ("person", "place", "schema:birthPlace\nschema:deathPlace", "obj", 26, .5),
    ("place", "place", "schema:containedInPlace", "obj", "below", .5),
    ("place", "lit_place", "skos:prefLabel · skos:altLabel\nschema:address · schema:name", "data", None, .62),
    ("place", "dec", "geo:lat · geo:long", "data", None, .75),
    ("place", "oldcity", "schema:containedInPlace", "obj", None, .5),
    ("oldcity", "whs", "wdt:P1435", "obj", None, .5),
    ("place", "ext_place", "owl:sameAs", "obj", None, .5),
    ("person", "museum", "schema:affiliation", "obj", None, .32),
    ("person", "lit_person", "foaf:name · foaf:gender\nschema:jobTitle\nschema:birthDate · schema:deathDate", "data", None, .5),
    ("person", "ext_person", "owl:sameAs", "obj", None, .5),
    ("acq", "museum", "crm:P22_transferred_title_to", "obj", None, .5),
    ("acq", "cho", "crm:P24_transferred_title_of", "obj", None, .5),
    ("acq", "lit_acq", "dcterms:date\ndcterms:description", "data", None, .5),
    ("museum", "concept", "dcterms:subject", "obj", None, .7),
    ("museum", "place", "schema:location", "obj", None, .6),
    ("museum", "coll", "crm:P109i_is_current_or_\nformer_curator_of", "obj", None, .57),
    ("coll", "museum", "crm:P50_has_current_keeper", "obj", [(1690, 1122)], .3),
    ("museum", "lit_museum", "foaf:name\nskos:altLabel · schema:url\ndcterms:description", "data", None, .45),
    ("museum", "ext_museum", "owl:sameAs", "obj", None, .72),
    ("move", "museum", "crm:P14_carried_out_by", "obj", None, .35),
    ("move", "place", "crm:P26_moved_to\ncrm:P27_moved_from", "obj", None, .3),
    ("move", "coll", "crm:P25_moved", "obj", None, .5),
    ("move", "lit_move", "dcterms:date", "data", None, .5),
    ("cho", "museum", "crm:P50_has_current_keeper", "obj", None, .19),
    ("cho", "coll", "crm:P46i_forms_part_of", "obj", [(1000, 1473), (1600, 1473)], .5),
    ("cho", "place", "schema:locationCreated", "obj", [(1465, 1447), (1465, 850)], .3),
    ("cho", "concept", "dcterms:type", "obj", None, .5),
    ("cho", "timespan", "dcterms:temporal", "obj", None, .5),
    ("cho", "lit_cho", "dcterms:title · dcterms:created\ndcterms:description", "data", None, .5),
    ("timespan", "lit_timespan", "skos:prefLabel · edm:begin · edm:end", "data", None, .5),
    ("coll", "lit_coll", "dcterms:title · dcterms:description", "data", None, .5),
    ("coll", "person", "wdt:P138", "obj", None, .3),
]

PREFIXES = [
    ("crm", "http://www.cidoc-crm.org/cidoc-crm/"), ("edm", "http://www.europeana.eu/schemas/edm/"),
    ("schema", "https://schema.org/"), ("foaf", "http://xmlns.com/foaf/0.1/"),
    ("dcterms", "http://purl.org/dc/terms/"), ("skos", "http://www.w3.org/2004/02/skos/core#"),
    ("fabio", "http://purl.org/spar/fabio/"), ("cito", "http://purl.org/spar/cito/"),
    ("frbr", "http://purl.org/vocab/frbr/core#"), ("prism", "http://prismstandard.org/namespaces/basic/2.0/"),
    ("geo", "http://www.w3.org/2003/01/geo/wgs84_pos#"), ("wdt", "http://www.wikidata.org/prop/direct/"),
]

STYLE = {
    "class": dict(fill="#ffee66", stroke="#2a2320"),
    "datatype": dict(fill="#ccffcc", stroke="#2a2320"),
    "entity": dict(fill="#e6e6e6", stroke="#2a2320"),
}
EDGE_COLOR = {"obj": "#000080", "data": "#008000"}
SKEW = 12  # slant of the datatype parallelograms


def node_box(n):
    lines, cx, cy, kind = NODES[n]
    w = max(text_width(l, *((14, True) if i == 0 and kind == "class" else (12.5, False))) for i, l in enumerate(lines)) + (30 if kind != "datatype" else 30 + 2 * SKEW)
    return cx, cy, w, 20 + 17 * len(lines)


def border_point(n, tx, ty, ox=0, oy=0):
    """Point where the line from the (shifted) centre of a node towards (tx, ty) leaves its box."""
    cx, cy, w, h = node_box(n)
    dx, dy = tx - cx - ox, ty - cy - oy
    t = min(((w / 2) - ox * (1 if dx > 0 else -1)) / abs(dx) if dx else 1e9,
            ((h / 2) - oy * (1 if dy > 0 else -1)) / abs(dy) if dy else 1e9)
    return cx + ox + dx * t, cy + oy + dy * t


def shape(x, y, w, h, kind):
    st = STYLE[kind]
    style = f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="1.4"'
    if kind == "datatype":
        return (f'<path d="M{x + SKEW:.0f} {y:.0f} H{x + w:.0f} L{x + w - SKEW:.0f} {y + h:.0f} H{x:.0f} z" {style}/>')
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{4 if kind == "class" else 0}" {style}/>'


def label_size(label):
    rows = label.split("\n")
    return max(text_width(r, 12.5) for r in rows) + 8, 3 + 15 * len(rows)


def label_box(x, y, label, color):
    """The name of a property is written on its line, as in the Graffoo legend."""
    tw, th = label_size(label)
    return (f'<rect x="{x - tw / 2:.0f}" y="{y - th / 2:.0f}" width="{tw:.0f}" height="{th}" fill="#fff"/>'
            + "".join(f'<text x="{x:.0f}" y="{y - th / 2 + 13 + 15 * i:.0f}" text-anchor="middle" font-size="12.5" fill="{color}">{escape(l)}</text>'
                      for i, l in enumerate(label.split("\n"))))


def edge_points(a, b, route):
    """Points of the line of a property, from the border of a node to the border of the other."""
    ax, ay, aw, ah = node_box(a)
    bx, by, _, _ = node_box(b)
    if route == "right":
        return [(ax + aw / 2, ay - 10), (ax + aw / 2 + 55, ay - 10), (ax + aw / 2 + 55, ay + 10), (ax + aw / 2, ay + 10)]
    if route == "below":
        x0, y0 = ax + aw / 2 - 50, ay + ah / 2
        return [(x0, y0), (x0, y0 + 42), (x0 + 35, y0 + 42), (x0 + 35, y0)]
    if isinstance(route, list):
        first, last = route[0], route[-1]
        # leave and enter at right angles when the point lies in front of a side of the box
        def side(cx, cy, w, h, p):
            if abs(p[0] - cx) < w / 2:
                return p[0], cy + math.copysign(h / 2, p[1] - cy)
            if abs(p[1] - cy) < h / 2 + 1:
                return cx + math.copysign(w / 2, p[0] - cx), p[1]
            return None
        start = side(*node_box(a), first) or border_point(a, *first)
        end = side(*node_box(b), last) or border_point(b, *last)
        return [start, *route, end]
    ox = oy = 0
    if route:
        length = math.hypot(bx - ax, by - ay)
        ox, oy = -(by - ay) / length * route, (bx - ax) / length * route
    return [border_point(a, bx + ox, by + oy, ox, oy), border_point(b, ax + ox, ay + oy, ox, oy)]


def along(pts, t):
    total = sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))
    d = total * t
    for p, q in zip(pts, pts[1:]):
        s = math.dist(p, q)
        if d <= s:
            return p[0] + (q[0] - p[0]) * d / s, p[1] + (q[1] - p[1]) * d / s
        d -= s
    return pts[-1]


def rounded_path(pts, r=14):
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for p, c, q in zip(pts, pts[1:], pts[2:]):
        k1, k2 = min(r, math.dist(p, c) / 2), min(r, math.dist(c, q) / 2)
        a, b = math.dist(p, c), math.dist(c, q)
        d += (f" L{c[0] + (p[0] - c[0]) * k1 / a:.1f} {c[1] + (p[1] - c[1]) * k1 / a:.1f}"
              f" Q{c[0]:.1f} {c[1]:.1f} {c[0] + (q[0] - c[0]) * k2 / b:.1f} {c[1] + (q[1] - c[1]) * k2 / b:.1f}")
    return d + f" L{pts[-1][0]:.1f} {pts[-1][1]:.1f}"


def check_overlaps(labels, lines):
    """Warn about labels that overlap a label or a node, and lines that cross a node or the label of another line."""
    rect = lambda name, x, y, w, h: (name, x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    lab = [rect(l, x, y, *label_size(l)) for l, x, y in labels]
    nod = [rect(n, *node_box(n)) for n in NODES]
    hit = lambda a, b: a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]
    for i, a in enumerate(lab):
        for b in lab[i + 1:] + nod:
            if hit(a, b):
                print(f"  overlap: {a[0]!r} / {b[0]!r}")
    for i, a in enumerate(nod):
        for b in nod[i + 1:]:
            if hit(a, b):
                print(f"  overlap of nodes: {a[0]} / {b[0]}")
    for i, (a, b, pts) in enumerate(lines):
        pos = [along(pts, k / 300) for k in range(301)]
        for r in [r for r in nod if r[0] not in (a, b)] + [r for j, r in enumerate(lab) if j != i]:
            if any(r[1] < x < r[3] and r[2] < y < r[4] for x, y in pos):
                print(f"  line {a}-{b} crosses {r[0]!r}")


def draw_graffoo():
    W, H = 2660, 1890
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">', "<defs>"]
    obj, data = EDGE_COLOR["obj"], EDGE_COLOR["data"]
    # Graffoo: an object property goes from a filled circle to a filled arrow, a data property from an empty circle to an empty arrow
    for kind, color, fill in (("obj", obj, obj), ("data", data, "#fff")):
        out.append(f'<marker id="m-{kind}" viewBox="0 0 14 12" refX="13" refY="6" markerWidth="14" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto">'
                   f'<path d="M1 1 L13 6 L1 11 z" fill="{fill}" stroke="{color}" stroke-width="1.2"/></marker>')
        out.append(f'<marker id="s-{kind}" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse">'
                   f'<circle cx="5" cy="5" r="3.8" fill="{fill}" stroke="{color}" stroke-width="1.3"/></marker>')
    out += ["</defs>", f'<rect width="{W}" height="{H}" fill="#ffffff"/>']
    edges, labels, boxes, lines = [], [], [], []
    for a, b, label, kind, route, t in EDGES:
        pts = edge_points(a, b, route)
        lines.append((a, b, pts))
        edges.append(f'<path d="{rounded_path(pts)}" fill="none" stroke="{EDGE_COLOR[kind]}" stroke-width="1.5" marker-start="url(#s-{kind})" marker-end="url(#m-{kind})"/>')
        lx, ly = along(pts, t)
        if route == "right":
            lx += label_size(label)[0] / 2 + 4
        elif route == "below":
            ly += 12
        labels.append(label_box(lx, ly, label, EDGE_COLOR[kind]))
        boxes.append((label, lx, ly))
    check_overlaps(boxes, lines)
    nodes = []
    for n, (rows, cx, cy, kind) in NODES.items():
        _, _, w, h = node_box(n)
        nodes.append(shape(cx - w / 2, cy - h / 2, w, h, kind))
        for i, l in enumerate(rows):
            size, weight = (14, 700) if i == 0 and kind == "class" else (12.5, 400)
            nodes.append(f'<text x="{cx}" y="{cy - h / 2 + 23 + i * 17:.0f}" text-anchor="middle" font-size="{size}" font-weight="{weight}" fill="#2a2320">{escape(l)}</text>')
    # prefixes and legend
    t = lambda x, y, s, extra="": f'<text x="{x}" y="{y}" font-size="13" fill="#2a2320" {extra}>{escape(s)}</text>'
    px, py = 60, 1680
    key = [f'<rect x="{px}" y="{py}" width="1240" height="146" fill="#e6e6e6" stroke="#2a2320"/>',
           f'<rect x="{px}" y="{py}" width="1240" height="26" fill="#b8b795" stroke="#2a2320"/>',
           t(px + 1226, py + 18, "Prefixes", 'text-anchor="end" font-weight="700"')]
    for i, (p, uri) in enumerate(PREFIXES):
        x, y = px + 16 + 410 * (i // 4), py + 50 + 25 * (i % 4)
        key += [t(x, y, p + ":", 'font-weight="700"'), t(x + 66, y, uri)]
    lx, ly = 1360, 1680
    key += [f'<rect x="{lx}" y="{ly}" width="1240" height="146" fill="#fff" stroke="#2a2320"/>',
            t(lx + 16, ly + 24, "Legend", 'font-weight="700"'),
            shape(lx + 16, ly + 40, 44, 24, "class"), t(lx + 72, ly + 57, "class"),
            shape(lx + 160, ly + 40, 50, 24, "datatype"), t(lx + 222, ly + 57, "datatype"),
            shape(lx + 330, ly + 40, 44, 24, "entity"), t(lx + 386, ly + 57, "any entity (here: a resource of another dataset)")]
    for x, kind, name in ((lx + 720, "obj", "object property"), (lx + 940, "data", "data property")):
        key += [f'<line x1="{x}" y1="{ly + 52}" x2="{x + 60}" y2="{ly + 52}" stroke="{EDGE_COLOR[kind]}" stroke-width="1.5" marker-start="url(#s-{kind})" marker-end="url(#m-{kind})"/>',
                t(x + 74, ly + 57, name)]
    key += [t(lx + 16, ly + 92, "Several names in a box: the resource has all these types. “A | B”: it has one or the other. Every resource also has an rdfs:label."),
            t(lx + 16, ly + 112, "schema:mentions is drawn once, but it links the article to all the entities annotated in its text."),
            t(lx + 16, ly + 132, "wdt:P138 = named after · wdt:P3259 = intangible heritage register · wdt:P1435 = heritage designation")]
    title = [f'<text x="60" y="44" font-size="26" font-weight="700" fill="#9b2335">Conceptual model – Azerbaijan National Carpet Museum (Graffoo)</text>']
    out += ['<g transform="translate(0 20)">'] + edges + labels + nodes + key + ["</g>"] + title + ["</svg>"]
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
