# Azerbaijan National Carpet Museum as Linked Open Data

LODLAM project for the course **Information Science and Cultural Heritage** (University of Bologna, a.y. 2025–2026,
Prof. Marilena Daquino and Prof. Francesca Tomasi).

Starting from the English Wikipedia page [Azerbaijan Carpet Museum](https://en.wikipedia.org/wiki/Azerbaijan_Carpet_Museum)
(revision 1378031691), the project creates structured data about the museum, its collection, people, places, events and sources.

**Project website (report):** https://elnaragasanov-cloud.github.io/azerbaijan-carpet-museum-lod/

## Contents

| Path | Content |
|---|---|
| `index.html` | the report (published with GitHub Pages) |
| `source/wikitext.txt` | source of the Wikipedia page |
| `models/theoretical-model.svg` | theoretical model (mind map) |
| `models/conceptual-model-graffoo.svg` | conceptual model (Graffoo) |
| `tei/carpet-museum.xml` | TEI document: text, annotated entities, standOff descriptions reconciled with authority files, relations |
| `xslt/tei2html.xsl`, `scripts/tei2html.py` | TEI → HTML transformation → `output/carpet-museum.html` |
| `scripts/tei2rdf.py` | TEI → RDF transformation → `output/carpet-museum.ttl` / `.jsonld` / `.rdf` |
| `queries/*.rq`, `scripts/run_queries.py` | example SPARQL queries |
| `scripts/helpers/` | helpers: bibliography extraction from the wikitext, drawing of the diagrams |

## Rebuild

```bash
pip install lxml rdflib
python scripts/tei2html.py
python scripts/tei2rdf.py
python scripts/run_queries.py
```

## Licence

The text of Wikipedia is reused under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); the encoding and the data are released under the same licence.
