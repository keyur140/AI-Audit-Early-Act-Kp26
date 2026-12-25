# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Build the colourful PDF versions of the documents from their Markdown sources.

usage: python tools/make_docs_pdfs.py [name-filter ...]      (no filter = build every PDF)

The Markdown files stay the single source: they read normally on GitHub or in any editor, and this tool turns them
into PDFs with a title banner, coloured boxes, pictures, captions and coloured tables. The same Markdown gives the same
bytes with the same library versions. Adapted from the author's EARLY-ACT KP26 repository. Markdown it understands:

  # Title                         the title banner (first line of the file)
  **Author:** ... lines           the author card under the banner
  ## / ### headings               coloured section headings
  > **In easy words:** ...        a coloured box. The first bold words choose the colour:
                                  easy words = blue, honest note / caution / limit = yellow,
                                  key result / good news = green, anything else = grey
  ![caption](img/x.png)           a picture with a numbered caption (several on one line = side by side);
                                  an optional size such as ![caption](img/x.png "w=60") means 60% of the page width
  | tables |, - bullets, 1. lists, ```code```, [links](https://...), **bold**, *italic*, `code`
  <!-- pagebreak -->              start a new page
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

from PIL import Image as PILImage
from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily, stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Flowable, HRFlowable, Image, PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

rl_config.invariant = 1                       # no build time inside the file
ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/keyur140/AI-Audit-Early-Act-Kp26/blob/main/"
BASE = ROOT                                   # folder of the document being built, for its relative links
JOBS = [  # source, PDF, small label on the banner
    ("docs/GUIDE.md", "docs/pdf/1_Guided_Tour.pdf", "GUIDED TOUR"),
    ("docs/RESULTS.md", "docs/pdf/2_Results.pdf", "RESULTS"),
    ("docs/CLAIMS.md", "docs/pdf/3_Claims_and_Limits.pdf", "CLAIMS AND LIMITS"),
    ("docs/BENCHMARKS.md", "docs/pdf/4_Benchmarks.pdf", "BENCHMARKS"),
    ("docs/ROBUSTNESS.md", "docs/pdf/5_Robustness.pdf", "ROBUSTNESS"),
    ("docs/ATTACKS.md", "docs/pdf/6_Attack_Tests.pdf", "ATTACK TESTS"),
    ("docs/LAW_VERSION.md", "docs/pdf/7_Law_Version.pdf", "LAW VERSION"),
    ("REPRODUCE.md", "docs/pdf/8_How_to_Repeat.pdf", "HOW TO REPEAT THE STUDY"),
]
FOOT = "KEYUR SHAILESHKUMAR PATEL · ORCID 0009-0008-5261-043X · independent research, not an official Brunel University London project"

# ---------------------------------------------------------------------------------------------- look
DEEP, BLUE, ORANGE = "#184f95", "#257de0", "#f47230"
INK, INK2, MUTE, RULE, SURF = "#0b0b0b", "#52514e", "#8a8983", "#e6e4de", "#fcfcfb"
GOOD, BAD, WARN, GREY = "#0ca30c", "#d03b3b", "#fab219", "#8a8a8a"
GOOD_TXT, BAD_TXT = "#0a7a0a", "#b52a2a"
BOXES = {  # kind: (background, bar)
    "easy": ("#e8f1fc", BLUE), "note": ("#fff5db", "#e0a000"), "good": ("#e7f6e7", GOOD),
    "plain": ("#f0efec", "#8a8983"),
}
BOX_WORDS = [("easy", ("in easy words", "easy words", "in one sentence", "in short")),
             ("note", ("honest", "caution", "limit", "important", "warning", "not a finding", "remember", "practice")),
             ("good", ("key result", "good news", "result", "what worked", "done"))]
PAGE_W, PAGE_H = A4
MARGIN = 1.8 * cm
FRAME_W = PAGE_W - 2 * MARGIN - 12          # the frame has 6 pt padding on each side


def _fonts() -> tuple[str, str]:
    """DejaVu (shipped with matplotlib) shows ticks, arrows and accents; fall back to the built-in fonts."""
    try:
        import matplotlib
        d = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
        for name, f in [("DV", "DejaVuSans.ttf"), ("DV-B", "DejaVuSans-Bold.ttf"), ("DV-I", "DejaVuSans-Oblique.ttf"),
                        ("DV-BI", "DejaVuSans-BoldOblique.ttf"), ("DVM", "DejaVuSansMono.ttf"),
                        ("DVM-B", "DejaVuSansMono-Bold.ttf")]:
            pdfmetrics.registerFont(TTFont(name, str(d / f)))
        registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I", boldItalic="DV-BI")
        registerFontFamily("DVM", normal="DVM", bold="DVM-B", italic="DVM", boldItalic="DVM-B")
        return "DV", "DVM"
    except Exception:
        return "Helvetica", "Courier"


SANS, MONO = _fonts()
BOLD = "DV-B" if SANS == "DV" else "Helvetica-Bold"
BODY = ParagraphStyle("b", fontName=SANS, fontSize=9.3, leading=13.4, textColor=colors.HexColor(INK), spaceAfter=5)
SMALL = ParagraphStyle("s", parent=BODY, fontSize=7.9, leading=10.6, spaceAfter=0)
SMALL_H = ParagraphStyle("sh", parent=SMALL, fontName=BOLD, textColor=colors.white)
CAP = ParagraphStyle("cap", parent=BODY, fontSize=8, leading=10.6, textColor=colors.HexColor(INK2), alignment=TA_CENTER,
                     spaceBefore=3, spaceAfter=8)
CARD = ParagraphStyle("card", parent=BODY, fontSize=8.2, leading=11.2, textColor=colors.HexColor(INK2), spaceAfter=0)
H2 = ParagraphStyle("h2", parent=BODY, fontName=BOLD, fontSize=13.5, leading=17, textColor=colors.HexColor(DEEP),
                    spaceBefore=0, spaceAfter=0)
H3 = ParagraphStyle("h3", parent=BODY, fontName=BOLD, fontSize=10.8, leading=14, textColor=colors.HexColor(INK),
                    spaceBefore=8, spaceAfter=2, keepWithNext=1)
CODE = ParagraphStyle("code", fontName=MONO, fontSize=7.4, leading=9.6, textColor=colors.HexColor(INK))


# ---------------------------------------------------------------------------------------------- inline text
DOTS = {"🟢": GOOD, "🟡": "#e0a000", "🔴": BAD, "⚪": "#b9c0c9"}


def local_link(m: re.Match) -> str:
    """A link to a file of the repository becomes a link to the same file on GitHub."""
    path = (BASE / m.group(2).split("#")[0]).resolve()
    if not path.is_relative_to(ROOT) or not path.exists():
        return m.group(1)
    return f'<a href="{REPO}{path.relative_to(ROOT).as_posix()}" color="{DEEP}"><u>{m.group(1)}</u></a>'


def inline(t: str) -> str:
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    codes: list[str] = []

    def keep(m):
        codes.append(m.group(1))
        return f"\x00{len(codes) - 1}\x00"

    t = re.sub(r"`(.+?)`", keep, t)                                    # protect code from the other rules
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?![\*\w])", r"<i>\1</i>", t)
    t = re.sub(r"\[([^\]]+?)\]\((https?://[^)\s]+)\)", rf'<a href="\2" color="{DEEP}"><u>\1</u></a>', t)
    t = re.sub(r"\[([^\]]+?)\]\(([^)\s]+)\)", local_link, t)
    for dot, colour in DOTS.items():
        t = t.replace(dot, f'<font color="{colour}">●</font>')
    return re.sub(r"\x00(\d+)\x00", lambda m: f'<font face="{MONO}" backColor="#f0efec">{codes[int(m.group(1))]}</font>', t)


def plain(t: str) -> str:
    return re.sub(r"[*`]|\[|\]\([^)]*\)", "", t)


# ---------------------------------------------------------------------------------------------- pieces
class Banner(Flowable):
    """The coloured title block at the top of each document."""

    def __init__(self, title: str, label: str, width: float):
        super().__init__()
        self.title, self.label, self.width = title, label, width
        self.size = 19 if len(title) < 70 else 15
        self.lines = _split(title, BOLD, self.size, width - 3.4 * cm)
        self.height = 1.7 * cm + len(self.lines) * (self.size + 5)

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c, w, h = self.canv, self.width, self.height
        c.setFillColor(colors.HexColor(DEEP)); c.roundRect(0, 0, w, h, 7, stroke=0, fill=1)
        c.setFillColor(colors.HexColor(ORANGE)); c.rect(0.55 * cm, h - 1.04 * cm, 1.1 * cm, 3, stroke=0, fill=1)
        c.setFillColor(colors.HexColor("#cfe0f5")); c.setFont(BOLD, 8.2)
        c.drawString(0.55 * cm, h - 0.78 * cm, f"AI AUDIT ACT KP26  ·  {self.label}")
        c.setFillColor(colors.white); c.setFont(BOLD, self.size)
        y = h - 1.38 * cm - self.size
        for ln in self.lines:
            c.drawString(0.55 * cm, y, ln); y -= self.size + 5
        for i, col in enumerate((GOOD, WARN, BAD, "#b9c0c9")):         # the four traffic lights of the website
            c.setFillColor(colors.HexColor(col)); c.circle(w - 0.75 * cm, h - 0.62 * cm - i * 0.42 * cm, 0.14 * cm, stroke=0, fill=1)


def _split(text, font, size, width):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        if cur and stringWidth(cur + " " + wd, font, size) > width:
            lines.append(cur); cur = wd
        else:
            cur = (cur + " " + wd).strip()
    return lines + [cur] if cur else lines


def heading(text: str) -> Table:
    """A section heading with a rule under it, as one piece that stays with whatever follows it."""
    t = Table([[Paragraph(f'<font color="{ORANGE}">■</font>&nbsp; {inline(text)}', H2)]], colWidths=[FRAME_W])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 1.1, colors.HexColor("#cfe0f5")), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    t.spaceBefore, t.spaceAfter, t.keepWithNext = 13, 6, True
    return t


def boxed(rows: list, kind: str) -> Table:
    bg, bar = BOXES[kind]
    t = Table([[r] for r in rows], colWidths=[FRAME_W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
                           ("LINEBEFORE", (0, 0), (0, -1), 3.2, colors.HexColor(bar)),
                           ("LEFTPADDING", (0, 0), (-1, -1), 11), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                           ("TOPPADDING", (0, 0), (-1, 0), 7), ("BOTTOMPADDING", (0, -1), (-1, -1), 8)]))
    return t


def spaced(f, before: float, after: float):
    f.spaceBefore, f.spaceAfter = before, after
    return f


def box_kind(first: str) -> str:
    m = re.match(r"\s*\*\*(.+?)\*\*", first)
    head = (m.group(1) if m else "").lower()
    for kind, words in BOX_WORDS:
        if any(head.startswith(w) or w in head for w in words):
            return kind
    return "plain"


def bullet(text: str, indent: int, mark: str, style: ParagraphStyle = BODY) -> Paragraph:
    left = 13 + 12 * (indent // 2)
    num = mark not in "-*"
    st = ParagraphStyle("li", parent=style, leftIndent=left + (5 if num else 0), bulletIndent=left - 11,
                        bulletFontName=BOLD if num else SANS, bulletFontSize=style.fontSize if num else 6.5, bulletColor=colors.HexColor(DEEP if num else ORANGE), spaceAfter=2)
    return Paragraph(inline(text), st, bulletText=mark if num else "●")


_cache = Path(tempfile.mkdtemp(prefix="kp26_pdf_"))


def picture(path: Path, max_w: float, max_h: float, frame: bool) -> Flowable:
    with PILImage.open(path) as im:
        w, h = im.size
        if w > 1700:                                                    # keep the PDFs small
            small = _cache / f"{path.stem}.png"
            if not small.exists():
                im.convert("RGB").resize((1700, round(h * 1700 / w)), PILImage.LANCZOS).save(small, optimize=True)
            path = small
    s = min(max_w / w, max_h / h)
    img = Image(str(path), width=w * s, height=h * s)
    if not frame:
        return img
    t = Table([[img]], colWidths=[w * s + 2])
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#c9c7c0")), ("LEFTPADDING", (0, 0), (-1, -1), 1),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 1), ("TOPPADDING", (0, 0), (-1, -1), 1),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    return t


IMG_RE = re.compile(r'!\[([^\]]*)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)')


def pictures(line: str, base: Path, counter: list) -> list:
    found = IMG_RE.findall(line)
    n = len(found)
    cells, caps = [], []
    for cap, src, opt in found:
        p = (base / src).resolve()
        if not p.exists():
            return [Paragraph(f"[picture missing: {src}]", BODY)]
        frac = 1.0
        m = re.search(r"w=(\d+)", opt or "")
        if m:
            frac = int(m.group(1)) / 100
        frame = p.name.startswith("website_")                           # screenshots get a thin border
        max_w = ((FRAME_W - 8) * frac) if n == 1 else (FRAME_W / n - 10)
        cells.append(picture(p, max_w, 19.5 * cm if n == 1 else 9 * cm, frame))
        counter[0] += 1
        caps.append(Paragraph(f"<b>Picture {counter[0]}.</b> {inline(cap)}", CAP))
    t = Table([cells, caps], colWidths=[FRAME_W / n] * n)                  # one piece: picture and caption never part
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, 0), "MIDDLE"),
                           ("VALIGN", (0, 1), (-1, 1), "TOP"), ("NOSPLIT", (0, 0), (-1, -1)),
                           ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                           ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    return [spaced(t, 5, 6)]


def table(rows: list[list[str]]) -> Table:
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    size = lambda s: max(len(plain(s)), 1)                              # noqa: E731
    weight = []
    for j in range(ncol):
        longest = max(size(r[j]) for r in rows)
        word = max((len(wd) for r in rows for wd in plain(r[j]).split()), default=1)
        weight.append(max(min(longest, 46), word * 1.15, 6))
    floor = [max(len(wd) for r in rows for wd in (plain(r[j]).split() or ["x"])) * 5.3 + 12 for j in range(ncol)]
    floor = [min(f, FRAME_W * 0.45) for f in floor]
    widths = [FRAME_W * w / sum(weight) for w in weight]
    if sum(floor) > FRAME_W * 0.9:                                      # too many long words: share the width by need
        return _styled(rows, [FRAME_W * f / sum(floor) for f in floor])
    short: set[int] = set()
    for _ in range(ncol):                                               # no column narrower than its longest word
        more = {j for j in range(ncol) if j not in short and widths[j] < floor[j]}
        if not more or len(short | more) == ncol:
            break
        short |= more
        spare = FRAME_W - sum(floor[j] for j in short)
        rest = sum(weight[j] for j in range(ncol) if j not in short)
        widths = [floor[j] if j in short else spare * weight[j] / rest for j in range(ncol)]
    return _styled(rows, widths)


def _styled(rows: list[list[str]], widths: list[float]) -> Table:
    cells = []
    for i, r in enumerate(rows):
        line = []
        for c in r:
            low = c.strip().lower()
            if i and low in ("supported", "yes", "passed", "done"):
                c = f'<font color="{GOOD_TXT}"><b>✓ {c.strip()}</b></font>'
                line.append(Paragraph(c, SMALL)); continue
            if i and low in ("not supported", "no", "failed"):
                c = f'<font color="{BAD_TXT}"><b>✗ {c.strip()}</b></font>'
                line.append(Paragraph(c, SMALL)); continue
            line.append(Paragraph(inline(c), SMALL_H if i == 0 else SMALL))
        cells.append(line)
    t = Table(cells, colWidths=widths, repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(DEEP)), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor(RULE)), ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#c9c7c0")),
          ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
          ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    st += [("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f4f7fb")) for i in range(2, len(cells), 2)]
    t.setStyle(TableStyle(st))
    return t


def code_block(lines: list[str]) -> Table:
    out = []
    for ln in lines:
        while len(ln) > 104:
            cut = ln.rfind(" ", 0, 104)
            cut = cut if cut > 40 else 104
            out.append(ln[:cut]); ln = "      " + ln[cut:].lstrip()
        out.append(ln)
    t = Table([[Preformatted("\n".join(out), CODE)]], colWidths=[FRAME_W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f3f2ee")),
                           ("LINEBEFORE", (0, 0), (0, -1), 3.2, colors.HexColor("#b9b7ae")),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t


# ---------------------------------------------------------------------------------------------- the renderer
CARD_START = ("**Author", "**Affiliation", "*Conducted", "*Use of AI", "**Use of AI", "**Licence", "Licence:", "**Template",
              "**Version", "**Status")


def render(md: str, base: Path, label: str) -> list:
    lines = md.splitlines()
    out: list = []
    counter = [0]
    i = 0
    if lines and lines[0].startswith("# "):                              # banner + author card
        out += [Banner(plain(lines[0][2:].strip()), label, FRAME_W), Spacer(1, 7)]
        i = 1
        card = []
        while i < len(lines) and (not lines[i].strip() or lines[i].startswith(CARD_START)):
            if lines[i].strip():
                card.append(Paragraph(inline(lines[i].strip()), CARD))
            i += 1
        if card:
            out.append(spaced(boxed(card, "plain"), 0, 8))
        if i < len(lines) and lines[i].strip() == "---":
            i += 1
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("```"):
                j += 1
            out.append(spaced(code_block(lines[i + 1:j]), 3, 7))
            i = j + 1
            continue
        if s == "<!-- pagebreak -->":
            out.append(PageBreak())
        elif s.startswith("<!--"):
            pass
        elif IMG_RE.match(s):
            out += pictures(s, base, counter)
        elif re.match(r"^#{1,4}\s", ln):
            level, text = len(ln) - len(ln.lstrip("#")), ln.lstrip("#").strip()
            if level <= 2:
                out.append(heading(text))
            else:
                out.append(Paragraph(inline(text), H3))
        elif s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            out.append(spaced(table(rows), 4, 9))
            continue
        elif s.startswith(">"):
            block = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                block.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            kind = box_kind(next((b for b in block if b.strip()), ""))
            rows = []
            for b in block:
                m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)", b)
                if m:
                    rows.append(bullet(m.group(3), len(m.group(1)), m.group(2)))
                elif b.strip():
                    rows.append(Paragraph(inline(b.strip()), ParagraphStyle("bx", parent=BODY, spaceAfter=0)))
            out.append(spaced(boxed(rows, kind), 4, 9))
            continue
        elif re.match(r"^\s*([-*]|\d+\.)\s+", ln):
            m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)", ln)
            out.append(bullet(m.group(3), len(m.group(1)), m.group(2)))
        elif s == "---":
            out.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor(RULE), spaceBefore=6, spaceAfter=6))
        elif s:
            out.append(Paragraph(inline(s), BODY))
        i += 1
    return out


def decorate(label: str):
    def draw(c, d):
        c.saveState()
        c.setFillColor(colors.HexColor(DEEP)); c.rect(0, PAGE_H - 7, PAGE_W * 0.78, 7, stroke=0, fill=1)
        c.setFillColor(colors.HexColor(ORANGE)); c.rect(PAGE_W * 0.78, PAGE_H - 7, PAGE_W * 0.22, 7, stroke=0, fill=1)
        if d.page > 1:
            c.setFont(SANS, 7.2); c.setFillColor(colors.HexColor(MUTE))
            c.drawString(MARGIN, PAGE_H - 0.95 * cm, f"AI AUDIT ACT KP26 · {label.title() if label.isupper() else label}")
        c.setStrokeColor(colors.HexColor(RULE)); c.setLineWidth(0.6); c.line(MARGIN, 1.35 * cm, PAGE_W - MARGIN, 1.35 * cm)
        c.setFont(SANS, 6.6); c.setFillColor(colors.HexColor(INK2))
        c.drawString(MARGIN, 0.95 * cm, FOOT)
        c.drawRightString(PAGE_W - MARGIN, 0.95 * cm, f"page {d.page}")
        c.restoreState()
    return draw


def sources(path: Path) -> dict[str, str]:
    """SHA-256 of a document and of every picture in it."""
    used = [path] + [path.parent / src for _, src, _ in IMG_RE.findall(path.read_text(encoding="utf-8"))]
    return {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in used}


def main(argv: list[str]) -> None:
    record = ROOT / "docs" / "pdf" / "sources.json"               # lets checks/ see a PDF that is older than its source
    made = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    for src, dst, label in JOBS:
        if argv and not any(a.lower() in src.lower() or a.lower() in dst.lower() for a in argv):
            continue
        path = ROOT / src
        globals()["BASE"] = path.parent
        md = path.read_text(encoding="utf-8")
        title = plain(md.splitlines()[0].lstrip("# ").strip())
        doc = SimpleDocTemplate(str(ROOT / dst), pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
                                topMargin=1.5 * cm, bottomMargin=1.7 * cm, title=title,
                                author="KEYUR SHAILESHKUMAR PATEL", subject="AI AUDIT ACT KP26",
                                creator="AI AUDIT ACT KP26 tools/make_docs_pdfs.py")
        deco = decorate(label)
        doc.build(render(md, path.parent, label), onFirstPage=deco, onLaterPages=deco)
        made[dst] = {"pdf": hashlib.sha256((ROOT / dst).read_bytes()).hexdigest(), "sources": sources(path)}
        print("written", dst, f"({(ROOT / dst).stat().st_size / 1e6:.1f} MB)")
    record.write_text(json.dumps(made, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
