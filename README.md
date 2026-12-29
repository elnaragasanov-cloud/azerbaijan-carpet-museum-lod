# Azerbaijan National Carpet Museum as Linked Open Data

LODLAM project for the course **Information Science and Cultural Heritage** (University of Bologna, a.y. 2025–2026,
Prof. Marilena Daquino and Prof. Francesca Tomasi).

Starting from the English Wikipedia page [Azerbaijan Carpet Museum](https://en.wikipedia.org/wiki/Azerbaijan_Carpet_Museum)
(revision 1378031691), the project creates structured data about the museum, its collection, people, places, events and sources.

**Project website:** https://elnaragasanov-cloud.github.io/azerbaijan-carpet-museum-lod/

## Contents

| Path | Content |
|---|---|
| `index.html` | Home: about the project, project description, selected entities (published with GitHub Pages) |
| `knowledge-organization.html` | theoretical model, conceptual model, entities, metadata analysis and alignment |
| `knowledge-representation.html` | E/R model, URI production, items description, TEI encoding, RDF production |
| `contacts.html` | contacts |
| `source/wikitext.txt` | source of the Wikipedia page |
| `models/theoretical-model.svg` | theoretical model (entities as circles) |
| `models/conceptual-model-graffoo.svg` | conceptual model (Graffoo) |
| `models/er-model.svg` | E/R model (Chen notation) |
| `tei/carpet-museum.xml` | TEI document: text, annotated entities, standOff descriptions reconciled with authority files, relations |
| `xslt/tei2html.xsl`, `scripts/tei2html.py` | TEI → HTML transformation → `output/carpet-museum.html` |
| `scripts/tei2rdf.py` | TEI → RDF transformation → `output/carpet-museum.ttl` / `.jsonld` / `.rdf` |
| `queries/*.rq`, `scripts/run_queries.py` | example SPARQL queries |
| `scripts/build_resources.py` | makes the URIs dereferenceable: a page and a Turtle file for every resource in `resource/`, and the data of the knowledge graph (`output/graph.json`) |
| `resource/` | one page per URI of the dataset (e.g. `resource/person/karimov/`) |
| `js/graph.js` | the interactive knowledge graph shown on the Knowledge Representation page |
| `scripts/build_pages.py` | writes the URI list and the items description of the Knowledge Representation page, and the CSV files in `output/items/` |
| `scripts/helpers/` | helpers: bibliography extraction from the wikitext, drawing of the diagrams |

## Rebuild

```bash
pip install lxml rdflib
python scripts/tei2html.py
python scripts/tei2rdf.py
python scripts/run_queries.py
python scripts/build_pages.py
python scripts/build_resources.py
```

## Licence

The text of Wikipedia is reused under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); the encoding and the data are released under the same licence.
