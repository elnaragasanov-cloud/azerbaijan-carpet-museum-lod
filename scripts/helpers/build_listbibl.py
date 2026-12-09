"""Helper: build the TEI <listBibl> of the article's references from the Wikipedia source.

The Wikipedia page cites 55 distinct sources through {{cite ...}} templates. Instead of
copying them by hand, this script parses the wikitext, de-duplicates the references in
order of first appearance (b01, b02, ...), and writes one <biblStruct> per source between
the markers <!--@LISTBIBL-START@--> and <!--@LISTBIBL-END@--> of the TEI file.
The <ptr type="citation" target="#bNN"/> elements in the TEI body use the same ids.

Usage:  py scripts/helpers/build_listbibl.py source/wikitext.txt tei/carpet-museum.xml
"""
import re
import sys
from datetime import datetime
from xml.sax.saxutils import escape, quoteattr

REF = re.compile(r'<ref(?:\s+name\s*=\s*"?([^">/]+?)"?)?\s*(/>|>(.*?)</ref>)', re.S)
CYRILLIC = re.compile(r"[Ѐ-ӿ]")

# authors that are described in the TEI <listPerson>
KNOWN_AUTHORS = {"Тагиева": "#taghiyeva", "Mozaffari": "#mozaffari", "Barry": "#barry"}
# sources whose "author" field is not a person
NOT_AUTHORS = {"Magazine"}


def field(body, key):
    m = re.search(r"\|\s*" + key + r"\s*=\s*([^|}]*)", body)
    return m.group(1).strip() if m else ""


def iso_date(text):
    text = text.strip()
    for fmt in ("%Y-%m-%d", "%B %d, %Y", "%d %B %Y", "%Y"):
        try:
            d = datetime.strptime(text, fmt)
            return d.strftime("%Y") if fmt == "%Y" else d.strftime("%Y-%m-%d")
        except ValueError:
            pass
    return None


def clean_site(site):
    site = site.replace("&#124;", "|").split("|")[0].strip()
    return site


def collect(text):
    seen, sources = {}, []
    for m in REF.finditer(text):
        body = m.group(3)
        if body is None:
            continue
        url, title = field(body, "url"), field(body, "title")
        key = (url or title).rstrip("/").replace("http://", "https://").replace("www.", "")
        if "doi" in body and "Mozaffari" in body:
            key = "mozaffari"
        if key in seen:
            continue
        seen[key] = f"b{len(seen) + 1:02d}"
        sources.append((seen[key], body))
    return sources


def bibl_struct(bid, body):
    title = field(body, "title")
    url = field(body, "url")
    lang = ' xml:lang="ru"' if CYRILLIC.search(title) else ""
    date_txt = field(body, "date")
    when = iso_date(date_txt) if date_txt else None
    date_el = f'<date when="{when}">{escape(date_txt)}</date>' if when else (f"<date>{escape(date_txt)}</date>" if date_txt else "<date/>")

    authors = []
    for last_key, first_key in (("last", "first"), ("last1", "first1"), ("last2", "first2")):
        last, first = field(body, last_key), field(body, first_key)
        if last and last not in NOT_AUTHORS:
            ref = KNOWN_AUTHORS.get(last)
            ref_attr = f" ref={quoteattr(ref)}" if ref else ""
            authors.append(f"<author{ref_attr}><persName><forename>{escape(first)}</forename> <surname>{escape(last)}</surname></persName></author>")

    i = "        "
    if field(body, "doi"):  # journal article
        doi = field(body, "doi")
        return (f'      <biblStruct xml:id="{bid}" type="journalArticle">\n'
                f"{i}<analytic>\n" + "".join(f"{i}  {a}\n" for a in authors) +
                f'{i}  <title level="a">{escape(title)}</title>\n'
                f'{i}  <idno type="DOI">{escape(doi)}</idno>\n'
                f"{i}</analytic>\n{i}<monogr>\n"
                f'{i}  <title level="j" ref="#ijhs">{escape(field(body, "journal"))}</title>\n'
                f'{i}  <imprint>\n{i}    <biblScope unit="volume">{field(body, "volume")}</biblScope>\n'
                f'{i}    <biblScope unit="issue">{field(body, "issue")}</biblScope>\n'
                f'{i}    <date when="{field(body, "date")}">{field(body, "date")}</date>\n{i}  </imprint>\n'
                f"{i}</monogr>\n      </biblStruct>\n")

    if field(body, "isbn"):  # book (the museum catalogue)
        pages = field(body, "pages")
        url_el = f'\n{i}  <idno type="URI">{escape(url)}</idno>' if url else ""
        return (f'      <biblStruct xml:id="{bid}" type="book">\n{i}<monogr>\n'
                f'{i}  <title level="m">{escape(title.rstrip("."))}</title>\n'
                f'{i}  <idno type="ISBN">{field(body, "isbn")}</idno>{url_el}\n'
                f'{i}  <imprint>\n{i}    <pubPlace><placeName ref="#baku">{escape(field(body, "location"))}</placeName></pubPlace>\n'
                f'{i}    <publisher><orgName ref="#ancm">{escape(field(body, "publisher"))}</orgName></publisher>\n'
                f"{i}    {date_el}\n"
                + (f'{i}    <biblScope unit="page">{escape(pages)}</biblScope>\n' if pages else "")
                + f"{i}  </imprint>\n{i}</monogr>\n      </biblStruct>\n")

    # web page or online news article
    site = clean_site(field(body, "website") or field(body, "work") or field(body, "publisher"))
    btype = "newsArticle" if site and re.search(r"azernews|azertag|report\.az|cnn|curbed|day\.az|vestnik|untoday|asianart|nargis", site, re.I) else "webPage"
    monogr_title = f'{i}  <title level="m">{escape(site)}</title>\n' if site else f'{i}  <title level="m"/>\n'
    return (f'      <biblStruct xml:id="{bid}" type="{btype}">\n{i}<analytic>\n'
            + "".join(f"{i}  {a}\n" for a in authors)
            + f'{i}  <title level="a"{lang}>{escape(title)}</title>\n'
            + (f'{i}  <idno type="URI">{escape(url)}</idno>\n' if url else "")
            + f"{i}</analytic>\n{i}<monogr>\n{monogr_title}"
            + f"{i}  <imprint>{date_el}</imprint>\n{i}</monogr>\n      </biblStruct>\n")


def main(wikitext_path, tei_path):
    text = open(wikitext_path, encoding="utf-8-sig").read()
    sources = collect(text)
    block = ('<!--@LISTBIBL-START@-->\n    <listBibl type="references">\n'
             "      <head>References of the Wikipedia article</head>\n"
             + "".join(bibl_struct(bid, body) for bid, body in sources)
             + "    </listBibl>\n    <!--@LISTBIBL-END@-->")
    tei = open(tei_path, encoding="utf-8").read()
    if "<!--@LISTBIBL-START@-->" in tei:
        tei = re.sub(r"<!--@LISTBIBL-START@-->.*?<!--@LISTBIBL-END@-->", lambda _: block, tei, flags=re.S)
    else:
        tei = tei.replace("<!--@LISTBIBL@-->", block)
    open(tei_path, "w", encoding="utf-8", newline="\n").write(tei)
    print(f"{len(sources)} sources written to {tei_path}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
