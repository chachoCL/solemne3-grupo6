"""Renderiza el informe (lista de bloques) a DOCX (python-docx) y a HTML->PDF (Chrome headless).
Bloques: ("h1", txt) ("h2", txt) ("p", txt con **negrita**) ("table", [cabecera, filas...], anchos_opcional) ("img", ruta, ancho_cm, pie) ("pb",)
"""
import html, re, shutil, subprocess
from pathlib import Path
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Arial"
BODY = 11
TABLE = 9


def _runs(par, text, size=BODY, bold_all=False):
    text = text.replace("`", "")
    for i, chunk in enumerate(re.split(r"\*\*", text)):
        for j, sub in enumerate(re.split(r"\*", chunk)):
            if not sub:
                continue
            r = par.add_run(sub)
            r.bold = bold_all or (i % 2 == 1)
            r.italic = (j % 2 == 1)
            r.font.size = Pt(size); r.font.name = FONT


def _shade(cell, hex_):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_)
    tcPr.append(sh)


def to_docx(blocks, cover, path):
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(BODY)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    pf = st.paragraph_format; pf.space_after = Pt(3); pf.space_before = Pt(0); pf.line_spacing = 1.0
    for s in doc.sections:
        s.top_margin = s.bottom_margin = s.left_margin = s.right_margin = Cm(2.5)
    # portada
    for _ in range(5):
        doc.add_paragraph()
    for line, size, bold in cover:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _runs(p, line, size, bold)
    doc.add_page_break()
    for b in blocks:
        k = b[0]
        if k in ("h1", "h2"):
            p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(6 if k == "h1" else 3)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(b[1]); r.bold = True; r.font.name = FONT; r.font.size = Pt(12 if k == "h1" else BODY)
            r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F) if k == "h1" else RGBColor(0x2E, 0x5C, 0x8A)
        elif k == "p":
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; _runs(p, b[1])
        elif k == "table":
            rows = b[1]
            t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"
            for i, row in enumerate(rows):
                for j, val in enumerate(row):
                    c = t.cell(i, j); c.text = ""
                    par = c.paragraphs[0]; par.paragraph_format.space_after = Pt(0)
                    _runs(par, str(val), TABLE, bold_all=(i == 0))
                    if i == 0:
                        _shade(c, "DCE6F0")
            if len(b) > 2 and b[2]:
                for j, w in enumerate(b[2]):
                    for row in t.rows:
                        row.cells[j].width = Cm(w)
            doc.add_paragraph().paragraph_format.space_after = Pt(0)
        elif k == "img":
            doc.add_picture(str(b[1]), width=Cm(b[2]))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            if len(b) > 3 and b[3]:
                p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; _runs(p, b[3], 9)
        elif k == "pb":
            doc.add_page_break()
    doc.save(path)


def _inline(t):
    t = t.replace("`", "")
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)


def _chrome():
    for c in ("google-chrome", "chromium", "chrome", "msedge"):
        if shutil.which(c):
            return shutil.which(c)
    for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"):
        if Path(c).exists():
            return c
    raise FileNotFoundError("No se encontró Chrome/Edge para generar el PDF")


def to_pdf(blocks, cover, path, workdir):
    css = f"""@page {{ size: Letter; margin: 2.5cm; }}
    body {{ font-family: Arial, 'Liberation Sans', sans-serif; font-size: {BODY}pt; line-height: 1.15; margin: 0; }}
    p {{ margin: 0 0 4pt 0; text-align: justify; }}
    h1 {{ font-size: 12pt; color: #1F3A5F; margin: 8pt 0 3pt; break-after: avoid; }}
    h2 {{ font-size: {BODY}pt; color: #2E5C8A; margin: 5pt 0 2pt; break-after: avoid; }}
    table {{ border-collapse: collapse; width: 100%; font-size: {TABLE}pt; margin: 2pt 0 6pt; break-inside: avoid; }}
    td, th {{ border: 0.6pt solid #666; padding: 1.5pt 3pt; vertical-align: top; text-align: left; }}
    th {{ background: #DCE6F0; }}
    .cover {{ text-align: center; padding-top: 6cm; page-break-after: always; }}
    .fig {{ text-align: center; break-inside: avoid; margin: 2pt 0 4pt; }} .fig div {{ font-size: 9pt; }}
    .pb {{ page-break-after: always; }}"""
    out = [f"<html><head><meta charset='utf-8'><title>Informe Solemne III · Grupo 6</title><style>{css}</style></head><body><div class='cover'>"]
    for line, size, bold in cover:
        out.append(f"<p style='text-align:center;font-size:{size}pt;{'font-weight:bold;' if bold else ''}margin:0 0 8pt'>{_inline(line)}</p>")
    out.append("</div>")
    for b in blocks:
        k = b[0]
        if k in ("h1", "h2"):
            out.append(f"<{k}>{_inline(b[1])}</{k}>")
        elif k == "p":
            out.append(f"<p>{_inline(b[1])}</p>")
        elif k == "table":
            rows = b[1]
            out.append("<table><tr>" + "".join(f"<th>{_inline(str(c))}</th>" for c in rows[0]) + "</tr>")
            for r in rows[1:]:
                out.append("<tr>" + "".join(f"<td>{_inline(str(c))}</td>" for c in r) + "</tr>")
            out.append("</table>")
        elif k == "img":
            cap = f"<div>{_inline(b[3])}</div>" if len(b) > 3 and b[3] else ""
            out.append(f"<div class='fig'><img src='{Path(b[1]).resolve().as_uri()}' style='width:{b[2]}cm'>{cap}</div>")
        elif k == "pb":
            out.append("<div class='pb'></div>")
    out.append("</body></html>")
    hp = Path(workdir) / "informe.html"; hp.write_text("\n".join(out), encoding="utf-8")
    subprocess.run([_chrome(), "--headless=new", "--no-sandbox", f"--user-data-dir={workdir}/chrome-tmp",
                    "--no-pdf-header-footer", f"--print-to-pdf={path}", hp.resolve().as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
