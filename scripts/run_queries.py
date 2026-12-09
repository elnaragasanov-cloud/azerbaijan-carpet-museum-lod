"""Run the example SPARQL queries of the queries/ folder on the RDF dataset.

Usage:  py scripts/run_queries.py
Prints each query result as a table (used in the report).
"""
from pathlib import Path

from rdflib import Graph

ROOT = Path(__file__).resolve().parent.parent


def short(term, g):
    s = str(term)
    try:
        return g.qname(term) if s.startswith("http") else s
    except Exception:
        return s


def main():
    g = Graph().parse(ROOT / "output" / "carpet-museum.ttl")
    for rq in sorted((ROOT / "queries").glob("*.rq")):
        print(f"\n### {rq.name}")
        res = g.query(rq.read_text(encoding="utf-8"))
        print(" | ".join(str(v) for v in res.vars))
        for row in res:
            print(" | ".join("" if v is None else short(v, g) for v in row))


if __name__ == "__main__":
    main()
