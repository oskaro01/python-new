# MHTML to HTML

Extract a saved `.mhtml` / `.mht` webpage to HTML without rebuilding its layout.
This is a separate side quest; the existing PDF converters are unchanged.

## Run

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install -r my_python_work/side_quests/mhtml_to_html/requirements.txt
.\.venv\Scripts\python.exe my_python_work/side_quests/mhtml_to_html/app.py
```

Choose the saved archive, choose an output HTML name, then click **Convert**.
Click **Open HTML** to inspect the result in your browser. Existing outputs are
never replaced; choose a different filename when converting again.

Command-line alternative:

```powershell
.\.venv\Scripts\python.exe my_python_work/side_quests/mhtml_to_html/app.py "C:\path\saved page.mhtml" -o "C:\path\saved page.html"
```

The output is an HTML file plus a companion folder, for example:

```text
saved page.html
saved page_files/
```

Keep both together when moving or sharing the result. Images, stylesheets,
fonts, and SVG diagrams are extracted from the archive. References in HTML,
CSS, and SVG are redirected to the local files; embedded binary bytes are not
recompressed. Content-ID references and relative URLs are supported.

## Then Print to PDF

Open our existing HTML-to-PDF tool:

```powershell
.\.venv\Scripts\python.exe my_python_work/side_quests/html_to_pdf/app.py
```

Choose the exported HTML and use **Original webpage** layout to preserve the
saved markup and site styling. Leave page settings at their defaults first.
Check the browser HTML before checking the PDF to see which stage changes a
diagram. Wide charts may still need landscape paper or a larger paper size.

Important: converting through HTML cannot guarantee a perfect PDF. The MHTML
converter's Auto mode rebuilds recognized chats for pagination, whereas this
tool keeps the original structure. Original scroll containers can therefore
still clip content, and a page's own print CSS can still alter diagrams. This
tool does not change those styles or automatically expand scroll containers.

Only content actually captured in the archive can be recovered. Already
rendered SVG/image diagrams are preserved, but canvas pixels, missing fonts,
unsaved lazy-loaded content, and diagrams requiring JavaScript cannot be
recreated. Missing resource references produce warnings instead of fetching
content from the internet.

### Missing Resource Warnings

"Saved with missing resources" means the export succeeded, but referenced
fonts, icons, or images were not embedded in the source MHTML. Missing fonts
can change text spacing; missing SVG sprites can remove icons. These warnings
do not mean the converter deleted the conversation or downloaded replacements.

The popup gives a short summary. The full list is saved as
`missing-resources.txt` inside the companion assets folder. Multiple icons
referencing one missing SVG sprite are counted as one missing file. Unused
preload, preconnect, and script-loading hints are omitted because this is an
offline, script-free export, not a running copy of the original application.

If something important is missing, open the original webpage, let the relevant
content finish loading, then save a fresh MHTML and try again with a new output
name. Whether a browser includes every resource is not guaranteed. This tool
cannot reconstruct resources that were never saved in the archive.

The converter makes no network requests. Exported HTML blocks scripts, plugin
objects, forms submitting data, and automatic external resource loads through
a Content Security Policy. Scripts, inline event handlers, and automatic
refresh directives are removed. Use trusted archives; this is not a general
HTML malware sanitizer, and extracted files should not be treated as trusted
downloads. Ordinary external links can still navigate when clicked.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s my_python_work/side_quests/mhtml_to_html/tests -v
```
