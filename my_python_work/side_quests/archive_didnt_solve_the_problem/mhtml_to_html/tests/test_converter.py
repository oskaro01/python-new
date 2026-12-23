from contextlib import redirect_stderr, redirect_stdout
from email import policy
from email.message import EmailMessage
from html.parser import HTMLParser
from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from mhtml_to_html.app import main, warning_summary
from mhtml_to_html.converter import convert_mhtml_to_html, css_text, srcset_text


class Tags(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class ConversionTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def archive(self, html, resources=(), *, root_last=False, name="saved page.mhtml", charset="utf-8"):
        archive = EmailMessage()
        archive.set_type("multipart/related")
        archive.set_param("start", "<main-page>")
        document = EmailMessage()
        document.set_content(html.encode(charset), maintype="text", subtype="html")
        document.set_param("charset", charset)
        document["Content-Location"] = "https://example.invalid/chat/index.html"
        document["Content-ID"] = "<main-page>"
        if not root_last:
            archive.attach(document)
        for location, kind, data, cid in resources:
            part = EmailMessage()
            maintype, subtype = kind.split("/", 1)
            part.set_content(data, maintype=maintype, subtype=subtype)
            if location:
                part["Content-Location"] = location
            if cid:
                part["Content-ID"] = "<" + cid + ">"
            archive.attach(part)
        if root_last:
            archive.attach(document)
        path = self.root / name
        path.write_bytes(archive.as_bytes(policy=policy.SMTP))
        return path

    def test_existing_example_keeps_styles_svg_and_source(self):
        source = Path(__file__).resolve().parents[2] / "mhtml_to_pdf" / "examples" / "archived_notes.mhtml"
        before = source.read_bytes()
        result = convert_mhtml_to_html(source, self.root / "export.html")
        document = result.path.read_text(encoding="utf-8")
        self.assertIn("Archived Field Notes", document)
        self.assertIn("The Next Page", document)
        self.assertFalse(result.warnings)
        self.assertTrue(list(result.assets.glob("*.css")))
        self.assertTrue(list(result.assets.glob("*.svg")))
        self.assertEqual(source.read_bytes(), before)

    def test_content_id_nested_css_fonts_srcset_and_root_selection(self):
        image = b"\x89PNG\r\n\x1a\n\x00binary\xff\x00"
        resources = [
            ("https://example.invalid/assets/main.css", "text/css",
             b'@import "nested.css"; @font-face {font-family:Chart;src:url(font.woff2)} '
             b'.chart {background:url("../img.png")} @media print {.chart {width:100%}}', None),
            ("https://example.invalid/assets/nested.css", "text/css", b".label{color:red}", None),
            ("https://example.invalid/assets/font.woff2", "font/woff2", b"wOF2\x00\xff", None),
            ("https://example.invalid/img.png", "image/png", image, "diagram-image"),
        ]
        source = self.archive(
            '<!doctype html><html><head><base href="https://example.invalid/">'
            '<link rel="stylesheet" href="assets/main.css" integrity="stale"></head><body>'
            '<img src="cid:diagram-image" srcset="img.png 1x, cid:diagram-image 2x">'
            '<div class="chart" style="background:url(img.png)">Chart label</div>'
            '<svg viewBox="0 0 100 40"><text x="4" y="20">Flow chart</text></svg></body></html>',
            resources, root_last=True,
        )
        result = convert_mhtml_to_html(source)
        text = result.path.read_text(encoding="utf-8")
        tags = Tags(text).tags
        self.assertFalse(result.warnings)
        self.assertNotIn("integrity", text)
        self.assertNotIn("<base", text)
        self.assertIn("Flow chart", text)
        image_attrs = next(attrs for tag, attrs in tags if tag == "img")
        image_path = result.path.parent / unquote(image_attrs["src"])
        self.assertEqual(image_path.read_bytes(), image)
        self.assertIn(" 1x, ", image_attrs["srcset"])
        main_css = next(path for path in result.assets.glob("*.css") if "@font-face" in path.read_text())
        css = main_css.read_text()
        self.assertIn('"resource-', css)
        self.assertNotIn("https://", css)
        self.assertIn("@media print", css)
        self.assertEqual(next(result.assets.glob("*.woff2")).read_bytes(), b"wOF2\x00\xff")

    def test_svg_case_geometry_fragments_and_embedded_resources(self):
        svg = (b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 60">'
               b'<defs><marker id="arrow" markerWidth="8" markerHeight="8"/></defs>'
               b'<path d="M 0 0 L 100 50" marker-end="url(#arrow)"/>'
               b'<image href="photo.png" width="20" height="20"/></svg>')
        source = self.archive('<img src="diagram.svg">', [
            ("diagram.svg", "image/svg+xml", svg, None),
            ("photo.png", "image/png", b"image bytes", None),
        ])
        result = convert_mhtml_to_html(source)
        saved = ElementTree.parse(next(result.assets.glob("*.svg"))).getroot()
        self.assertEqual(saved.attrib["viewBox"], "0 0 120 60")
        path = next(node for node in saved.iter() if node.tag.endswith("}path"))
        self.assertEqual(path.attrib["d"], "M 0 0 L 100 50")
        self.assertEqual(path.attrib["marker-end"], 'url("#arrow")')
        image = next(node for node in saved.iter() if node.tag.endswith("}image"))
        self.assertTrue((result.assets / image.attrib["href"]).is_file())

    def test_encoded_text_and_disabled_active_content(self):
        source = self.archive(
            '<html><head><meta charset="windows-1252"><meta http-equiv="refresh" content="0;url=https://bad.invalid">'
            '<script>alert("not run")</script></head><body onload="run()">caf\u00e9'
            '<img src="missing.png" onerror="run()"><a href="javascript:run()">link</a></body></html>',
            charset="windows-1252",
        )
        result = convert_mhtml_to_html(source)
        text = result.path.read_text(encoding="utf-8")
        self.assertIn("caf\u00e9", text)
        self.assertIn("utf-8", text)
        self.assertNotIn("windows-1252", text)
        self.assertNotIn("<script", text)
        self.assertNotIn("onload", text)
        self.assertNotIn("onerror", text)
        self.assertNotIn("javascript:", text)
        self.assertNotIn('http-equiv="refresh"', text)
        self.assertIn("Content-Security-Policy", text)
        self.assertIn("about:blank#missing-archived-resource", text)
        self.assertEqual(len(result.warnings), 1)

    def test_safe_filenames_and_output_paths_with_spaces(self):
        source = self.archive('<img src="cid:picture">', [
            ("../../outside.png", "image/png", b"binary", "picture"),
        ])
        result = convert_mhtml_to_html(source, self.root / "new folder" / "my export.html")
        text = result.path.read_text(encoding="utf-8")
        self.assertIn("my%20export_files/", text)
        self.assertEqual([path.name for path in result.assets.iterdir()], ["resource-0001.png"])
        self.assertFalse((self.root / "outside.png").exists())

    def test_existing_outputs_are_never_overwritten(self):
        source = self.archive("<p>Notes</p>")
        target = self.root / "already.html"
        target.write_bytes(b"keep this output")
        with self.assertRaises(FileExistsError):
            convert_mhtml_to_html(source, target)
        self.assertEqual(target.read_bytes(), b"keep this output")
        target.unlink()
        assets = target.with_name("already_files")
        assets.mkdir()
        (assets / "keep.txt").write_text("keep assets")
        with self.assertRaises(FileExistsError):
            convert_mhtml_to_html(source, target)
        self.assertEqual((assets / "keep.txt").read_text(), "keep assets")

    def test_invalid_input_or_resource_leaves_no_output(self):
        source = self.root / "bad.mhtml"
        source.write_text("not an archive")
        with self.assertRaises(ValueError):
            convert_mhtml_to_html(source)
        source = self.archive('<img src="bad.svg">', [("bad.svg", "image/svg+xml", b"<broken", None)])
        with self.assertRaises(ElementTree.ParseError):
            convert_mhtml_to_html(source)
        self.assertFalse(source.with_suffix(".html").exists())
        self.assertFalse(source.with_name(source.stem + "_files").exists())
        self.assertFalse(list(self.root.glob("mhtml-html-*")))

    def test_css_strings_data_urls_and_srcset(self):
        resolve = lambda value: "local/asset.png" if value == "picture.png" else value
        text = css_text('a{background:image-set("picture.png" 1x);mask:url(#clip)}', resolve, stylesheet=True)
        self.assertIn('"local/asset.png"', text)
        self.assertIn('#clip', text)
        text = srcset_text("data:image/png;base64,abc 1x, picture.png 2x", resolve)
        self.assertEqual(text, "data:image/png;base64,abc 1x, local/asset.png 2x")

    def test_unused_preloads_are_removed_and_missing_sprite_is_counted_once(self):
        source = self.archive(
            '<html><head><link rel="modulepreload" href="unused.js">'
            '<link rel="preload" as="font" href="unused-font.woff2">'
            '<link rel="preconnect" href="https://unused.invalid">'
            '<link rel="canonical" href="https://example.invalid/canonical">'
            '<link rel="stylesheet" href="styles.css"></head><body>'
            '<svg><use href="icons.svg#first"/><use href="icons.svg#second"/></svg>'
            '</body></html>',
            [("styles.css", "text/css", b'@font-face{font-family:Page;src:url(page.woff2)}', None)],
        )
        result = convert_mhtml_to_html(source)
        text = result.path.read_text(encoding="utf-8")
        self.assertNotIn("unused", text)
        self.assertIn('rel="canonical"', text)
        self.assertEqual(len(result.warnings), 2)
        self.assertIn("Not captured in archive: https://example.invalid/chat/icons.svg", result.warnings)
        report = (result.assets / "missing-resources.txt").read_text(encoding="utf-8")
        self.assertIn("page.woff2", report)
        self.assertNotIn("#first", report)
        self.assertNotIn("unused.js", report)
        summary = warning_summary(result)
        self.assertIn("saved successfully", summary)
        self.assertIn("2 referenced files", summary)
        self.assertIn("missing-resources.txt", summary)
        self.assertNotIn("icons.svg", summary)

    def test_synthetic_cid_stylesheet_uses_webpage_base_for_its_resources(self):
        source = self.archive('<link rel="stylesheet" href="cid:css-snapshot@mhtml.blink">', [
            ("cid:css-snapshot@mhtml.blink", "text/css",
             b'.chart{background:url(diagram.png)} @font-face{font-family:Page;src:url(/fonts/page.woff2)}', None),
            ("https://example.invalid/chat/diagram.png", "image/png", b"diagram bytes", None),
            ("https://example.invalid/fonts/page.woff2", "font/woff2", b"font bytes", None),
        ])
        result = convert_mhtml_to_html(source)
        self.assertFalse(result.warnings)
        self.assertFalse((result.assets / "missing-resources.txt").exists())
        text = next(result.assets.glob("*.css")).read_text(encoding="utf-8")
        self.assertNotIn("about:blank", text)
        self.assertIn("resource-0002.png", text)
        self.assertIn("resource-0003.woff2", text)

    def test_cli_validation_and_success(self):
        stderr = StringIO()
        with redirect_stderr(stderr):
            self.assertEqual(main([str(self.root / "missing.mhtml")]), 1)
        self.assertIn("Choose an existing", stderr.getvalue())
        source = self.archive("<h1>Saved notes</h1>")
        with redirect_stdout(StringIO()) as stdout:
            self.assertEqual(main([str(source)]), 0)
        self.assertIn("Created:", stdout.getvalue())
        self.assertTrue(source.with_suffix(".html").is_file())


if __name__ == "__main__":
    unittest.main()
