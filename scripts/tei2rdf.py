"""Transform the TEI document into an RDF dataset (Turtle, JSON-LD and RDF/XML).

Usage:  py scripts/tei2rdf.py
Input:  tei/carpet-museum.xml
Output: output/carpet-museum.ttl, output/carpet-museum.jsonld, output/carpet-museum.rdf

How the TEI is read
-------------------
* every entity of the <standOff> (person, org, place, object, event, category,
  taxonomy, bibl, biblStruct) becomes a resource with a URI built from its xml:id;
* its class depends on the TEI element (and on @type), see CLASSES below;
* names, dates, coordinates, descriptions become literals;
* <idno> elements become owl:sameAs (entities) or skos:exactMatch (concepts) links
  to Wikidata, VIAF, Library of Congress, GND, GeoNames and Getty;
* every <relation> of the <listRelation> becomes one triple per (active, passive) pair:
  its @ref is a prefixed property, expanded with the <listPrefixDef> of the header;
* the shortcut "object crm:P23_transferred_title_from donor" is expanded into a
  CIDOC-CRM acquisition event (crm:E8_Acquisition), as required by the ontology;
* the Wikipedia article (fabio:WebPage) cites every reference (cito:cites) and
  mentions every entity annotated in the text (schema:mentions).
"""
import re
import unicodedata
from collections import Counter
from pathlib import Path

from lxml import etree
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, FOAF, OWL, RDF, RDFS, SKOS, XSD

ROOT = Path(__file__).resolve().parent.parent
TEI_FILE = ROOT / "tei" / "carpet-museum.xml"
OUT = ROOT / "output"

BASE = "https://elnaragasanov-cloud.github.io/azerbaijan-carpet-museum-lod/resource/"
T = "{http://www.tei-c.org/ns/1.0}"
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"
NS = {"t": "http://www.tei-c.org/ns/1.0"}

CRM = Namespace("http://www.cidoc-crm.org/cidoc-crm/")
SCHEMA = Namespace("https://schema.org/")
EDM = Namespace("http://www.europeana.eu/schemas/edm/")
WD = Namespace("http://www.wikidata.org/entity/")
WDT = Namespace("http://www.wikidata.org/prop/direct/")
FABIO = Namespace("http://purl.org/spar/fabio/")
CITO = Namespace("http://purl.org/spar/cito/")
PRISM = Namespace("http://prismstandard.org/namespaces/basic/2.0/")
WGS = Namespace("http://www.w3.org/2003/01/geo/wgs84_pos#")
RES = Namespace(BASE)

# URI path segment for each kind of TEI entity
SEGMENT = {"person": "person", "org": "organization", "place": "place", "object": "object",
           "event": "event", "category": "concept", "taxonomy": "scheme", "bibl": "work", "biblStruct": "bibl"}

# rdf:type of each entity: (TEI element, @type) -> classes; None = any @type
CLASSES = {
    ("person", None): [FOAF.Person, EDM.Agent, CRM.E21_Person],
    ("org", None): [FOAF.Organization, EDM.Agent, CRM.E74_Group],
    ("org", "museum"): [SCHEMA.Museum],
    ("place", None): [EDM.Place, CRM.E53_Place],
    ("place", "building"): [SCHEMA.LandmarksOrHistoricalBuildings],
    ("place", "city"): [SCHEMA.City],
    ("place", "country"): [SCHEMA.Country],
    ("object", None): [EDM.ProvidedCHO, CRM["E22_Human-Made_Object"]],
    ("object", "collection"): [CRM.E78_Curated_Holding],
    ("event", None): [EDM.Event],
    ("event", "formation"): [CRM.E66_Formation],
    ("event", "move"): [CRM.E9_Move],
    ("event", "exhibition"): [SCHEMA.ExhibitionEvent, CRM.E7_Activity],
    ("event", "conference"): [SCHEMA.Event, CRM.E7_Activity],
    ("event", "celebration"): [SCHEMA.Event, CRM.E7_Activity],
    ("event", "tournament"): [SCHEMA.Event, CRM.E7_Activity],
    ("event", "programme"): [SCHEMA.Event, CRM.E7_Activity],
    ("event", "decision"): [CRM.E7_Activity],
    ("event", "award"): [CRM.E7_Activity, WD.Q618779],          # Q618779 = award
    ("event", "battle"): [CRM.E5_Event, WD.Q178561],            # Q178561 = battle
    ("event", "revolution"): [CRM.E5_Event],
    ("event", "process"): [CRM.E5_Event],
    ("category", None): [SKOS.Concept],
    ("taxonomy", None): [SKOS.ConceptScheme],
    ("bibl", None): [FABIO.Work],
    ("biblStruct", "journalArticle"): [FABIO.JournalArticle],
    ("biblStruct", "book"): [FABIO.Book],
    ("biblStruct", "webPage"): [FABIO.WebPage],
    ("biblStruct", "newsArticle"): [FABIO.NewspaperArticle],
}
# a collection is not a ProvidedCHO/E22 but a curated holding
COLLECTION_EXCLUDES = {EDM.ProvidedCHO, CRM["E22_Human-Made_Object"]}

AUTHORITY = {
    "Wikidata": "http://www.wikidata.org/entity/{}",
    "VIAF": "http://viaf.org/viaf/{}",
    "LCNAF": "http://id.loc.gov/authorities/names/{}",
    "LCSH": "http://id.loc.gov/authorities/subjects/{}",
    "GND": "https://d-nb.info/gnd/{}",
    "GeoNames": "https://sws.geonames.org/{}/",
    "AAT": "http://vocab.getty.edu/aat/{}",
    "ULAN": "http://vocab.getty.edu/ulan/{}",
}

SYMMETRIC = {SCHEMA.spouse, SCHEMA.relatedTo}


def text(el):
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def date_literal(value):
    """TEI dates (YYYY, YYYY-MM, YYYY-MM-DD) -> typed literals."""
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return Literal(value, datatype=XSD.date)
    if re.fullmatch(r"\d{4}-\d{2}", value):
        return Literal(value, datatype=XSD.gYearMonth)
    if re.fullmatch(r"\d{4}", value):
        return Literal(value, datatype=XSD.gYear)
    return Literal(value)


CYRILLIC = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
                    ["a", "b", "v", "g", "d", "e", "yo", "zh", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t",
                     "u", "f", "kh", "ts", "ch", "sh", "shch", "", "y", "", "e", "yu", "ya"]))
CYRILLIC.update({"ə": "a", "ı": "i", "ø": "oe", "æ": "ae", "ß": "ss"})


def slug(s):
    """URI-safe identifier of a name: Cyrillic and Azerbaijani letters are transliterated, accents dropped."""
    s = "".join(CYRILLIC.get(c, c) for c in s.lower())
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    out = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    assert out, f"empty identifier for {s!r}"
    return out


class TeiToRdf:
    def __init__(self, tei_path):
        self.doc = etree.parse(str(tei_path))
        self.g = Graph()
        for p, ns in [("crm", CRM), ("schema", SCHEMA), ("edm", EDM), ("wd", WD), ("wdt", WDT), ("fabio", FABIO),
                      ("cito", CITO), ("prism", PRISM), ("geo", WGS), ("foaf", FOAF), ("dcterms", DCTERMS),
                      ("skos", SKOS), ("owl", OWL), ("res", RES)]:
            self.g.bind(p, ns, override=True, replace=True)
        self.prefixes = {pd.get("ident"): pd.get("replacementPattern").replace("$1", "")
                         for pd in self.doc.iterfind(".//t:prefixDef", namespaces=NS)}
        self.ids = {el.get(XML_ID): el for el in self.doc.iter() if isinstance(el.tag, str) and el.get(XML_ID)}
        self.museum = self.uri("ancm")
        self.page = self.uri("wikipedia-page")

    # ---------------------------------------------------------------- helpers
    def uri(self, xml_id):
        if xml_id.startswith("http"):  # external entity, e.g. of Wikidata
            return URIRef(xml_id)
        el = self.ids[xml_id.lstrip("#")]
        return RES[f"{SEGMENT[etree.QName(el).localname]}/{xml_id.lstrip('#')}"]

    def expand(self, curie):
        prefix, local = curie.split(":", 1)
        return URIRef(self.prefixes[prefix] + local)

    def add_types(self, node, el):
        kind, typ = etree.QName(el).localname, el.get("type")
        classes = list(CLASSES.get((kind, None), [])) + list(CLASSES.get((kind, typ), []))
        if kind == "object" and typ == "collection":
            classes = [c for c in classes if c not in COLLECTION_EXCLUDES]
        for c in classes:
            self.g.add((node, RDF.type, c))

    def add_idnos(self, node, el, concept=False):
        for idno in el.iterfind("t:idno", namespaces=NS):
            typ, val = idno.get("type"), text(idno)
            if typ in AUTHORITY:
                target = URIRef(AUTHORITY[typ].format(val))
                self.g.add((node, SKOS.exactMatch if concept else OWL.sameAs, target))
            elif typ == "URI":
                self.g.add((node, SCHEMA.url, Literal(val, datatype=XSD.anyURI)))
            elif typ == "DOI":
                self.g.add((node, PRISM.doi, Literal(val)))
                self.g.add((node, OWL.sameAs, URIRef("https://doi.org/" + val)))
            elif typ == "ISBN":
                self.g.add((node, PRISM.isbn, Literal(val)))

    # ---------------------------------------------------------------- entities
    def people(self):
        for p in self.doc.iterfind(".//t:listPerson/t:person", namespaces=NS):
            n = self.uri(p.get(XML_ID))
            self.add_types(n, p)
            name = text(p.find("t:persName", NS))
            self.g.add((n, FOAF.name, Literal(name)))
            self.g.add((n, RDFS.label, Literal(name, lang="en")))
            if p.get("sex"):
                self.g.add((n, FOAF.gender, Literal({"M": "male", "F": "female"}[p.get("sex")])))
            occ = p.find("t:occupation", NS)
            if occ is not None:
                self.g.add((n, SCHEMA.jobTitle, Literal(text(occ), lang="en")))
            for tag, date_p, place_p in (("birth", SCHEMA.birthDate, SCHEMA.birthPlace), ("death", SCHEMA.deathDate, SCHEMA.deathPlace)):
                ev = p.find(f"t:{tag}", NS)
                if ev is not None:
                    if ev.get("when"):
                        self.g.add((n, date_p, date_literal(ev.get("when"))))
                    pl = ev.find("t:placeName", NS)
                    if pl is not None and pl.get("ref"):
                        self.g.add((n, place_p, self.uri(pl.get("ref"))))
            self.add_idnos(n, p)

    def orgs(self):
        for o in self.doc.iterfind(".//t:listOrg/t:org", namespaces=NS):
            n = self.uri(o.get(XML_ID))
            self.add_types(n, o)
            names = o.findall("t:orgName", NS)
            self.g.add((n, FOAF.name, Literal(text(names[0]))))
            self.g.add((n, RDFS.label, Literal(text(names[0]), lang="en")))
            for alt in names[1:]:
                self.g.add((n, SKOS.altLabel, Literal(text(alt), lang=alt.get(XML_LANG, "en"))))
            desc = o.find("t:desc", NS)
            if desc is not None:
                self.g.add((n, DCTERMS.description, Literal(text(desc), lang="en")))
            self.add_idnos(n, o)

    def places(self):
        for pl in self.doc.iterfind(".//t:listPlace/t:place", namespaces=NS):
            n = self.uri(pl.get(XML_ID))
            self.add_types(n, pl)
            names = pl.findall("t:placeName", NS)
            self.g.add((n, RDFS.label, Literal(text(names[0]), lang="en")))
            self.g.add((n, SKOS.prefLabel, Literal(text(names[0]), lang="en")))
            for alt in names[1:]:
                self.g.add((n, SKOS.altLabel, Literal(text(alt), lang="en")))
            geo = pl.find("t:location/t:geo", NS)
            if geo is not None:
                lat, lon = text(geo).split()
                self.g.add((n, WGS.lat, Literal(lat, datatype=XSD.decimal)))
                self.g.add((n, WGS.long, Literal(lon, datatype=XSD.decimal)))
            street = pl.find("t:location/t:address/t:street", NS)
            if street is not None:
                self.g.add((n, SCHEMA.address, Literal(text(pl.find("t:location/t:address", NS)))))
            self.add_idnos(n, pl)

    def objects(self):
        for ob in self.doc.iterfind(".//t:listObject/t:object", namespaces=NS):
            oid = ob.get(XML_ID)
            n = self.uri(oid)
            self.add_types(n, ob)
            title = text(ob.find("t:objectIdentifier/t:objectName", NS))
            self.g.add((n, DCTERMS.title, Literal(title, lang="en")))
            self.g.add((n, RDFS.label, Literal(title, lang="en")))
            self.add_idnos(n, ob.find("t:objectIdentifier", NS))
            phys = ob.find("t:physDesc", NS)
            if phys is not None:
                self.g.add((n, DCTERMS.description, Literal(text(phys), lang="en")))
            od = ob.find("t:history/t:origin/t:origDate", NS)
            if od is not None:
                self.g.add((n, DCTERMS.created, Literal(text(od), lang="en")))
                if od.get("when"):
                    self.g.add((n, SCHEMA.dateCreated, date_literal(od.get("when"))))
                if od.get("notBefore") or od.get("when"):
                    # EDM: the period of creation is an edm:TimeSpan with a begin and an end
                    ts = RES[f"timespan/{oid}"]
                    self.g.add((n, DCTERMS.temporal, ts))
                    self.g.add((ts, RDF.type, EDM.TimeSpan))
                    self.g.add((ts, SKOS.prefLabel, Literal(text(od), lang="en")))
                    self.g.add((ts, EDM.begin, date_literal(od.get("notBefore") or od.get("when"))))
                    self.g.add((ts, EDM.end, date_literal(od.get("notAfter") or od.get("when"))))
            op = ob.find("t:history/t:origin/t:origPlace/t:placeName", NS)
            if op is not None and op.get("ref"):
                self.g.add((n, SCHEMA.locationCreated, self.uri(op.get("ref"))))
            elif op is not None:
                # a place that is not one of the project's entities: anonymous schema:Place with its name
                pl = BNode()
                self.g.add((n, SCHEMA.locationCreated, pl))
                self.g.add((pl, RDF.type, SCHEMA.Place))
                self.g.add((pl, SCHEMA.name, Literal(text(op), lang="en")))
            acq = ob.find("t:history/t:acquisition", NS)
            if acq is not None:
                a = self.acquisition(oid)
                self.g.add((a, DCTERMS.description, Literal(text(acq), lang="en")))
                if acq.get("when"):
                    self.g.add((a, DCTERMS.date, date_literal(acq.get("when"))))
            note = ob.find("t:note", NS)
            if note is not None:
                self.g.add((n, DCTERMS.description, Literal(text(note), lang="en")))

    def acquisition(self, object_id):
        """CIDOC-CRM acquisition event of an object: it transfers the title to the museum."""
        a = RES[f"event/acquisition-{object_id}"]
        if (a, RDF.type, CRM.E8_Acquisition) not in self.g:
            obj = self.uri(object_id)
            self.g.add((a, RDF.type, CRM.E8_Acquisition))
            self.g.add((a, RDF.type, EDM.Event))
            self.g.add((a, RDFS.label, Literal(f"Acquisition of the {self.g.value(obj, RDFS.label)}", lang="en")))
            self.g.add((a, CRM.P24_transferred_title_of, obj))
            self.g.add((a, CRM.P22_transferred_title_to, self.museum))
        return a

    def events(self):
        for ev in self.doc.iterfind(".//t:listEvent/t:event", namespaces=NS):
            n = self.uri(ev.get(XML_ID))
            self.add_types(n, ev)
            self.g.add((n, RDFS.label, Literal(text(ev.find("t:label", NS)), lang="en")))
            if ev.get("when"):
                self.g.add((n, DCTERMS.date, date_literal(ev.get("when"))))
            if ev.get("from"):
                self.g.add((n, SCHEMA.startDate, date_literal(ev.get("from"))))
                self.g.add((n, SCHEMA.endDate, date_literal(ev.get("to"))))
            self.add_idnos(n, ev)

    def concepts(self):
        for tax in self.doc.iterfind(".//t:classDecl/t:taxonomy", namespaces=NS):
            scheme = self.uri(tax.get(XML_ID))
            self.add_types(scheme, tax)
            self.g.add((scheme, RDFS.label, Literal(text(tax.find("t:bibl", NS)), lang="en")))
            for cat in tax.iter(f"{T}category"):
                c = self.uri(cat.get(XML_ID))
                self.add_types(c, cat)
                label = text(cat.find("t:catDesc/t:term", NS))
                self.g.add((c, SKOS.prefLabel, Literal(label, lang="en")))
                self.g.add((c, SKOS.inScheme, scheme))
                parent = cat.getparent()
                if etree.QName(parent).localname == "category":
                    p = self.uri(parent.get(XML_ID))
                    self.g.add((c, SKOS.broader, p))
                    self.g.add((p, SKOS.narrower, c))
                else:
                    self.g.add((c, SKOS.topConceptOf, scheme))
                    self.g.add((scheme, SKOS.hasTopConcept, c))
                self.add_idnos(c, cat.find("t:catDesc", NS), concept=True)

    def works(self):
        for b in self.doc.iterfind(".//t:listBibl[@type='mentioned-works']/t:bibl", namespaces=NS):
            n = self.uri(b.get(XML_ID))
            self.add_types(n, b)
            title = text(b.find("t:title", NS))
            self.g.add((n, DCTERMS.title, Literal(title, lang="en")))
            label = f"{title} (Wikipedia article)" if b.get(XML_ID) == "wikipedia-page" else title
            self.g.add((n, RDFS.label, Literal(label, lang="en")))
            if b.find("t:title", NS).get("level") == "j":
                self.g.add((n, RDF.type, FABIO.Journal))
            self.add_idnos(n, b)
        # the Wikipedia article itself
        self.g.add((self.page, RDF.type, FABIO.WebPage))
        self.g.add((self.page, RDF.type, SCHEMA.WebPage))
        self.g.add((self.page, DCTERMS.license, URIRef("https://creativecommons.org/licenses/by-sa/4.0/")))
        rev = text(self.doc.find(".//t:sourceDesc//t:idno[@type='revision']", NS))
        self.g.add((self.page, SCHEMA.version, Literal(rev)))

    def bibliography(self):
        sites = {}
        for bs in self.doc.iterfind(".//t:listBibl[@type='references']/t:biblStruct", namespaces=NS):
            n = self.uri(bs.get(XML_ID))
            self.add_types(n, bs)
            self.g.add((self.page, CITO.cites, n))
            title_el = bs.find("t:analytic/t:title", NS)
            if title_el is None:
                title_el = bs.find("t:monogr/t:title", NS)
            lang = title_el.get(XML_LANG, "en")
            self.g.add((n, DCTERMS.title, Literal(text(title_el), lang=lang)))
            self.g.add((n, RDFS.label, Literal(text(title_el), lang=lang)))
            for i, au in enumerate(bs.iterfind(".//t:author", namespaces=NS)):
                if au.get("ref"):
                    person = self.uri(au.get("ref"))
                else:  # authors of news articles are not in the listPerson: minted here
                    name = f"{text(au.find('.//t:forename', NS))} {text(au.find('.//t:surname', NS))}"
                    person = RES[f"person/{slug(name)}"]
                    self.g.add((person, RDF.type, FOAF.Person))
                    self.g.add((person, FOAF.name, Literal(name)))
                    lang_tag = "ru" if re.search("[а-яА-ЯёЁ]", name) else "en"
                    self.g.add((person, RDFS.label, Literal(name, lang=lang_tag)))
                self.g.add((n, DCTERMS.creator, person))
            date = bs.find("t:monogr/t:imprint/t:date", NS)
            if date is not None and date.get("when"):
                self.g.add((n, DCTERMS.issued, date_literal(date.get("when"))))
            analytic = bs.find("t:analytic", NS)
            if analytic is not None:
                self.add_idnos(n, analytic)
                site = text(bs.find("t:monogr/t:title", NS))
                if site and bs.get("type") != "journalArticle":
                    key = slug(site.replace("www.", "").replace(".az", ""))
                    if key not in sites:
                        sites[key] = RES[f"bibl/website-{key}"]
                        self.g.add((sites[key], RDF.type, FABIO.WebSite))
                        self.g.add((sites[key], RDFS.label, Literal(site)))
                    self.g.add((n, FRBR_PART_OF, sites[key]))
            self.add_idnos(n, bs.find("t:monogr", NS))
            for scope in bs.iterfind("t:monogr/t:imprint/t:biblScope", namespaces=NS):
                prop = {"volume": PRISM.volume, "issue": PRISM.issueIdentifier, "page": PRISM.pageRange}[scope.get("unit")]
                self.g.add((n, prop, Literal(text(scope))))

    # ---------------------------------------------------------------- relations
    def relations(self):
        for rel in self.doc.iterfind(".//t:listRelation/t:relation", namespaces=NS):
            prop = self.expand(rel.get("ref"))
            for name in rel.iterfind("t:desc/t:name[@ref]", namespaces=NS):  # external entities get a label
                self.g.add((self.uri(name.get("ref")), RDFS.label, Literal(text(name), lang="en")))
            if rel.get("mutual"):
                members = rel.get("mutual").split()
                for a in members:
                    for b in members:
                        if a != b:
                            self.g.add((self.uri(a), prop, self.uri(b)))
                continue
            for a in rel.get("active").split():
                for p in rel.get("passive").split():
                    s, o = self.uri(a), self.uri(p)
                    if prop == CRM.P23_transferred_title_from:
                        # shortcut in the TEI: object -> previous owner; in RDF: acquisition event
                        self.g.add((self.acquisition(a.lstrip("#")), prop, o))
                    else:
                        self.g.add((s, prop, o))

    def mentions(self):
        """The article mentions every entity annotated in its text."""
        body = self.doc.find(".//t:text/t:body", NS)
        for el in body.iter():
            ref = el.get("ref") if isinstance(el.tag, str) else None
            if ref and ref.startswith("#"):
                self.g.add((self.page, SCHEMA.mentions, self.uri(ref)))

    def run(self):
        self.people(); self.orgs(); self.places(); self.objects(); self.events()
        self.concepts(); self.works(); self.bibliography(); self.relations(); self.mentions()
        return self.g


FRBR_PART_OF = URIRef("http://purl.org/vocab/frbr/core#partOf")


def main():
    g = TeiToRdf(TEI_FILE).run()
    g.bind("frbr", Namespace("http://purl.org/vocab/frbr/core#"))
    OUT.mkdir(exist_ok=True)
    g.serialize(OUT / "carpet-museum.ttl", format="turtle", encoding="utf-8")
    g.serialize(OUT / "carpet-museum.jsonld", format="json-ld", encoding="utf-8", indent=2)
    g.serialize(OUT / "carpet-museum.rdf", format="pretty-xml", encoding="utf-8")

    classes = Counter(g.qname(o) for o in g.objects(None, RDF.type))
    print(f"{len(g)} triples, {len(set(g.subjects()))} subjects")
    print("external links:", sum(1 for _ in g.triples((None, OWL.sameAs, None))) + sum(1 for _ in g.triples((None, SKOS.exactMatch, None))))
    for c, k in classes.most_common():
        print(f"  {k:4d}  {c}")


if __name__ == "__main__":
    main()
