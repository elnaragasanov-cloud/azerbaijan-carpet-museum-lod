"""Make the URIs of the dataset dereferenceable, and write the data of the knowledge graph.

For every resource https://…/resource/<type>/<id> of the RDF dataset it writes
* resource/<type>/<id>/index.html  - a web page with the statements about the resource
  (outgoing and incoming), its external links and the same data embedded as JSON-LD;
* resource/<type>/<id>.ttl         - the description of the resource in Turtle;
and also
* resource/index.html              - the list of all the resources, grouped by type;
* output/graph.json                - nodes and links for the interactive graph.

GitHub Pages answers a request for …/resource/person/karimov with a redirect to
…/resource/person/karimov/, so the URIs of the dataset open these pages.

Usage:  python scripts/build_resources.py      (after scripts/tei2rdf.py)
"""
import json
import shutil
from collections import defaultdict
from html import escape
from pathlib import Path

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SKOS

from build_pages import BASE, KINDS, ROOT, TTL, core_entities, label_of, short

OUT = ROOT / "resource"
SITE = "https://elnaragasanov-cloud.github.io/azerbaijan-carpet-museum-lod/"

# URI segment -> (label of the type, CSS class of the entity colour)
SEGMENTS = {
    "organization": ("Organisation", "org"),
    "person": ("Person", "person"),
    "place": ("Place", "place"),
    "object": ("Object / collection", "object"),
    "event": ("Event", "event"),
    "concept": ("Concept", "concept"),
    "scheme": ("Concept scheme", "concept"),
    "timespan": ("Time-span", "date"),
    "work": ("Source document", "work"),
    "bibl": ("Bibliographic resource", "work"),
}

NAV = [("index.html", "Home"), ("knowledge-organization.html", "Knowledge Organization"),
       ("knowledge-representation.html", "Knowledge Representation"), ("contacts.html", "Contacts")]


AUTHORITIES = [("wikidata.org/entity/", "Wikidata", "auth-wikidata"), ("viaf.org/viaf/", "VIAF", "auth-viaf"),
               ("id.loc.gov/authorities/names/", "LC", ""), ("id.loc.gov/authorities/subjects/", "LCSH", ""),
               ("d-nb.info/gnd/", "GND", ""), ("geonames.org/", "GeoNames", ""), ("vocab.getty.edu/aat/", "AAT", "auth-aat")]


def authority(uri):
    """(label, css class) of a link to an authority file, e.g. ("VIAF 39812506", "auth-viaf")."""
    u = str(uri)
    for marker, name, css in AUTHORITIES:
        if marker in u:
            return f"{name} {u.split(marker, 1)[1].strip('/').split('/')[0]}", css
    return u, ""


def local(uri):
    return str(uri)[len(BASE):]


def is_res(node):
    return isinstance(node, URIRef) and str(node).startswith(BASE)


def page(root, title, body, head_extra=""):
    nav = "\n".join(f'      <a href="{root}{href}"{" aria-current=\"page\"" if href.startswith("knowledge-representation") else ""}>{lab}</a>'
                    for href, lab in NAV)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <link rel="stylesheet" href="{root}css/style.css">
{head_extra}</head>
<body>
  <header class="site-header">
    <a class="brand" href="{root}index.html">Azerbaijan National Carpet Museum <span>· LOD project</span></a>
    <nav aria-label="Main">
{nav}
    </nav>
  </header>
  <main class="wrap">
{body}
  </main>
  <footer class="site-footer">
    <p>Azerbaijan National Carpet Museum – Linked Open Data Project · Information Science &amp; Cultural Heritage, University of Bologna</p>
  </footer>
</body>
</html>
"""


def description(g, uri):
    """The triples of a resource, with the blank nodes it points to (its concise bounded description)."""
    sub = Graph()
    for prefix, ns in g.namespaces():
        sub.bind(prefix, ns, override=True, replace=True)
    sub.bind("res", BASE)
    todo, seen = [uri], set()
    while todo:
        s = todo.pop()
        if s in seen:
            continue
        seen.add(s)
        for p, o in g.predicate_objects(s):
            sub.add((s, p, o))
            if isinstance(o, BNode):
                todo.append(o)
    return sub


def value_html(g, node, root, label=True):
    if isinstance(node, Literal):
        text = escape(str(node))
        if node.language:
            text += f' <small>@{node.language}</small>'
        elif node.datatype:
            text += f' <small>{escape(g.namespace_manager.normalizeUri(node.datatype))}</small>'
        return text
    if isinstance(node, BNode):
        parts = [f"{escape(short(g, p))} {value_html(g, o, root)}" for p, o in
                 sorted(g.predicate_objects(node), key=lambda x: (x[0] != RDF.type, str(x[0])))]
        return "[ " + " ; ".join(parts) + " ]"
    if is_res(node):
        lab = escape(label_of(g, node)) if label else ""
        return f'<a href="{root}resource/{local(node)}/">{lab or "res:" + escape(local(node))}</a> <code class="res-id">res:{escape(local(node))}</code>'
    qn = short(g, node)
    known = next(iter(g.objects(node, RDFS.label)), None)  # external entities of the indirect relations
    if known:
        return f'<a href="{escape(str(node))}">{escape(str(known))}</a> <code class="res-id">{escape(qn)}</code>'
    return f'<a href="{escape(str(node))}">{escape(qn)}</a>'


def main():
    g = Graph().parse(TTL)
    g.bind("geo", "http://www.w3.org/2003/01/geo/wgs84_pos#", override=True, replace=True)
    resources = sorted({x for t in g for x in (t[0], t[2]) if is_res(x)}, key=str)

    core = {}
    for xml_id, el in core_entities():
        key, kind_label, segment = KINDS[el]
        core[URIRef(BASE + f"{segment}/{xml_id}")] = key

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    incoming = defaultdict(list)
    for s, p, o in g:
        if is_res(o) and (is_res(s)):
            incoming[o].append((s, p))

    by_type = defaultdict(list)
    for uri in resources:
        path = local(uri)
        segment = path.split("/")[0]
        type_label, css = SEGMENTS[segment]
        lbl = label_of(g, uri)
        by_type[segment].append((lbl, uri))
        root = "../" * (path.count("/") + 2)

        types = [o for o in g.objects(uri, RDF.type)]
        same = [o for p in (OWL.sameAs, SKOS.exactMatch) for o in g.objects(uri, p)]
        out_rows = [(p, o) for p, o in g.predicate_objects(uri)]
        out_rows.sort(key=lambda po: (po[0] != RDF.type, short(g, po[0]), str(po[1])))
        out_html = "\n".join(f"<tr><td><code>{escape(short(g, p))}</code></td><td>{value_html(g, o, root)}</td></tr>" for p, o in out_rows)
        in_rows = sorted(incoming.get(uri, []), key=lambda sp: (short(g, sp[1]), label_of(g, sp[0])))
        in_html = "\n".join(f"<tr><td>{value_html(g, s, root)}</td><td><code>{escape(short(g, p))}</code></td></tr>" for s, p in in_rows)

        sub = description(g, uri)
        (OUT / f"{path}.ttl").parent.mkdir(parents=True, exist_ok=True)
        sub.serialize(OUT / f"{path}.ttl", format="turtle", encoding="utf-8")
        jsonld = sub.serialize(format="json-ld", indent=1).replace("</", "<\\/")

        chips = " ".join(f'<a class="auth" href="{escape(str(t))}">{escape(short(g, t))}</a>' for t in types)
        same_html = " ".join(f'<a class="auth {authority(o)[1]}" href="{escape(str(o))}">{escape(authority(o)[0])}</a>' for o in same) or '<span class="no-auth">none: the resource is described only in this dataset</span>'
        core_note = ('<p class="note">One of the <a href="' + root + 'index.html#selected-entities">20 selected entities</a> of the project. '
                     f'See also its <a href="{root}knowledge-representation.html#item-{path.split("/")[-1]}">items description</a>.</p>') if uri in core else ""
        body = f"""    <div class="page-head resource-head">
      <p class="kicker"><span class="ent {css}">{type_label}</span></p>
      <h1>{escape(lbl)}</h1>
      <p class="uri"><code>{escape(str(uri))}</code></p>
      <p class="auths">{chips}</p>
{core_note}    </div>

    <section>
      <h2>Same entity elsewhere</h2>
      <p class="auths">{same_html}</p>
    </section>

    <section>
      <h2>Statements <span class="count">{len(out_rows)}</span></h2>
      <div class="table-wrap"><table class="triples res-table">
        <thead><tr><th>Property</th><th>Value</th></tr></thead>
        <tbody>
{out_html}
        </tbody>
      </table></div>
    </section>
""" + (f"""
    <section>
      <h2>Referenced by <span class="count">{len(in_rows)}</span></h2>
      <div class="table-wrap"><table class="triples res-table">
        <thead><tr><th>Resource</th><th>Property</th></tr></thead>
        <tbody>
{in_html}
        </tbody>
      </table></div>
    </section>
""" if in_rows else "") + f"""
    <section>
      <h2>Data</h2>
      <div class="actions">
        <a class="btn" href="../{path.split('/')[-1]}.ttl">This resource in Turtle</a>
        <a class="btn ghost" href="{root}output/carpet-museum.ttl">Whole dataset (Turtle)</a>
        <a class="btn ghost" href="{root}resource/">All resources</a>
        <a class="btn ghost" href="{root}knowledge-representation.html#graph">Knowledge graph</a>
      </div>
      <p class="note">The page also contains the same description as JSON-LD, for machines.</p>
    </section>"""
        head = f'  <link rel="alternate" type="text/turtle" href="../{path.split("/")[-1]}.ttl">\n  <script type="application/ld+json">\n{jsonld}\n  </script>\n'
        target = OUT / path / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page(root, f"{lbl} – {type_label} – Azerbaijan National Carpet Museum LOD", body, head), encoding="utf-8", newline="\n")

    # ------------------------------------------------------------ list of resources
    groups = []
    for segment in SEGMENTS:
        if segment not in by_type:
            continue
        type_label, css = SEGMENTS[segment]
        lis = "\n".join(f'        <li><a href="{local(u)}/">{escape(lbl)}</a> <code class="res-id">res:{escape(local(u))}</code></li>'
                        for lbl, u in sorted(by_type[segment], key=lambda x: x[0].lower()))
        groups.append(f'    <section>\n      <h2><span class="ent {css}">{type_label}</span> <span class="count">{len(by_type[segment])}</span></h2>\n'
                      f'      <ul class="res-list">\n{lis}\n      </ul>\n    </section>')
    body = f"""    <div class="page-head">
      <p class="kicker">Linked Open Data Project — URIs</p>
      <h1>Resources of the dataset</h1>
      <p class="lede">All the {len(resources)} resources identified by a URI in <code>{BASE}</code>.
        Every URI opens a page with the description of the resource; the same description is available in Turtle.</p>
    </div>
""" + "\n".join(groups)
    (OUT / "index.html").write_text(page("../", "Resources – Azerbaijan National Carpet Museum LOD", body), encoding="utf-8", newline="\n")

    # ------------------------------------------------------------ graph data
    nodes, links = [], []
    for uri in resources:
        path = local(uri)
        segment = path.split("/")[0]
        if uri in core:
            group = core[uri]
        elif segment == "bibl" or (segment == "person" and uri not in core):
            group = "source"
        else:
            group = {"event": "event", "timespan": "date", "scheme": "concept", "work": "work"}.get(segment, segment)
        external = [{"label": authority(o)[0], "href": str(o)} for p in (OWL.sameAs, SKOS.exactMatch) for o in g.objects(uri, p)]
        nodes.append({"id": path, "label": label_of(g, uri), "type": SEGMENTS[segment][0], "group": group,
                      "core": uri in core, "same": external})
    for s, p, o in g:
        if is_res(s) and is_res(o) and p != RDF.type:
            links.append({"source": local(s), "target": local(o), "label": short(g, p)})
    links.sort(key=lambda l: (l["source"], l["label"], l["target"]))
    (ROOT / "output" / "graph.json").write_text(json.dumps({"nodes": nodes, "links": links}, ensure_ascii=False, indent=1),
                                               encoding="utf-8", newline="\n")
    print(f"{len(resources)} resource pages, {len(nodes)} graph nodes, {len(links)} graph links")


if __name__ == "__main__":
    main()
