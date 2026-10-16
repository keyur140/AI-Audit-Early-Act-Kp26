"""Turn the Markdown report into HTML and PDF.

Markdown -> HTML uses the `markdown` package. HTML -> PDF uses xhtml2pdf, a
pure-Python converter that needs no system libraries (important on Windows).
Its layout is plain; the PDF is meant to be readable and complete, not designed.
"""

from __future__ import annotations

import base64
import io
import re
from pathlib import Path

import markdown as markdown_lib
from xhtml2pdf import pisa

# Simple styles that both browsers and xhtml2pdf understand.
CSS = """
@page { size: A4; margin: 2cm; }
body { font-family: Helvetica, Arial, sans-serif; font-size: 10pt; line-height: 1.45; color: #1a1a1a; }
h1 { font-size: 18pt; margin-bottom: 4pt; }
h2 { font-size: 14pt; margin-top: 18pt; border-bottom: 1px solid #c3c2b7; padding-bottom: 2pt; }
h3 { font-size: 11.5pt; margin-top: 14pt; }
table { width: 100%; margin: 8pt 0; }
th, td { border: 1px solid #c3c2b7; padding: 3pt 5pt; text-align: left; vertical-align: top; font-size: 8.5pt; }
th { background-color: #f0efec; }
blockquote { margin: 6pt 0 2pt 0; padding: 4pt 10pt; border-left: 3px solid #2a78d6; background-color: #f7f7f5; color: #333333; }
img { width: 17cm; }
"""


def embed_images(html: str, base_dir: str | Path) -> str:
    """Replace each <img src="file"> with the image data itself (a "data URI").

    The HTML file then needs no separate image files, and the PDF converter
    gets every image directly. (Given file paths, xhtml2pdf repeated the first
    image in place of the others.)
    """
    base_dir = Path(base_dir)

    def replace(match: re.Match) -> str:
        image_path = base_dir / match.group(1)
        if not image_path.exists():
            return match.group(0)   # leave the tag unchanged
        encoded = base64.b64encode(image_path.read_bytes()).decode("ascii")
        return f'src="data:image/png;base64,{encoded}"'

    return re.sub(r'src="([^"]+\.png)"', replace, html)


# Column widths for the results tables. Without them the PDF converter gives
# every column the same width, and long result ids run into the next column.
RESULTS_HEADER = (
    "<th>Result</th>\n<th>Check</th>\n<th>Value</th>\n<th>Interval</th>\n"
    "<th>Heuristic threshold</th>\n<th>Status</th>"
)
RESULTS_HEADER_SIZED = (
    '<th style="width:28%">Result</th>\n<th style="width:23%">Check</th>\n'
    '<th style="width:9%">Value</th>\n<th style="width:13%">Interval</th>\n'
    '<th style="width:11%">Heuristic threshold</th>\n<th style="width:16%">Status</th>'
)


def layout_tables(html: str) -> str:
    """Make the results tables fit the page (display only; the Markdown is unchanged).

    - fixed column widths for the results tables
    - a line break after the ":" in a result id such as
      [random_forest:ACC-01-recall_negative_class], so it wraps inside its cell
    """
    html = html.replace(RESULTS_HEADER, RESULTS_HEADER_SIZED)
    return re.sub(r"<td>\[([A-Za-z0-9_\-]+):([^\]<\s]+)\]</td>", r"<td>[\1:<br/>\2]</td>", html)


def to_html(markdown_text: str, title: str = "Audit report", base_dir: str | Path | None = None) -> str:
    """Convert the report to a complete HTML page. With base_dir, images are embedded."""
    body = layout_tables(markdown_lib.markdown(markdown_text, extensions=["tables"]))
    if base_dir is not None:
        body = embed_images(body, base_dir)
    return (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        f"<title>{title}</title><style>{CSS}</style></head>\n<body>\n{body}\n</body></html>"
    )


def to_pdf(html: str, pdf_path: str | Path) -> None:
    """Write the HTML as a PDF. Images must already be embedded (see embed_images)."""
    buffer = io.BytesIO()
    status = pisa.CreatePDF(html, dest=buffer, encoding="utf-8")
    if status.err:
        raise RuntimeError("PDF conversion reported errors")
    Path(pdf_path).write_bytes(buffer.getvalue())


def write_all(markdown_text: str, report_dir: str | Path, stem: str = "audit_report") -> dict[str, Path]:
    """Write the report as .md, .html and .pdf. Returns the three paths."""
    report_dir = Path(report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)
    paths = {ext: report_dir / f"{stem}.{ext}" for ext in ("md", "html", "pdf")}
    paths["md"].write_text(markdown_text, encoding="utf-8")
    html = to_html(markdown_text, base_dir=report_dir)
    paths["html"].write_text(html, encoding="utf-8")
    to_pdf(html, paths["pdf"])
    return paths
