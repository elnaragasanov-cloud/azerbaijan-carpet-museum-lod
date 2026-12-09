"""Transform the TEI document into HTML with the XSLT stylesheet.

Usage:  py scripts/tei2html.py
Input:  tei/carpet-museum.xml, xslt/tei2html.xsl
Output: output/carpet-museum.html
"""
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
TEI = ROOT / "tei" / "carpet-museum.xml"
XSL = ROOT / "xslt" / "tei2html.xsl"
OUT = ROOT / "output" / "carpet-museum.html"


def main():
    transform = etree.XSLT(etree.parse(str(XSL)))
    result = transform(etree.parse(str(TEI)))
    for entry in transform.error_log:
        print("XSLT:", entry.message)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(etree.tostring(result, pretty_print=True, method="html", encoding="UTF-8", doctype="<!DOCTYPE html>"))
    print(f"HTML written to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
