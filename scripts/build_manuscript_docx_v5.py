"""Build the revised manuscript .docx from manuscript_v5.md (python-docx)."""
import re, sys
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

MD = Path(sys.argv[1]); OUT = Path(sys.argv[2]); IMG = Path(sys.argv[3])
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"): setattr(sec, m, Inches(1))
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.15
for lvl, size in ((1, 13), (2, 12), (3, 11)):
    h = doc.styles[f"Heading {lvl}"]; h.font.name = "Times New Roman"; h.font.size = Pt(size); h.font.bold = True; h.font.italic = lvl == 3
    h.font.color.rgb = RGBColor(0, 0, 0); h.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    h.paragraph_format.space_before = Pt(12 if lvl == 1 else 8); h.paragraph_format.space_after = Pt(4)

INLINE = re.compile(r"\*\*(.+?)\*\*|(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)|\^(.+?)\^")
def add_runs(p, text, size=None, italic_all=False):
    pos = 0
    for m in INLINE.finditer(text):
        if m.start() > pos: r = p.add_run(text[pos:m.start()]); r.italic = italic_all
        if m.group(1): r = p.add_run(m.group(1)); r.bold = True
        elif m.group(2): r = p.add_run(m.group(2)); r.italic = True
        else: r = p.add_run(m.group(3)); r.font.superscript = True
        pos = m.end()
    if pos < len(text): r = p.add_run(text[pos:]); r.italic = italic_all
    if size:
        for r in p.runs: r.font.size = Pt(size)

def set_cell_border(cell, **kw):
    tcPr = cell._tc.get_or_add_tcPr(); b = OxmlElement("w:tcBorders")
    for edge in ("top", "bottom"):
        if edge in kw:
            el = OxmlElement(f"w:{edge}"); el.set(qn("w:val"), "single"); el.set(qn("w:sz"), str(kw[edge])); el.set(qn("w:color"), "000000"); b.append(el)
    for edge in ("left", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}"); el.set(qn("w:val"), "nil"); b.append(el)
    tcPr.append(b)

def add_table(rows):
    ncol = len(rows[0]); t = doc.add_table(rows=len(rows), cols=ncol); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    for i, row in enumerate(rows):
        for j, txt in enumerate(row):
            c = t.cell(i, j); c.text = ""; p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.0
            add_runs(p, txt.strip(), size=9)
            if i == 0:
                for r in p.runs: r.bold = True
                set_cell_border(c, top=8, bottom=4)
            elif i == len(rows) - 1: set_cell_border(c, bottom=8)
            else: set_cell_border(c)
    doc.add_paragraph()

lines = MD.read_text(encoding="utf-8").splitlines()
i = 0; meta = {}
while i < len(lines) and lines[i].startswith("% "):
    k, v = lines[i][2:].split(":", 1); meta[k.strip()] = v.strip(); i += 1
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; r = p.add_run(meta["TITLE"]); r.bold = True; r.font.size = Pt(15)
p = doc.add_paragraph(); add_runs(p, meta["AUTHORS"], size=11)
p = doc.add_paragraph(); add_runs(p, meta["AFFIL"], size=10, italic_all=True)
p = doc.add_paragraph(); add_runs(p, meta["CORR"], size=10, italic_all=True)

while i < len(lines):
    ln = lines[i].rstrip()
    if not ln: i += 1; continue
    if ln.startswith("# "): doc.add_heading(ln[2:], 1)
    elif ln.startswith("## "): doc.add_heading(ln[3:], 2)
    elif ln.startswith("### "): doc.add_heading(ln[4:], 3)
    elif ln.startswith("[FIGURE "):
        body = ln[len("[FIGURE "):-1]; fname, cap = body.split("|", 1)
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(IMG / fname.strip()), width=Inches(6.3))
        p = doc.add_paragraph(); add_runs(p, cap.strip(), size=10); p.paragraph_format.space_after = Pt(12)
    elif ln.startswith("[EQUATION "):
        body = ln[len("[EQUATION "):-1]; eq, num = body.rsplit("|", 1)
        t = doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
        c0, c1 = t.cell(0, 0), t.cell(0, 1); c0.width, c1.width = Inches(5.6), Inches(0.8)
        p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = p0.add_run(eq.strip()); r.italic = True
        p1 = c1.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT; p1.add_run(num.strip())
        for c in (c0, c1): set_cell_border(c)
        doc.add_paragraph()
    elif ln.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            cells = [c for c in lines[i].strip().strip("|").split("|")]
            if not all(set(c.strip()) <= set("-: ") for c in cells): rows.append(cells)
            i += 1
        add_table(rows); continue
    else:
        p = doc.add_paragraph(); add_runs(p, ln)
        if ln.startswith("**Table") or ln.startswith("**Keywords"): p.paragraph_format.space_after = Pt(4)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if not ln.startswith("**Table") else WD_ALIGN_PARAGRAPH.LEFT
    i += 1
doc.save(OUT); print("wrote", OUT)
