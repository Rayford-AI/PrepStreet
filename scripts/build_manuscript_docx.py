"""Convert paper/manuscript.md to a formatted Word document with embedded figures."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "paper" / "manuscript.md"
FIG = ROOT / "paper" / "figures"
OUT = ROOT / "paper" / "PrepStreet_manuscript_v1.docx"

INK2 = RGBColor(0x52, 0x51, 0x4E)

# Figure inserted immediately BEFORE the heading line that starts with the key.
FIGURES_BEFORE = {
    "### 3.2": ("fig2_study_area.png", "Figure 2. Study area. (a) Horseshoe Beach, Florida, with all 2,556 street-view sampling points colored by the canonical human damage-perception label. (b) Hurricane Milton (AL142024) best track; the star marks the study area."),
    "### 4.2": ("fig1_framework.png", "Figure 1. The preparedness-oriented framework. At inference the pipeline uses only pre-event inputs (left); observed post-disaster imagery, severity labels, and descriptions supervise training only (dashed) and never enter inference."),
    "### 5.2b": ("fig8_granularity.png", "Figure 8. Granularity decides everything. Severity macro-F1 (5-fold grouped CV, mean +/- fold std) for the three pre-event information streams. The identical AlphaEarth embedding model is subsumed by the street view at 320 m yet leads every ground-level input at 10 m; forecast products sit at chance."),
    "### 5.3": ("fig7_importance_semantics.png", "Figure 7. Model explanation (RQ2). (a) Permutation importance by feature family: image features lead, with AlphaEarth-10m the largest non-image family. (b) Per-category anticipatability of damage semantics (human-text reference; dashed line = chance)."),
    "### 5.4": ("fig5_segment_maps.png", "Figure 5. Street-segment decision utility (RQ3a). Observed mean severity (left), out-of-fold model prediction (center; Spearman ρ = 0.77), and the naive low-elevation ranking (right; ρ = −0.16, shown inverted so darker = claimed higher risk) over the 40 evaluable segments."),
    "### 5.5": ("fig3_qualitative.png", "Figure 3. Qualitative results for five held-out streets spanning the severity range (columns). Rows: pre-disaster input; observed post-disaster truth; unconditioned generation; ground-truth-severity-conditioned generation; predicted-severity (deployable) generation. All generated rows use only pre-event inputs."),
    "### 5.5b": ("fig4_error_ladder.png", "Figure 4. The five-rung generation error ladder. Severity consistency rises from 0.313 (unconditioned) to 0.368 with weak-predictor prompts, 0.396 with the AlphaEarth-predictor prompts (transfer resumes point-for-point), and 0.483 with ground-truth prompts, against a 0.646 real-image probe ceiling; each gap is attributable to a specific component."),
    "## 6.": ("fig6_controllability.png", "Figure 6. Scenario controllability (RQ3c). Top: the same street generated under four hypothetical prompts. Bottom: probe-read severity distribution of 99 stratified test streets per prompt; the trained severity tokens span nearly the full range, and unseen Category-1/5 wordings respond monotonically."),
}

BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
ITAL_RE = re.compile(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)")
CODE_RE = re.compile(r"`([^`]+)`")


def add_runs(paragraph, text: str):
    """Render **bold**, *italic*, and `code` inline markdown into runs."""
    pos = 0
    tokens = []
    for m in re.finditer(r"\*\*.+?\*\*|(?<!\*)\*(?!\*).+?(?<!\*)\*(?!\*)|`[^`]+`", text):
        if m.start() > pos:
            tokens.append(("plain", text[pos:m.start()]))
        tok = m.group(0)
        if tok.startswith("**"):
            tokens.append(("bold", tok[2:-2]))
        elif tok.startswith("`"):
            tokens.append(("code", tok[1:-1]))
        else:
            tokens.append(("italic", tok[1:-1]))
        pos = m.end()
    if pos < len(text):
        tokens.append(("plain", text[pos:]))
    for kind, chunk in tokens:
        run = paragraph.add_run(chunk)
        if kind == "bold":
            run.bold = True
        elif kind == "italic":
            run.italic = True
        elif kind == "code":
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)


def add_figure(doc, filename: str, caption: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(FIG / filename), width=Inches(6.4))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_runs(cap, caption)
    for run in cap.runs:
        run.font.size = Pt(9)
        run.font.color.rgb = INK2
    cap.paragraph_format.space_after = Pt(14)


def add_table(doc, rows: list[list[str]]):
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r, row in enumerate(rows):
        for c, cell_text in enumerate(row):
            cell = table.rows[r].cells[c]
            cell.text = ""
            p = cell.paragraphs[0]
            add_runs(p, cell_text.strip())
            for run in p.runs:
                run.font.size = Pt(9)
                if r == 0:
                    run.bold = True
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def main() -> int:
    lines = MD.read_text(encoding="utf-8").splitlines()
    doc = Document()
    styles = doc.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(10.5)
    styles["Normal"].paragraph_format.space_after = Pt(6)

    fig4_pending = False  # fig3 and fig4 both anchor at "### 5.5"
    i = 0
    while i < len(lines):
        line = lines[i]

        # Figures are embedded inline, so the markdown "Figure Plan" section is skipped.
        if line.startswith("## Figure Plan"):
            i += 1
            while i < len(lines) and not lines[i].startswith("## "):
                i += 1
            continue

        for key, (filename, caption) in FIGURES_BEFORE.items():
            anchor = key.rstrip("b")
            if key.endswith("b"):
                continue
            if line.startswith(anchor + " ") or line.startswith(anchor):
                if line.startswith("### 5.5"):
                    if not fig4_pending:
                        add_figure(doc, *FIGURES_BEFORE["### 5.5"])
                        add_figure(doc, *FIGURES_BEFORE["### 5.5b"])
                        fig4_pending = True
                elif line.startswith("### 5.3"):
                    add_figure(doc, *FIGURES_BEFORE["### 5.2b"])
                    add_figure(doc, *FIGURES_BEFORE["### 5.3"])
                else:
                    add_figure(doc, filename, caption)
                break

        if line.startswith("# "):
            title = doc.add_heading(re.sub(r"[#*]", "", line).strip(), level=0)
            for run in title.runs:
                run.font.size = Pt(17)
        elif line.startswith("## "):
            doc.add_heading(line[3:].strip(), level=1)
        elif line.startswith("### "):
            doc.add_heading(line[4:].strip(), level=2)
        elif line.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c for c in lines[i].strip().strip("|").split("|")]
                if not set(lines[i].replace("|", "").strip()) <= set("-: "):
                    block.append(cells)
                i += 1
            add_table(doc, block)
            continue
        elif line.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.4)
            add_runs(p, line[2:])
            for run in p.runs:
                run.italic = True
        elif line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            add_runs(p, line[2:])
        elif line.startswith("```"):
            block = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            p = doc.add_paragraph()
            run = p.add_run("\n".join(block))
            run.font.name = "Consolas"
            run.font.size = Pt(8.5)
        elif line.strip() in ("---", ""):
            pass
        else:
            p = doc.add_paragraph()
            add_runs(p, line)
        i += 1

    doc.save(OUT)
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
