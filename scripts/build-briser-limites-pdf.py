#!/usr/bin/env python3
"""Construit le fascicule PDF « Trois Jours contre les Attaques au Travail »
à partir du markdown, mis en page façon maison (A5, papier crème, cadre doré),
avec couverture pleine page, sommaire paginé et numéros de page en pied.

Rendu par Chrome sans interface (deux passes : la première mesure la position
des sections pour remplir le sommaire, la seconde produit le PDF final) ; les
numéros de page sont ensuite estampés par PyMuPDF. Repli ReportLab si Chrome
abandonne (sans sommaire paginé).

Usage : python3 scripts/build-attaques-travail-pdf.py [--out=chemin.pdf]
"""
import argparse
import html
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / "Trois-Jours-pour-Briser-les-Limites"
STEM = "Trois-Jours-pour-Briser-les-Limites"
SRC = BOOK / f"{STEM}-FR.md"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

TITLE = "Trois Jours pour Briser les Limites"
SUB1 = "Office du soir — à dire trois soirs de suite"
SUB2 = "Pour l'homme arrêté dans son avancement"

# Entrées du sommaire : (libellé affiché, texte à rechercher dans le PDF rendu).
TOC = [
    ("Les invocations d'ouverture", "1. Les invocations"),
    ("Jour premier — Nommer la limite et rompre la stagnation", "2. Jour premier"),
    ("Jour deuxième — Ouvrir les portes et racheter les années perdues", "3. Jour deuxième"),
    ("Jour troisième — Monter, prendre possession et sceller", "4. Jour troisième"),
    ("L'office bref", "5. L'office bref"),
    ("Sources", "6. Sources"),
]


def typo(s):
    s = re.sub(r" (?=[:;!?»])", " ", s)
    return re.sub(r"« ", "« ", s)


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    return typo(text)


def markdown_to_html(text):
    lines = text.splitlines()
    out, para, quote, listing = [], [], [], None

    def flush_para():
        if para:
            raw = " ".join(x.strip() for x in para).strip()
            cls = ""
            if re.fullmatch(r"\*[^*].*[^*]\*", raw):
                if re.match(r"\*\s*Rubrique\b", raw):
                    cls = "rubrique"
                elif re.match(r"\*\s*Sources?\b", raw):
                    cls = "source"
                else:
                    cls = "note"
            attr = f' class="{cls}"' if cls else ""
            out.append(f"<p{attr}>" + "<br>\n".join(inline(x) for x in para) + "</p>")
            para.clear()

    def flush_quote():
        if quote:
            paras, cur = [], []
            for ln in quote:
                if ln.strip():
                    cur.append(ln.strip())
                elif cur:
                    paras.append(cur); cur = []
            if cur:
                paras.append(cur)
            out.append("<blockquote>" + "".join(
                "<p>" + inline(" ".join(p)) + "</p>" for p in paras) + "</blockquote>")
            quote.clear()

    def flush_list():
        nonlocal listing
        if listing:
            tag, items = listing
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            listing = None

    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            flush_para(); flush_quote(); flush_list(); i += 1; continue
        if re.fullmatch(r"\s*---+\s*", line):
            flush_para(); flush_quote(); flush_list(); out.append("<hr>"); i += 1; continue
        hm = re.match(r"^(#{1,3})\s+(.+?)\s*#*\s*$", line)
        if hm:
            flush_para(); flush_quote(); flush_list()
            level = len(hm[1]); out.append(f"<h{level}>{inline(hm[2])}</h{level}>"); i += 1; continue
        if line.lstrip().startswith(">"):
            flush_para(); flush_list(); quote.append(re.sub(r"^\s*> ?", "", line)); i += 1; continue
        lm = re.match(r"^\s*(?:[-*+]\s+|\d+\.\s+)(.*)$", line)
        if lm:
            flush_para(); flush_quote()
            tag = "ol" if re.match(r"^\s*\d+\.", line) else "ul"
            if listing and listing[0] != tag: flush_list()
            if not listing: listing = (tag, [])
            listing[1].append(lm[1]); i += 1; continue
        flush_quote(); flush_list(); para.append(line.strip()); i += 1
    flush_para(); flush_quote(); flush_list()
    return "\n".join(out)


def sommaire_html(numbers=None):
    """Construit la page Sommaire. numbers : liste des numéros de page (ou None)."""
    rows = []
    for idx, (label, _) in enumerate(TOC):
        num = "" if numbers is None else str(numbers[idx])
        rows.append(
            f'<li><span class="toc-label">{html.escape(label)}</span>'
            f'<span class="toc-dots"></span>'
            f'<span class="toc-num">{num}</span></li>'
        )
    return ('<section class="sommaire"><h1 class="sommaire-h">Sommaire</h1>'
            '<div class="toc-rule"></div><ol class="toc">' + "".join(rows) + "</ol></section>")


CSS = """
@page { size: A4; margin: 24mm 28mm 24mm; }
@page:first { margin: 0; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family:'EB Garamond',Georgia,serif; background:#f8f2e3; color:#2b2619; font-size:12.5pt; line-height:1.55; margin:0; padding:0; }

/* Couverture — pleine page, sans débordement */
.cover { position:relative; height:297mm; overflow:hidden; page-break-after:always; break-after:page;
  background:#17233c; color:#f4eedf; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:32mm; }
.cover:before { content:''; position:absolute; inset:14mm; border:1.5px solid #c3a95f; }
.cover:after { content:''; position:absolute; inset:16mm; border:.5px solid #c3a95f; }
.cover .glyph { font-size:34pt; color:#c9ad63; margin-bottom:12mm; }
.cover h1 { font:600 31pt/1.22 'Playfair Display',serif; letter-spacing:.03em; color:#f2e7c9; text-transform:uppercase; max-width:150mm; margin:0; }
.cover .rule { width:36mm; height:1px; background:#c3a95f; margin:11mm auto; }
.cover p { font:italic 15pt/1.5 'EB Garamond',serif; color:#e6dcc3; margin:2mm 0; }

/* Sommaire */
.sommaire { page-break-after:always; break-after:page; padding-top:6mm; }
.sommaire-h { font:600 26pt/1.2 'Playfair Display',serif; text-align:center; color:#17233c; margin:0 0 2mm; text-transform:uppercase; letter-spacing:.06em; }
.toc-rule { width:26mm; height:1px; background:#c3a95f; margin:0 auto 10mm; }
ol.toc { list-style:none; margin:0; padding:0 2mm; }
ol.toc li { display:flex; align-items:baseline; margin:0 0 6.5mm; font-size:13pt; color:#2a2620; }
.toc-label { font-weight:500; }
.toc-dots { flex:1 1 auto; margin:0 2mm; border-bottom:.6pt dotted #b9a876; transform:translateY(-2px); }
.toc-num { font-variant-numeric:tabular-nums; color:#5a5340; }

main { padding:0 1mm; }
main h1 { font:600 23pt/1.26 'Playfair Display',serif; text-align:center; color:#17233c; margin:0 0 1mm; padding-top:3mm; page-break-before:always; }
main h1:first-of-type { page-break-before:avoid; }
main h1::after { content:"\\2756"; display:block; text-align:center; color:#c3a95f; font-size:13pt; font-weight:400; margin:3mm auto 7mm; }
main h2 { font:600 17.5pt/1.3 'Playfair Display',serif; color:#243149; margin:9mm 0 3mm; page-break-after:avoid; }
main h3 { font:600 13.5pt/1.32 'Playfair Display',serif; color:#2a3a57; margin:7mm 0 1.5mm; page-break-after:avoid; break-after:avoid; }
p { margin:0 0 3mm; orphans:3; widows:3; text-align:justify; }
strong { font-weight:600; color:#1f2a44; }
blockquote { margin:3mm 1mm 4mm; padding:2.5mm 4mm 2.5mm 5mm; border-left:2pt solid #c3a95f; background:#fdf9ef; color:#332d1f; orphans:3; widows:3; }
blockquote p { margin:0 0 2mm; text-align:left; }
blockquote p:last-child { margin-bottom:0; }
.rubrique { font-size:9pt; line-height:1.4; color:#8a7a52; text-align:left; margin:0 0 2mm; page-break-after:avoid; break-after:avoid; break-inside:avoid; }
.source { font-size:8.6pt; color:#8c8470; text-align:right; margin:1mm 0 4mm; }
.note { text-align:center; color:#5a5340; font-size:10.5pt; margin:2mm 6mm 4mm; }
ul,ol { padding-left:7mm; margin:1mm 0 4mm; } li { margin:0 0 1.6mm; text-align:justify; }
main hr { border:0; border-top:.5pt solid #c3a95f; width:30%; margin:6mm auto; }
"""


def document(toc_numbers=None):
    body = markdown_to_html(SRC.read_text(encoding="utf-8"))
    body = re.sub(r"^<h1>.*?</h1>\s*", "", body, count=1)  # titre repris sur la couverture
    fonts = ("https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400"
             "&family=Playfair+Display:wght@500;600;700&display=swap")
    return (f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>{html.escape(TITLE)}</title>'
            f'<link rel="stylesheet" href="{fonts}"><style>{CSS}</style></head><body>'
            f'<section class="cover"><div class="glyph">&#10015;</div><h1>{html.escape(TITLE)}</h1>'
            f'<div class="rule"></div><p>{html.escape(SUB1)}</p><p>{html.escape(SUB2)}</p></section>'
            f'{sommaire_html(toc_numbers)}'
            f'<main>{body}</main></body></html>')


def render(page_html, out_pdf, workdir):
    page = Path(workdir) / "livret.html"
    page.write_text(page_html, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={Path(workdir) / 'chrome-profile'}",
                    "--virtual-time-budget=30000", f"--print-to-pdf={out_pdf}", page.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def toc_pages(pdf_path):
    """Numéro de page affiché (couverture = non numérotée) de chaque section."""
    import fitz
    doc = fitz.open(str(pdf_path))
    numbers = []
    for _, needle in TOC:
        found = None
        for pno in range(doc.page_count):
            if doc.load_page(pno).search_for(needle, quads=False):
                found = pno  # index 0 = couverture ; le pied affiche « index »
                break
        numbers.append(found if found is not None else "")
    doc.close()
    return numbers


def stamp_page_numbers(pdf_path):
    """Numéros de page centrés en pied, à partir de la page 2 (couverture nue)."""
    import fitz
    doc = fitz.open(str(pdf_path))
    for pno in range(doc.page_count):
        if pno == 0:
            continue
        page = doc.load_page(pno)
        w, h = page.rect.width, page.rect.height
        label = f"— {pno} —"
        fs = 8.5
        tw = fitz.get_text_length(label, fontname="helv", fontsize=fs)
        page.insert_text((w / 2 - tw / 2, h - 24), label, fontname="helv",
                         fontsize=fs, color=(0.47, 0.44, 0.38))
    doc.saveIncr()
    doc.close()


def build(out):
    with tempfile.TemporaryDirectory(prefix="limites-pdf-", dir=ROOT) as td:
        pdf = Path(td) / "livret.pdf"
        try:
            # Passe 1 : mesurer la position des sections.
            render(document(None), pdf, td)
            numbers = toc_pages(pdf)
            # Passe 2 : sommaire paginé, puis estampage des numéros.
            render(document(numbers), pdf, td)
            stamp_page_numbers(pdf)
        except (subprocess.CalledProcessError, OSError, ImportError) as exc:
            print(f"Chrome/PyMuPDF indisponible ({exc}); rendu de secours ReportLab.")
            fallback_pdf(pdf)
        out.write_bytes(pdf.read_bytes())
    pages = ""
    try:
        from pypdf import PdfReader
        pages = f"{len(PdfReader(str(out)).pages)} pages, "
    except Exception:
        pass
    print(f"{out}: {pages}{out.stat().st_size:,} octets")


def fallback_pdf(output):
    """Repli ReportLab (coulé) pour les runners où Chrome s'interrompt."""
    import markdown
    from bs4 import BeautifulSoup, NavigableString, Tag
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (BaseDocTemplate, Frame, PageBreak, PageTemplate,
                                    Paragraph, Spacer, HRFlowable, ListFlowable, ListItem)

    source = re.sub(r"^# .+\n+", "", SRC.read_text(encoding="utf-8"), count=1)
    soup = BeautifulSoup(markdown.markdown(source, extensions=["extra", "sane_lists"]), "html.parser")
    for name, path in (("Georgia", "/System/Library/Fonts/Supplemental/Georgia.ttf"),
                       ("Georgia-Bold", "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"),
                       ("Georgia-Italic", "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"),
                       ("Georgia-BoldItalic", "/System/Library/Fonts/Supplemental/Georgia Bold Italic.ttf")):
        if Path(path).exists(): pdfmetrics.registerFont(TTFont(name, path))
    pdfmetrics.registerFontFamily("Georgia", normal="Georgia", bold="Georgia-Bold",
                                  italic="Georgia-Italic", boldItalic="Georgia-BoldItalic")

    class Doc(BaseDocTemplate):
        def __init__(self, filename):
            super().__init__(filename, pagesize=A4, leftMargin=28*mm, rightMargin=28*mm,
                             topMargin=24*mm, bottomMargin=24*mm, title=TITLE)
            frame = Frame(self.leftMargin, self.bottomMargin, A4[0]-56*mm, A4[1]-48*mm, id="body")
            self.addPageTemplates([PageTemplate(id="all", frames=frame, onPage=self.paint)])
        def paint(self, canvas, doc):
            if doc.page == 1:
                canvas.saveState(); canvas.setFillColor(colors.HexColor("#182238")); canvas.rect(0,0,*A4,fill=1,stroke=0)
                canvas.setStrokeColor(colors.HexColor("#bda66d")); canvas.rect(16*mm,16*mm,A4[0]-32*mm,A4[1]-32*mm,fill=0,stroke=1)
                canvas.setFillColor(colors.HexColor("#f2e8cb")); canvas.setFont("Georgia-Bold",26)
                rows, row = [], ""
                for word in TITLE.upper().split():
                    test = (row+" "+word).strip()
                    if pdfmetrics.stringWidth(test,"Georgia-Bold",26) > A4[0]-64*mm: rows.append(row); row = word
                    else: row = test
                if row: rows.append(row)
                y = A4[1]*.60 + len(rows)*16
                for line in rows: canvas.drawCentredString(A4[0]/2,y,line); y -= 32
                canvas.setStrokeColor(colors.HexColor("#bda66d")); canvas.line(A4[0]/2-22*mm,y-8,A4[0]/2+22*mm,y-8)
                canvas.setFillColor(colors.HexColor("#e5dcc6")); canvas.setFont("Georgia-Italic",14)
                for sub in (SUB1, SUB2): y -= 30; canvas.drawCentredString(A4[0]/2,y,sub)
                canvas.restoreState()
            else:
                canvas.saveState(); canvas.setFont("Georgia",8); canvas.setFillColor(colors.HexColor("#776f60"))
                canvas.drawCentredString(A4[0]/2,12*mm,f"— {doc.page-1} —"); canvas.restoreState()

    styles = getSampleStyleSheet()
    body = ParagraphStyle("Book", parent=styles["BodyText"], fontName="Georgia", fontSize=11.5,
                          leading=16, alignment=TA_JUSTIFY, spaceAfter=6, textColor=colors.HexColor("#28251f"))
    quote = ParagraphStyle("Quote", parent=body, leftIndent=12, textColor=colors.HexColor("#3a3528"))
    headings = [ParagraphStyle(f"H{i}", parent=body, fontName="Georgia-Bold", fontSize=s,
                               leading=s*1.23, alignment=TA_CENTER if i==1 else TA_LEFT,
                               spaceBefore=15 if i<3 else 9, spaceAfter=8, keepWithNext=True)
                for i, s in ((1,22),(2,17),(3,13))]
    story = [Spacer(1,1), PageBreak()]

    def markup(node):
        if isinstance(node, NavigableString): return html.escape(str(node))
        if not isinstance(node, Tag): return ""
        inner = "".join(markup(c) for c in node.children)
        return f"<{node.name}>{inner}</{node.name}>" if node.name in ("b","strong","i","em","br") else inner

    for node in soup.contents:
        if not isinstance(node, Tag): continue
        if node.name in ("h1","h2","h3"):
            story.append(Paragraph(markup(node), headings[int(node.name[1])-1]))
        elif node.name == "p" and node.get_text(strip=True):
            story.append(Paragraph(markup(node), body))
        elif node.name == "blockquote":
            story.append(Paragraph("<i>"+markup(node)+"</i>", quote))
        elif node.name in ("ul","ol"):
            items = [ListItem(Paragraph(markup(li), body)) for li in node.find_all("li", recursive=False)]
            story.append(ListFlowable(items, bulletType="1" if node.name=="ol" else "bullet", leftIndent=12))
        elif node.name == "hr":
            story.append(HRFlowable(width="35%", hAlign="CENTER", spaceBefore=8, spaceAfter=8))
    Doc(str(output)).build(story)


def main():
    global SRC, TITLE, SUB1, SUB2
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--src", default=str(SRC))
    ap.add_argument("--out", default=str(BOOK / f"{STEM}-FR.pdf"))
    ap.add_argument("--title", default=TITLE)
    ap.add_argument("--sub1", default=SUB1)
    ap.add_argument("--sub2", default=SUB2)
    a = ap.parse_args()
    SRC = Path(a.src); TITLE = a.title; SUB1 = a.sub1; SUB2 = a.sub2
    build(Path(a.out))


if __name__ == "__main__":
    main()
