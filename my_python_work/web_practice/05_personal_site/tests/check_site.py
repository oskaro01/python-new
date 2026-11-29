"""Offline structural checks; no browser, network requests or email sends."""

from html.parser import HTMLParser
from pathlib import Path
import re
from xml.etree import ElementTree
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.links = []
        self.headings = 0
        self.has_description = False
        self.section_ids = []
        self.inputs = {}
        self.has_header = False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, f"Duplicate ID: {attrs['id']}"
            self.ids.add(attrs["id"])
        if tag == "h1":
            self.headings += 1
        if tag == "header":
            self.has_header = True
        if tag == "section":
            self.section_ids.append(attrs.get("id"))
        if tag == "meta" and attrs.get("name") == "description":
            self.has_description = bool(attrs.get("content"))
        for key in ("src", "href"):
            if key in attrs:
                self.links.append(attrs[key])
        if tag == "a" and attrs.get("target") == "_blank":
            assert "noopener" in attrs.get("rel", "").split(), "External tab needs noopener"
        if tag == "form":
            assert attrs.get("method") == "post", "Contact form needs POST"
            assert "action" not in attrs, "JavaScript must validate the endpoint before assigning the action"
            endpoint = attrs.get("data-endpoint", "")
            assert re.fullmatch(r"https://formspree\.io/f/[a-zA-Z0-9]+", endpoint), "Contact needs a configured HTTPS Formspree endpoint"
        if tag == "input":
            assert attrs.get("type") != "password", "Communication site must not request passwords"
            self.inputs[attrs.get("name")] = attrs
        if tag == "button" and attrs.get("id") == "send-button":
            assert "disabled" in attrs, "Send must stay disabled until the submit handler is attached"
        if attrs.get("id") == "contact-status":
            assert "hidden" in attrs, "No startup configuration banner"


def main():
    pages = {file: Page(file.read_text(encoding="utf-8")) for file in ROOT.glob("*.html")}
    assert len(pages) == 2
    assert "work" not in pages[ROOT / "index.html"].ids
    home = pages[ROOT / "index.html"]
    assert home.section_ids == ["about", "contact"], "About must precede contact on narrow screens"
    assert home.inputs["email"]["type"] == "email"
    assert home.inputs["_gotcha"]["tabindex"] == "-1"
    assert home.inputs["subject"]["value"] == "Website enquiry - Sabit Al Hasan"
    for file, page in pages.items():
        assert page.headings == 1 and page.has_description, f"Missing page metadata: {file.name}"
        assert not page.has_header, "Header bar was removed from this design"
        for link in page.links:
            url = urlsplit(link)
            if url.scheme:
                assert url.scheme in {"https", "mailto"}, f"Unexpected scheme: {link}"
                if url.scheme == "mailto":
                    assert url.path == "sabit@ecommerized.com"
                continue
            target = (file.parent / unquote(url.path)).resolve() if url.path else file
            assert target.is_relative_to(ROOT), f"Asset outside project: {link}"
            assert target.is_file(), f"Missing asset: {link}"
            if url.fragment:
                assert target in pages and url.fragment in pages[target].ids, f"Broken anchor: {link}"
    assert (ROOT / "assets/profile.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    assert (ROOT / "assets/BebasNeue-Regular.ttf").read_bytes().startswith(b"\x00\x01\x00\x00")
    for icon in (ROOT / "assets").glob("*.svg"):
        assert ElementTree.parse(icon).getroot().tag == "{http://www.w3.org/2000/svg}svg"
    print("PASS: page metadata, unique IDs, local assets, anchors, external links and approved email")


if __name__ == "__main__":
    main()
