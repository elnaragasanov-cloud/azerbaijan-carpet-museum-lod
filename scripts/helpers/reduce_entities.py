"""Reduce the TEI document to the core entities of the project.

Every entity description (person, org, place, object, event, category, bibl in the
standOff / classDecl) whose xml:id is not in KEEP is removed, together with every pointer
to it: names in the text that point to a removed entity are turned back into plain text,
pointers in the standOff lose the removed target, relations left without an active or
passive side are deleted. The bibliography (biblStruct) and the citations are kept.

Usage: py scripts/helpers/reduce_entities.py tei/carpet-museum.xml
"""
import sys

from lxml import etree

TEI = "http://www.tei-c.org/ns/1.0"
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"
NS = {"t": TEI}

KEEP = {
    # people
    "karimov", "janz",
    # organisations
    "ancm", "shusha-museum",
    # places
    "baku", "juma-mosque", "museum-center", "new-building", "shusha",
    # objects and collections
    "ancm-collection", "shusha-carpets", "ajdahali", "lampa",
    # events
    "ev-foundation", "ev-move-1992", "ev-opening-2014", "ev-shusha-evacuation",
    # concepts
    "azerbaijani-carpet", "grp-karabakh", "carpet-weaving",
}
# not entities: concept schemes, the encoded document itself, the encoder
STRUCTURAL = {"karimov-classification", "subjects", "wikipedia-page", "encoder"}
ENTITY_TAGS = {"person", "org", "place", "object", "event", "category", "bibl", "taxonomy"}
NAME_TAGS = {"persName", "orgName", "placeName", "objectName", "rs", "term", "name"}
POINTER_ELEMENTS = {"catRef", "ptr", "ref"}


def local(el):
    return etree.QName(el).localname


def unwrap(el):
    """Replace an element with its content, keeping text and tail."""
    parent = el.getparent()
    prev = el.getprevious()

    def add_text(text):
        nonlocal prev
        if not text:
            return
        if prev is not None:
            prev.tail = (prev.tail or "") + text
        else:
            parent.text = (parent.text or "") + text

    add_text(el.text)
    idx = parent.index(el)
    children = list(el)
    for i, c in enumerate(children):
        parent.insert(idx + i, c)
    tail = el.tail
    if children:
        prev = children[-1]
    add_text(tail)
    el.tail = None
    parent.remove(el)


def main(path):
    tree = etree.parse(path)
    root = tree.getroot()
    in_body = set(root.iterfind(".//t:text//*", NS))

    # 1. remove entity descriptions outside the core
    removed = set()
    for el in list(root.iter()):
        if not isinstance(el.tag, str) or local(el) not in ENTITY_TAGS:
            continue
        xid = el.get(XML_ID)
        if xid is None or xid in KEEP or xid in STRUCTURAL:
            continue
        if local(el) == "bibl" and el.getparent() is not None and local(el.getparent()) == "listBibl" \
                and el.getparent().get("type") != "mentioned-works":
            continue
        # a removed category may contain kept sub-categories: lift them up
        for sub in el.findall("t:category", NS):
            if any(d.get(XML_ID) in KEEP for d in sub.iter()):
                el.addprevious(sub)
        removed.add(xid)
        for d in el.iter():
            if d.get(XML_ID):
                removed.add(d.get(XML_ID))
        el.getparent().remove(el)
    removed -= KEEP

    # empty taxonomies go too
    for tax in root.iterfind(".//t:taxonomy", NS):
        if tax.find("t:category", NS) is None:
            removed.add(tax.get(XML_ID))
            tax.getparent().remove(tax)

    # 2. pointers to removed entities
    stats = {"unwrapped": 0, "attr": 0, "relations": 0, "pointers": 0}
    for el in list(root.iter()):
        if not isinstance(el.tag, str) or el.getparent() is None and el is not root:
            continue
        for attr, value in list(el.attrib.items()):
            tokens = value.split()
            if not tokens or not all(t.startswith("#") for t in tokens):
                continue
            kept = [t for t in tokens if t[1:] not in removed]
            if kept == tokens:
                continue
            if kept:
                el.set(attr, " ".join(kept))
                stats["attr"] += 1
                continue
            name = local(el)
            if name == "relation":
                el.getparent().remove(el)
                stats["relations"] += 1
                break
            if name in POINTER_ELEMENTS:
                el.getparent().remove(el)
                stats["pointers"] += 1
                break
            if el in in_body and name in NAME_TAGS:
                unwrap(el)
                stats["unwrapped"] += 1
                break
            del el.attrib[attr]
            stats["attr"] += 1

    # 3. relations with a side that lost all its members were removed above;
    #    remove relations whose active/passive pair is now incomplete
    for rel in root.iterfind(".//t:relation", NS):
        if rel.get("mutual") is None and (rel.get("active") is None or rel.get("passive") is None):
            rel.getparent().remove(rel)
            stats["relations"] += 1

    # 4. check: no pointer to a missing id
    ids = {e.get(XML_ID) for e in root.iter() if isinstance(e.tag, str) and e.get(XML_ID)}
    dangling = set()
    for e in root.iter():
        if not isinstance(e.tag, str):
            continue
        for v in e.attrib.values():
            for t in v.split():
                if t.startswith("#") and t[1:] not in ids:
                    dangling.add(t)

    tree.write(path, encoding="UTF-8", xml_declaration=True)
    print("removed ids:", len(removed))
    print(stats)
    print("dangling pointers:", sorted(dangling) or "none")


if __name__ == "__main__":
    main(sys.argv[1])
