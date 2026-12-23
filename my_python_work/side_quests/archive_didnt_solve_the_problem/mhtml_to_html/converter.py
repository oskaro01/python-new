"""Extract a saved MHTML page without rebuilding its document layout."""

from dataclasses import dataclass
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import sys
import tempfile
from urllib.parse import quote, unquote, urldefrag, urljoin, urlsplit
from xml.etree import ElementTree

import tinycss2
from tinycss2.serializer import serialize_string_value

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from html_to_pdf.converter import validate_archive


EXTENSIONS = {
    "text/html": ".html", "text/css": ".css", "image/svg+xml": ".svg",
    "image/png": ".png", "image/jpeg": ".jpg", "image/gif": ".gif",
    "image/webp": ".webp", "image/avif": ".avif", "image/x-icon": ".ico",
    "font/woff": ".woff", "font/woff2": ".woff2", "font/ttf": ".ttf",
    "application/font-woff": ".woff", "application/pdf": ".pdf",
    "video/mp4": ".mp4", "audio/mpeg": ".mp3",
}
CSP = (
    "default-src 'none'; script-src 'none'; object-src 'none'; "
    "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
    "font-src 'self' data:; media-src 'self' data:; frame-src 'self'; "
    "connect-src 'none'; form-action 'none'; base-uri 'none'"
)


@dataclass(frozen=True)
class HtmlResult:
    path: Path
    assets: Path
    resource_count: int
    warnings: tuple[str, ...]


def css_text(text, resolve, *, stylesheet=False):
    nodes = tinycss2.parse_stylesheet(text) if stylesheet else tinycss2.parse_component_value_list(text)

    def string(value):
        return '"' + serialize_string_value(value) + '"'

    def walk(tokens):
        for token in tokens:
            if token.type == "url":
                token.value = resolve(token.value)
                token.representation = "url(" + string(token.value) + ")"
            elif token.type == "function" and token.lower_name == "url":
                args = [item for item in token.arguments if item.type not in {"whitespace", "comment"}]
                if len(args) == 1 and args[0].type == "string":
                    token.arguments = tinycss2.parse_component_value_list(string(resolve(args[0].value)))
            elif token.type == "function" and token.lower_name in {"image-set", "-webkit-image-set"}:
                for item in token.arguments:
                    if item.type == "string":
                        item.value = resolve(item.value)
                        item.representation = string(item.value)
            if token.type == "at-rule" and token.lower_at_keyword in {"import", "charset"}:
                first = next((item for item in token.prelude if item.type not in {"whitespace", "comment"}), None)
                if first is not None and first.type == "string":
                    first.value = "utf-8" if token.lower_at_keyword == "charset" else resolve(first.value)
                    first.representation = string(first.value)
            for name in ("prelude", "content", "arguments"):
                children = getattr(token, name, None)
                if children:
                    walk(children)

    walk(nodes)
    return tinycss2.serialize(nodes)


def srcset_text(value, resolve):
    # Follow srcset's URL/descriptor boundaries, keeping commas inside data URLs.
    candidates = []
    cursor = 0
    while cursor < len(value):
        while cursor < len(value) and (value[cursor].isspace() or value[cursor] == ","):
            cursor += 1
        start = cursor
        while cursor < len(value) and not value[cursor].isspace():
            cursor += 1
        url = value[start:cursor]
        if not url:
            break
        descriptor = ""
        if not url.endswith(","):
            start = cursor
            while cursor < len(value) and value[cursor] != ",":
                cursor += 1
            descriptor = value[start:cursor].strip()
        candidates.append(resolve(url.rstrip(",")) + (" " + descriptor if descriptor else ""))
    return ", ".join(candidates)


class BaseFinder(HTMLParser):
    def __init__(self):
        super().__init__()
        self.href = None

    def handle_starttag(self, tag, attrs):
        if tag == "base" and self.href is None:
            self.href = dict(attrs).get("href")


class SavedHtml(HTMLParser):
    def __init__(self, resolve):
        super().__init__(convert_charrefs=False)
        self.resolve = resolve
        self.output = []
        self.in_script = False
        self.in_style = False
        self.head_position = None
        self.html_position = None
        self.doctype_position = 0

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.in_script = True
        if self.in_script or tag == "base":
            return
        values = dict(attrs)
        if tag == "link":
            relations = (values.get("rel") or "").lower().split()
            if "stylesheet" not in relations and set(relations) & {
                "preload", "modulepreload", "prefetch", "preconnect", "dns-prefetch", "prerender"
            }:
                return
        if tag == "meta" and ("charset" in values or (values.get("http-equiv") or "").lower() in {
            "content-type", "content-security-policy", "refresh"
        }):
            return
        rewritten = []
        for name, value in attrs:
            if name.startswith("on") or name in {"integrity", "crossorigin", "srcdoc"}:
                continue
            if value is not None:
                if name == "style":
                    value = css_text(value, self.resolve)
                elif name in {"srcset", "imagesrcset"}:
                    value = srcset_text(value, self.resolve)
                elif name in {"src", "poster", "background", "data", "href", "xlink:href"}:
                    resource = not (tag == "a" and name == "href")
                    if tag == "link" and name == "href":
                        resource = bool(set((values.get("rel") or "").lower().split()) & {"stylesheet", "icon"})
                    value = self.resolve(value, resource=resource)
            rewritten.append(" " + name + ("=\"" + escape(value, quote=True) + "\"" if value is not None else ""))
        if tag == "iframe":
            rewritten = [attr for attr in rewritten if not attr.startswith(" sandbox")]
            rewritten.append(' sandbox=""')
        self.output.append("<" + tag + "".join(rewritten) + ">")
        if tag == "head" and self.head_position is None:
            self.head_position = len(self.output)
        if tag == "html" and self.html_position is None:
            self.html_position = len(self.output)
        if tag == "style":
            self.in_style = True

    def handle_startendtag(self, tag, attrs):
        before = len(self.output)
        self.handle_starttag(tag, attrs)
        if len(self.output) > before:
            self.output[-1] = self.output[-1][:-1] + "/>"
        if tag == "script":
            self.in_script = False

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False
            return
        if self.in_script or tag in {"base", "meta"}:
            return
        self.output.append("</" + tag + ">")
        if tag == "style":
            self.in_style = False

    def handle_data(self, data):
        if not self.in_script:
            self.output.append(css_text(data, self.resolve, stylesheet=True) if self.in_style else data)

    def handle_entityref(self, name):
        self.handle_data("&" + name + ";")

    def handle_charref(self, name):
        self.handle_data("&#" + name + ";")

    def handle_comment(self, data):
        if not self.in_script:
            self.output.append("<!--" + data + "-->")

    def handle_decl(self, decl):
        self.output.append("<!" + decl + ">")
        self.doctype_position = len(self.output)

    def document(self):
        metadata = '<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="' + escape(CSP, quote=True) + '">'
        position = self.head_position
        if position is None:
            position = self.html_position if self.html_position is not None else self.doctype_position
            metadata = "<head>" + metadata + "</head>"
        self.output.insert(position, metadata)
        return "".join(self.output)


def convert_mhtml_to_html(source_path, output_path=None):
    source = Path(source_path).expanduser().resolve()
    if source.suffix.lower() not in {".mhtml", ".mht"} or not source.is_file():
        raise ValueError("Choose an existing .mhtml or .mht file.")
    target = Path(output_path).expanduser().resolve() if output_path else source.with_suffix(".html")
    if target.suffix.lower() not in {".html", ".htm"}:
        raise ValueError("The output must have an .html or .htm extension.")
    assets = target.with_name(target.stem + "_files")
    if target.exists() or assets.exists():
        raise FileExistsError("The output HTML or assets folder already exists. Choose a new output name.")
    archive = validate_archive(source)
    parts = [part for part in archive.walk() if not part.is_multipart()]
    start = (archive.get_param("start") or "").strip("<>")
    root = next((part for part in parts if start and (part.get("Content-ID") or "").strip("<>") == start), None)
    if root is None and not start:
        root = next(part for part in parts if part.get_content_type() == "text/html")
    if root is None or root.get_content_type() != "text/html":
        raise ValueError("The archive's main document is missing or is not HTML.")
    root_location = urljoin(
        root.get("Content-Base") or archive.get("Content-Base") or "https://mhtml.invalid/",
        root.get("Content-Location") or archive.get("Snapshot-Content-Location") or "index.html",
    )
    names = {id(part): f"resource-{index:04d}" + EXTENSIONS.get(part.get_content_type(), ".bin")
             for index, part in enumerate(parts) if part is not root}
    names[id(root)] = target.name
    locations = {}
    references = {}
    for part in parts:
        location = urljoin(root_location, part.get("Content-Base") or "")
        if part.get("Content-Location"):
            location = urljoin(location, part["Content-Location"])
            references.setdefault(urldefrag(location)[0], part)
        # Blink gives captured inline stylesheets synthetic cid: locations.
        # Their relative URLs still resolve against the containing webpage.
        locations[id(part)] = root_location if urlsplit(location).scheme == "cid" else location
        if part.get("Content-ID"):
            references["cid:" + part["Content-ID"].strip("<>")] = part
    references.setdefault(urldefrag(root_location)[0], root)
    warnings = set()

    def resolver(base, inside_assets):
        def resolve(value, *, resource=True):
            value = value.strip()
            if not value or value.startswith("#"):
                return value
            scheme = urlsplit(value).scheme.lower()
            if scheme in {"javascript", "vbscript"}:
                return ""
            if scheme == "data":
                return value
            absolute, fragment = urldefrag(urljoin(base, value))
            part = references.get(unquote(absolute) if scheme == "cid" else absolute)
            if part is not None:
                name = names[id(part)]
                relative = ("../" if inside_assets else "") + name if part is root else (
                    "" if inside_assets else assets.name + "/"
                ) + name
                return quote(relative, safe="/") + ("#" + fragment if fragment else "")
            if not resource:
                return urljoin(base, value)
            warnings.add("Not captured in archive: " + absolute)
            return "about:blank#missing-archived-resource"
        return resolve

    def render(part, inside_assets):
        payload = part.get_payload(decode=True) or b""
        kind = part.get_content_type()
        base = locations[id(part)]
        resolve = resolver(base, inside_assets)
        if kind == "text/html":
            text = payload.decode(part.get_content_charset() or "utf-8", errors="replace")
            finder = BaseFinder()
            finder.feed(text)
            parser = SavedHtml(resolver(urljoin(base, finder.href or ""), inside_assets))
            parser.feed(text)
            parser.close()
            return parser.document().encode("utf-8")
        if kind == "text/css":
            rules, _encoding = tinycss2.parse_stylesheet_bytes(payload, protocol_encoding=part.get_content_charset())
            return css_text(tinycss2.serialize(rules), resolve, stylesheet=True).encode("utf-8")
        if kind == "image/svg+xml":
            svg = ElementTree.fromstring(payload)
            for element in svg.iter():
                for key, value in list(element.attrib.items()):
                    if key.rsplit("}", 1)[-1] in {"href", "src"}:
                        element.set(key, resolve(value))
                    elif "url(" in value or key == "style":
                        element.set(key, css_text(value, resolve))
                if element.tag.rsplit("}", 1)[-1] == "style" and element.text:
                    element.text = css_text(element.text, resolve, stylesheet=True)
            return ElementTree.tostring(svg, encoding="utf-8", xml_declaration=True)
        return payload

    # Stage both outputs before publishing; never overwrite the archive or an
    # existing output. MIME locations never become filesystem paths.
    target.parent.mkdir(parents=True, exist_ok=True)
    published_assets = False
    published_html = False
    with tempfile.TemporaryDirectory(prefix="mhtml-html-", dir=target.parent) as temporary:
        staging = Path(temporary)
        staged_assets = staging / "assets"
        staged_assets.mkdir()
        for part in parts:
            if part is not root:
                (staged_assets / names[id(part)]).write_bytes(render(part, True))
        staged_html = staging / "page.html"
        staged_html.write_bytes(render(root, False))
        if warnings:
            (staged_assets / "missing-resources.txt").write_text(
                "These referenced files were not included in the saved MHTML archive.\n"
                "No missing files were fetched from the internet.\n\n"
                + "\n".join(sorted(warnings)) + "\n", encoding="utf-8",
            )
        try:
            staged_assets.rename(assets)
            published_assets = True
            with target.open("xb") as handle:
                published_html = True
                handle.write(staged_html.read_bytes())
        except Exception:
            if published_html:
                target.unlink()
            if published_assets:
                # Only this conversion's newly created flat asset directory.
                for child in assets.iterdir():
                    child.unlink()
                assets.rmdir()
            raise
    return HtmlResult(target, assets, len(parts) - 1, tuple(sorted(warnings)))
