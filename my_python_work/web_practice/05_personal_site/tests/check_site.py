"""Offline structural checks; no browser, network requests or email sends."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.links = []
        self.headings = 0
        self.has_description = False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, f"Duplicate ID: {attrs['id']}"
            self.ids.add(attrs["id"])
        if tag == "h1":
            self.headings += 1
        if tag == "meta" and attrs.get("name") == "description":
            self.has_description = bool(attrs.get("content"))
        for key in ("src", "href"):
            if key in attrs:
                self.links.append(attrs[key])
        if tag == "a" and attrs.get("target") == "_blank":
            assert "noopener" in attrs.get("rel", "").split(), "External tab needs noopener"
        if tag == "form":
            assert attrs.get("method") == "post" and attrs.get("action") == "mailto:sabit@ecommerized.com", "Composer must not submit to a website backend"
        if tag == "input":
            assert attrs.get("type") != "password", "Communication site must not request passwords"


def main():
    pages = {file: Page(file.read_text(encoding="utf-8")) for file in ROOT.glob("*.html")}
    assert len(pages) == 2
    assert "work" not in pages[ROOT / "index.html"].ids
    for file, page in pages.items():
        assert page.headings == 1 and page.has_description, f"Missing page metadata: {file.name}"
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
    print("PASS: page metadata, unique IDs, local assets, anchors, external links and approved email")


if __name__ == "__main__":
    main()
