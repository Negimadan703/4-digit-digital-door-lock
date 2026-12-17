"""Build PROJECT_REPORT.md and PROJECT_REPORT.pdf from the Markdown sources.

The Markdown files under docs/report are the single source of truth.  A small
parser turns them into ReportLab flowables so the PDF and the GitHub Markdown
never drift apart.
"""
import os
import re
import sys
import textwrap

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, Image, KeepTogether,
                                ListFlowable, ListItem, NextPageTemplate,
                                PageBreak, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FONT_DIR = r"C:\Windows\Fonts"


def register_fonts():
    try:
        pdfmetrics.registerFont(TTFont("Body", os.path.join(FONT_DIR, "arial.ttf")))
        pdfmetrics.registerFont(TTFont("Body-Bold", os.path.join(FONT_DIR, "arialbd.ttf")))
        pdfmetrics.registerFont(TTFont("Body-Italic", os.path.join(FONT_DIR, "ariali.ttf")))
        pdfmetrics.registerFont(TTFont("Body-BoldItalic", os.path.join(FONT_DIR, "arialbi.ttf")))
        pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold",
                                      italic="Body-Italic", boldItalic="Body-BoldItalic")
        pdfmetrics.registerFont(TTFont("Mono", os.path.join(FONT_DIR, "consola.ttf")))
    except Exception:
        pass


register_fonts()
BODY = "Body" if "Body" in pdfmetrics.getRegisteredFontNames() else "Helvetica"
BOLD = "Body-Bold" if "Body-Bold" in pdfmetrics.getRegisteredFontNames() else "Helvetica-Bold"
ITAL = "Body-Italic" if "Body-Italic" in pdfmetrics.getRegisteredFontNames() else "Helvetica-Oblique"
MONO = "Mono" if "Mono" in pdfmetrics.getRegisteredFontNames() else "Courier"

INK = colors.HexColor("#1f2a37")
MUTED = colors.HexColor("#5b6b7f")
RULE = colors.HexColor("#b8c2cc")
HEAD_BG = colors.HexColor("#2c3e50")
ROW_BG = colors.HexColor("#f2f5f8")

ss = getSampleStyleSheet()
S = {
    "h1": ParagraphStyle("h1", fontName=BOLD, fontSize=17, leading=21, textColor=INK,
                         spaceBefore=4, spaceAfter=10),
    "h2": ParagraphStyle("h2", fontName=BOLD, fontSize=12.5, leading=15.5, textColor=INK,
                         spaceBefore=12, spaceAfter=5),
    "h3": ParagraphStyle("h3", fontName=BOLD, fontSize=10.8, leading=13.5, textColor=INK,
                         spaceBefore=9, spaceAfter=4),
    "p": ParagraphStyle("p", fontName=BODY, fontSize=9.8, leading=14.4, textColor=INK,
                        alignment=TA_JUSTIFY, spaceAfter=6),
    "bullet": ParagraphStyle("bullet", fontName=BODY, fontSize=9.8, leading=14.0,
                             textColor=INK, alignment=TA_LEFT),
    "caption": ParagraphStyle("caption", fontName=ITAL, fontSize=8.3, leading=10.5,
                              textColor=MUTED, alignment=TA_CENTER, spaceBefore=4,
                              spaceAfter=12),
    "cell": ParagraphStyle("cell", fontName=BODY, fontSize=7.9, leading=9.6, textColor=INK),
    "cellh": ParagraphStyle("cellh", fontName=BOLD, fontSize=7.9, leading=9.6,
                            textColor=colors.white),
}


# --------------------------------------------------------------- markdown
def inline(s):
    s = s.replace("<br/>", "\x00").replace("<br>", "\x00")
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = s.replace("\x00", "<br/>")
    s = re.sub(r"`([^`]+)`", r'<font name="%s" size="8.4">\1</font>' % MONO, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", s)
    s = s.replace("⁴", "<super>4</super>").replace("²", "<super>2</super>")
    return s


def clean(s):
    s = s.replace("⁴", "^4").replace("²", "^2")
    return s


def parse(md, in_toc=True):
    flow = []
    lines = md.splitlines()
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.startswith("<!--"):
            while i < n and "-->" not in lines[i]:
                i += 1
            i += 1
            continue
        if line.startswith("# "):
            if flow:
                flow.append(PageBreak())
            h = line[2:].strip()
            p = Paragraph(inline(h), S["h1"])
            flow.append(_toc_heading(p, 0, h, in_toc))
            i += 1
            continue
        if line.startswith("## "):
            h = line[3:].strip()
            p = Paragraph(inline(h), S["h2"])
            flow.append(_toc_heading(p, 1, h, in_toc))
            i += 1
            continue
        if line.startswith("### "):
            h = line[4:].strip()
            flow.append(Paragraph(inline(h), S["h3"]))
            i += 1
            continue
        if line.startswith("!["):
            m = re.match(r"!\[(.*?)\]\((.*?)\)", line)
            if m:
                cap, src = m.group(1), m.group(2)
                path = os.path.normpath(os.path.join(ROOT, "docs", "report", src))
                if os.path.exists(path):
                    iw, ih = PILImage.open(path).size
                    avail = 480
                    w = min(avail, iw)
                    h = w * ih / iw
                    if h > 520:
                        h = 520
                        w = h * iw / ih
                    flow.append(KeepTogether([Image(path, width=w, height=h),
                                              Paragraph(inline(cap), S["caption"])]))
                i += 1
                continue
        if line.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            rows = [r for r in rows if not re.match(r"^\|[\s:|-]+\|$", r)]
            data = []
            for r in rows:
                cells = [c.strip() for c in r.strip("|").split("|")]
                data.append(cells)
            if data:
                ncol = max(len(r) for r in data)
                body = []
                for ridx, r in enumerate(data):
                    r = r + [""] * (ncol - len(r))
                    style = S["cellh"] if ridx == 0 else S["cell"]
                    body.append([Paragraph(inline(c), style) for c in r])
                avail = 480
                widths = [avail / ncol] * ncol
                t = Table(body, colWidths=widths, repeatRows=1, hAlign="LEFT")
                t.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), HEAD_BG),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.4, RULE),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ROW_BG]),
                ]))
                flow.append(t)
                flow.append(Spacer(1, 8))
            continue
        if line.startswith("- "):
            items = []
            while i < n and lines[i].strip().startswith("- "):
                items.append(ListItem(Paragraph(inline(lines[i].strip()[2:]), S["bullet"]),
                                      leftIndent=12))
                i += 1
            flow.append(ListFlowable(items, bulletType="bullet", start="•",
                                     leftIndent=12, bulletFontSize=8))
            flow.append(Spacer(1, 4))
            continue
        if re.match(r"^\d+\.\s", line):
            items = []
            while i < n and re.match(r"^\d+\.\s", lines[i].strip()):
                txt = re.sub(r"^\d+\.\s", "", lines[i].strip())
                items.append(ListItem(Paragraph(inline(txt), S["bullet"]), leftIndent=14))
                i += 1
            flow.append(ListFlowable(items, bulletType="1", leftIndent=14,
                                     bulletFontName=BODY, bulletFontSize=9))
            flow.append(Spacer(1, 4))
            continue
        # paragraph
        buf = [line.strip()]
        i += 1
        while i < n and lines[i].strip() and not re.match(r"^(#|\||!\[|- |\d+\.\s)", lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        flow.append(Paragraph(inline(" ".join(buf)), S["p"]))
    return flow


class TocParagraph(Paragraph):
    def __init__(self, text, style, level, title, add):
        super().__init__(text, style)
        self._level = level
        self._title = title
        self._add = add


def _toc_heading(p, level, title, add):
    if not add:
        return p
    return TocParagraph(p.text, p.style, level, title, True)


PAGES = {}


class TOCLine(Flowable):
    """Single contents line with a dot leader and a right-aligned page number."""

    def __init__(self, level, title):
        Flowable.__init__(self)
        self.level = level
        self.title = title
        self.font_size = 9.7 if level == 0 else 9.1
        self.font = BOLD if level == 0 else BODY
        self.height = 16.5 if level == 0 else 13.6
        self.indent = 0 if level == 0 else 14

    def wrap(self, aw, ah):
        self.width = aw
        return aw, self.height

    def draw(self):
        c = self.canv
        y = 3 if self.level == 0 else 2
        c.setFont(self.font, self.font_size)
        c.setFillColor(INK)
        c.drawString(self.indent, y, self.title)
        num = str(PAGES.get(self.title, ""))
        c.drawRightString(self.width, y, num)
        start = self.indent + pdfmetrics.stringWidth(self.title, self.font, self.font_size) + 5
        end = self.width - pdfmetrics.stringWidth(num, self.font, self.font_size) - 5
        if end > start:
            c.setFont(BODY, 7.5)
            c.setFillColor(MUTED)
            x = start
            while x < end - 2:
                c.drawString(x, y, ".")
                x += 5.2


class ReportDoc(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, TocParagraph) and flowable._add:
            PAGES[flowable._title] = self.page


def cover_story():
    story = [Spacer(1, 18)]
    story.append(Paragraph("GRAPHIC ERA DEEMED TO BE UNIVERSITY",
                           ParagraphStyle("c1", fontName=BOLD, fontSize=16.5, leading=20,
                                          alignment=TA_CENTER, textColor=INK)))
    story.append(Spacer(1, 2))
    story.append(Paragraph("DEHRADUN, UTTARAKHAND — 248002",
                           ParagraphStyle("c2", fontName=BODY, fontSize=9.5, leading=13,
                                          alignment=TA_CENTER, textColor=MUTED)))
    story.append(Spacer(1, 6))
    story.append(_rule())
    story.append(Spacer(1, 26))
    story.append(Paragraph("A PROJECT REPORT ON",
                           ParagraphStyle("c3", fontName=BODY, fontSize=10, leading=14,
                                          alignment=TA_CENTER, textColor=MUTED)))
    story.append(Spacer(1, 10))
    story.append(Paragraph("4-DIGIT DIGITAL DOOR LOCK",
                           ParagraphStyle("c4", fontName=BOLD, fontSize=27, leading=32,
                                          alignment=TA_CENTER, textColor=INK)))
    story.append(Spacer(1, 4))
    story.append(Paragraph("Design and Implementation with 74LS TTL Logic",
                           ParagraphStyle("c5", fontName=ITAL, fontSize=12.5, leading=17,
                                          alignment=TA_CENTER, textColor=MUTED)))
    story.append(Spacer(1, 26))
    story.append(Paragraph(
        "Submitted in partial fulfilment of the requirements of the<br/>"
        "<b>Project-Based Learning (PBL) component</b><br/>"
        "of<br/>"
        "<b>TEC-302: Digital Electronics</b><br/>"
        "Third Semester, Bachelor of Technology<br/>"
        "Electronics and Communication Engineering",
        ParagraphStyle("c6", fontName=BODY, fontSize=10, leading=15,
                       alignment=TA_CENTER, textColor=INK)))
    story.append(Spacer(1, 34))
    story.append(Paragraph("<b>Submitted by</b>", ParagraphStyle(
        "c7", fontName=BODY, fontSize=9.5, alignment=TA_CENTER, textColor=MUTED)))
    story.append(Paragraph("<b>Madan Singh</b> &nbsp;|&nbsp; University Roll No. 2026946",
                           ParagraphStyle("c8", fontName=BODY, fontSize=11, leading=15,
                                          alignment=TA_CENTER, textColor=INK)))
    story.append(Spacer(1, 16))
    story.append(Paragraph("<b>Under the supervision of</b>", ParagraphStyle(
        "c9", fontName=BODY, fontSize=9.5, alignment=TA_CENTER, textColor=MUTED)))
    story.append(Paragraph("<b>Prof. (Dr.) Vikas Rathi</b>",
                           ParagraphStyle("c10", fontName=BODY, fontSize=11, leading=15,
                                          alignment=TA_CENTER, textColor=INK)))
    story.append(Spacer(1, 30))
    story.append(Paragraph("DEPARTMENT OF ELECTRONICS AND COMMUNICATION ENGINEERING",
                           ParagraphStyle("c11", fontName=BOLD, fontSize=9.5, leading=13,
                                          alignment=TA_CENTER, textColor=INK)))
    story.append(Paragraph("Session 2025–26",
                           ParagraphStyle("c12", fontName=BODY, fontSize=9.5,
                                          alignment=TA_CENTER, textColor=MUTED)))
    return story


def _rule():
    t = Table([[""]], colWidths=[480], rowHeights=[1.2])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), HEAD_BG),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return t


def on_page(canvas, doc):
    canvas.saveState()
    w, h = A4
    if doc.page > 1:
        canvas.setFont(BODY, 7.4)
        canvas.setFillColor(MUTED)
        canvas.drawString(55, h - 32, "4-Digit Digital Door Lock  |  TEC-302 PBL")
        canvas.drawRightString(w - 55, h - 32, "Graphic Era Deemed to be University")
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.5)
        canvas.line(55, h - 37, w - 55, h - 37)
        canvas.setFont(BODY, 8)
        canvas.drawCentredString(w / 2, 30, str(doc.page))
    canvas.restoreState()


def on_cover(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(HEAD_BG)
    canvas.setLineWidth(1.6)
    canvas.rect(28, 28, A4[0] - 56, A4[1] - 56)
    canvas.setLineWidth(0.5)
    canvas.rect(33, 33, A4[0] - 66, A4[1] - 66)
    canvas.restoreState()


def toc_lines(content_md):
    raw = []
    for line in content_md.splitlines():
        if line.startswith("## "):
            raw.append((1, line[3:].strip()))
        elif line.startswith("# "):
            raw.append((0, line[2:].strip()))
    out = []
    i = 0
    while i < len(raw):
        level, title = raw[i]
        # Keep a section heading on the same page as its first subheading.
        if level == 0 and i + 1 < len(raw) and raw[i + 1][0] == 1:
            out.append(KeepTogether([TOCLine(0, title), TOCLine(1, raw[i + 1][1])]))
            i += 2
        else:
            out.append(TOCLine(level, title))
            i += 1
    return out


def make_story(front_md, content_md):
    story = cover_story()
    story.append(NextPageTemplate("Body"))
    story.append(PageBreak())
    story += parse(front_md, in_toc=False)
    story.append(PageBreak())
    story.append(Paragraph("Contents", S["h1"]))
    story.append(Spacer(1, 6))
    story += toc_lines(content_md)
    story.append(PageBreak())
    story += parse(content_md, in_toc=True)
    return story


def build_pdf(front_md, content_md):
    path = os.path.join(ROOT, "PROJECT_REPORT.pdf")
    PAGES.clear()
    for _ in range(2):
        doc = ReportDoc(path, pagesize=A4, leftMargin=55, rightMargin=55,
                        topMargin=58, bottomMargin=52,
                        title="4-Digit Digital Door Lock — Project Report",
                        author="Madan Singh")
        frame_cover = Frame(55, 55, A4[0] - 110, A4[1] - 110, id="cover")
        frame_body = Frame(55, 52, A4[0] - 110, A4[1] - 110, id="body")
        doc.addPageTemplates([
            PageTemplate(id="Cover", frames=[frame_cover], onPage=on_cover),
            PageTemplate(id="Body", frames=[frame_body], onPage=on_page),
        ])
        doc.build(make_story(front_md, content_md))
    print("PDF written:", path, "| pages indexed:", len(PAGES))


def build_markdown(front_md, content_md):
    cover = f"""# 4-Digit Digital Door Lock

**Design and Implementation with 74LS TTL Logic**

Project Report submitted for the Project-Based Learning (PBL) component of
**TEC-302: Digital Electronics**, Third Semester, B.Tech Electronics and Communication Engineering,
Graphic Era Deemed to be University, Dehradun.

**Submitted by:** Madan Singh (University Roll No. 2026946)
**Supervisor:** Prof. (Dr.) Vikas Rathi
**Session:** 2025–26

> This Markdown file is the source text of `PROJECT_REPORT.pdf`. Figure previews are in
> `images/`; the editable SVG sources are in `docs/diagrams/`.

---

"""
    toc = ["## Contents\n"]
    for line in content_md.splitlines():
        if line.startswith("# "):
            toc.append(f"- {line[2:].strip()}")
        elif line.startswith("## "):
            toc.append(f"  - {line[3:].strip()}")
    out = cover + front_md.strip() + "\n\n" + "\n".join(toc) + "\n\n---\n\n" + content_md.strip() + "\n"
    out = out.replace("../../images/", "images/")
    out = clean(out)
    path = os.path.join(ROOT, "PROJECT_REPORT.md")
    open(path, "w", encoding="utf-8").write(out)
    print("Markdown written:", path)


if __name__ == "__main__":
    front = open(os.path.join(ROOT, "docs", "report", "00_front_matter.md"), encoding="utf-8").read()
    content = (open(os.path.join(ROOT, "docs", "report", "01_content.md"), encoding="utf-8").read()
               + "\n\n" + open(os.path.join(ROOT, "docs", "report", "02_content.md"), encoding="utf-8").read())
    build_pdf(front, content)
    build_markdown(front, content)
