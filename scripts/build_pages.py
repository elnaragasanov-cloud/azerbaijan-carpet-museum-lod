"""Generate the data-driven parts of the Knowledge Representation page from the RDF dataset.

* URI production: the URI of every entity and of the supporting resources;
* Items description: the triples of each of the 20 core entities, as tables,
  plus one CSV file per entity (output/items/<id>.csv) and one for all of them.

The HTML is written into knowledge-representation.html between the markers
<!--@URIS-START@--> … <!--@URIS-END@--> and <!--@ITEMS-START@--> … <!--@ITEMS-END@-->.

Usage:  python scripts/build_pages.py      (after scripts/tei2rdf.py)
"""
import csv
import re
from html import escape
from pathlib import Path

from lxml import etree
from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, FOAF, RDF, RDFS, SKOS

ROOT = Path(__file__).resolve().parents[1]
TTL = ROOT / "output" / "carpet-museum.ttl"
TEI = ROOT / "tei" / "carpet-museum.xml"
PAGE = ROOT / "knowledge-representation.html"
CSV_DIR = ROOT / "output" / "items"
BASE = "https://elnaragasanov-cloud.github.io/azerbaijan-carpet-museum-lod/resource/"
NS = {"t": "http://www.tei-c.org/ns/1.0"}
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"

# TEI element -> (filter key, label shown on the page, URI segment)
KINDS = {
    "person": ("person", "Person", "person"),
    "org": ("org", "Organisation", "organization"),
    "place": ("place", "Place", "place"),
    "object": ("object", "Object", "object"),
    "event": ("event", "Event", "event"),
    "category": ("concept", "Concept", "concept"),
}


def core_entities():
    """The 20 entities, in the order of the TEI: (id, kind, label, uri)."""
    doc = etree.parse(str(TEI))
    found = []
    for el in doc.iter():
        if not isinstance(el.tag, str):
            continue
        name = etree.QName(el).localname
        if name in KINDS and el.get(XML_ID) and el.getparent() is not None:
            parent = etree.QName(el.getparent()).localname
            if parent.startswith("list") or name == "category":
                found.append((el.get(XML_ID), name))
    return found


def short(g, node):
    if isinstance(node, Literal):
        value = f'"{node}"'
        if node.language:
            value += f"@{node.language}"
        elif node.datatype:
            value += "^^" + g.namespace_manager.normalizeUri(node.datatype)
        return value
    if isinstance(node, BNode):
        inner = " ; ".join(f"{short(g, p)} {short(g, o)}" for p, o in sorted(g.predicate_objects(node), key=lambda x: (x[0] != RDF.type, str(x[0]))))
        return f"[ {inner} ]"
    s = str(node)
    if s.startswith(BASE):
        return "res:" + s[len(BASE):]
    if node == RDF.type:
        return "rdf:type"
    qn = g.namespace_manager.normalizeUri(node)
    return qn if not qn.startswith("<") else s


def cell(g, node):
    text = escape(short(g, node))
    if isinstance(node, URIRef) and str(node).startswith(BASE):
        return f'<a href="resource/{escape(str(node)[len(BASE):])}/">{text}</a>'
    if isinstance(node, URIRef) and str(node).startswith("http"):
        return f'<a href="{escape(str(node))}">{text}</a>'
    return text


def label_of(g, uri):
    """English label first (rdfs:label, skos:prefLabel, dcterms:title, foaf:name), else any label, else the id."""
    for p in (RDFS.label, SKOS.prefLabel, DCTERMS.title, FOAF.name):
        labels = list(g.objects(uri, p))
        for o in labels:
            if getattr(o, "language", None) in ("en", None):
                return str(o)
        if labels:
            return str(labels[0])
    return str(uri).rsplit("/", 1)[-1]


def segment_path(uri):
    return escape(str(uri)[len(BASE):])


def replace_block(html, name, content):
    start, end = f"<!--@{name}-START@-->", f"<!--@{name}-END@-->"
    pattern = re.compile(re.escape(start) + ".*?" + re.escape(end), re.S)
    assert pattern.search(html), f"markers {name} not found"
    return pattern.sub(lambda m: start + "\n" + content + "\n" + end, html)


def main():
    g = Graph().parse(TTL)
    # rdflib binds "geo" to GeoSPARQL by default: keep the prefix of the dataset (WGS84)
    g.bind("geo", "http://www.w3.org/2003/01/geo/wgs84_pos#", override=True, replace=True)
    entities = []
    for xml_id, el in core_entities():
        key, kind_label, segment = KINDS[el]
        uri = URIRef(BASE + f"{segment}/{xml_id}")
        if (uri, None, None) not in g:
            continue
        entities.append((xml_id, key, kind_label, uri, label_of(g, uri)))

    # ---------------------------------------------------------- URI production
    def uri_link(u):
        return f'<a href="resource/{escape(str(u)[len(BASE):])}/"><code>{escape(str(u))}</code></a>'

    rows = [f'<tr><td>{escape(lbl)}</td><td>{kind}</td><td>{uri_link(u)}</td></tr>'
            for _, _, kind, u, lbl in entities]
    support = []
    for u in sorted({s for s in g.subjects() if isinstance(s, URIRef) and str(s).startswith(BASE)}, key=str):
        path = str(u)[len(BASE):]
        if path.startswith(("event/acquisition-", "timespan/", "scheme/", "work/")):
            kind = {"event": "Acquisition (crm:E8)", "timespan": "Time-span (edm:TimeSpan)",
                    "scheme": "Concept scheme (skos:ConceptScheme)", "work": "Source document"}[path.split("/")[0]]
            support.append(f'<tr><td>{escape(label_of(g, u))}</td><td>{kind}</td><td>{uri_link(u)}</td></tr>')
    uris = ('<h4>The 20 core entities</h4>\n<div class="table-wrap"><table>\n'
            '<thead><tr><th>Entity</th><th>Type</th><th>URI</th></tr></thead>\n<tbody>\n' + "\n".join(rows) + '\n</tbody></table></div>\n'
            '<h4>Supporting resources created by the transformation</h4>\n<div class="table-wrap"><table>\n'
            '<thead><tr><th>Resource</th><th>Type</th><th>URI</th></tr></thead>\n<tbody>\n' + "\n".join(support) + '\n</tbody></table></div>')

    # ---------------------------------------------------------- items description
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    blocks, all_rows = [], []
    for xml_id, key, kind_label, uri, lbl in entities:
        triples = sorted(g.predicate_objects(uri), key=lambda po: (po[0] != RDF.type, po[0] != RDFS.label, short(g, po[0]), short(g, po[1])))
        trs = "\n".join(f"<tr><td>{escape(short(g, uri))}</td><td>{escape(short(g, p))}</td><td>{cell(g, o)}</td></tr>" for p, o in triples)
        csv_rows = [(short(g, uri), short(g, p), short(g, o)) for p, o in triples]
        all_rows += csv_rows
        with open(CSV_DIR / f"{xml_id}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["subject", "predicate", "object"])
            w.writerows(csv_rows)
        blocks.append(
            f'<details class="item" id="item-{xml_id}" data-kind="{key}">\n'
            f'<summary><span class="ent {key}">{kind_label}</span> <h4>{escape(lbl)}</h4> <span class="triple-count">{len(triples)} triples</span></summary>\n'
            f'<p class="item-links"><a href="resource/{segment_path(uri)}/"><code>{escape(short(g, uri))}</code></a>'
            f' <a class="csv" href="output/items/{xml_id}.csv" download>CSV</a></p>\n'
            f'<div class="table-wrap"><table class="triples">\n<thead><tr><th>Subject</th><th>Predicate</th><th>Object</th></tr></thead>\n'
            f'<tbody>\n{trs}\n</tbody></table></div>\n</details>')
    with open(ROOT / "output" / "items-description.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["subject", "predicate", "object"])
        w.writerows(all_rows)
    filters = ['<button type="button" class="chip active" data-filter="all">All</button>'] + [
        f'<button type="button" class="chip" data-filter="{k}">{lab}</button>'
        for k, lab, _ in KINDS.values()]
    items = (f'<div class="filters" role="group" aria-label="Filter by type">{"".join(filters)}'
             f'<button type="button" class="chip" id="toggle-items">Open all</button>'
             f'<a class="csv" href="output/items-description.csv" download>All triples (CSV)</a></div>\n' + "\n".join(blocks))

    html = PAGE.read_text(encoding="utf-8")
    html = replace_block(html, "URIS", uris)
    html = replace_block(html, "ITEMS", items)
    PAGE.write_text(html, encoding="utf-8", newline="\n")
    print(f"{len(entities)} entities, {len(support)} supporting resources, {len(all_rows)} triples described")


if __name__ == "__main__":
    main()
