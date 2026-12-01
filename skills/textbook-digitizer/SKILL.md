---
name: textbook-digitizer
description: "Platform-agnostic pipeline for digitizing academic textbooks, runnable on any AI agent platform with shell + Python capability: (1) Acquire PDF from web or local filesystem, (2) Classify as text-based or scanned and apply appropriate extraction, (3) Clean OCR noise, split into chapter markdown with LaTeX math, (4) Reproduce worked examples as runnable Python with scipy/matplotlib, (5) Generate scientific figures, (6) Quality audit against per-chapter size and formula-closure standards. Triggers: 'digitize this textbook', 'extract notes from PDF', 'reproduce example from book', 'build study materials from PDF', 'OCR and clean scanned book chapter', 'convert textbook to structured notes with code and figures'."
---

# Textbook Digitizer (Multi-Agent-Platform Edition)

Digitize a textbook PDF into **structured markdown notes** + **runnable Python code** + **scientific figures**. Six phases. No fabrication — every claim must trace to PDF content.

> **Platform note.** This is the canonical, platform-neutral definition of the skill. It assumes only: a shell, Python 3, and the agent's normal web/file capabilities. Platform-specific deployment adapters live alongside (e.g. `openclaw_skills/` for OpenClaw). Historically developed with OpenClaw; since 2026-12 maintained as a multi-agent-platform skill.

## Platform Requirements

| Capability | Used by | Any-platform fallback |
|---|---|---|
| Shell execution | Phase 0, 2.3, 6 | Required (no fallback — the skill is shell+Python driven) |
| File read/write | All phases | Agent's built-in file tools |
| Web access | Phase 1 | Any browsing/fetch capability; or user-provided local PDF |
| Image reading (optional) | OCR spot-check | Skip; rely on tesseract output |

**Deployment on common platforms:**
- **OpenClaw**: use the adapter in `openclaw_skills/` (trigger config `textbook-digitizer.skill` + this pipeline).
- **Claude Code / SKILL.md-based agents**: this file is already in SKILL.md format — install as a skill, keep `references/` alongside.
- **Feishu Aily (aily/skillhub)**: install via skillhub or paste as skill content; figures/notes land in the workspace and are delivered as cloud resources.
- **Other MCP-capable agents**: load this document as task instructions; all commands are plain bash/python.

## Phase 0: Setup

```bash
# Install dependencies (one-time)
pip install pymupdf pdfplumber matplotlib scipy scikit-rf --quiet
# OCR tools
sudo apt install tesseract-ocr poppler-utils  # English
sudo apt install tesseract-ocr-chi-sim         # Chinese
```

**Workspace structure:**
```
textbooks/<book_id>/
├── pdf/           # Original PDF (never modify)
├── raw/           # OCR raw text (scanned PDFs)
├── notes/         # Cleaned chapter notes (.md)
├── chapters/      # Split chapters (alternative layout)
├── code/          # Python scripts (*.py)
└── figures/       # Generated figures (*.png / *.svg)
```
`book_id` = lowercase with underscores, e.g. `pozarch3`, `sadiku_eoe`, `landau_edcm`.

> Figure output: write figures with paths **relative to the script** (`Path(__file__).parent`), never absolute sandbox paths — outputs must stay reproducible on any machine. Add an SVG copy beside each PNG for text-friendly transport (e.g. git APIs that accept text content only).

---

## Phase 1: Acquire PDF

**Priority order:**
1. Local: `textbooks/*/pdf/` or `raw_pdf/`
2. Web: use the agent's browsing/fetch capability to locate IEEE Xplore / Springer / Google Scholar links
3. User-provided path

> ⚠️ Only process PDFs the user owns or that are publicly available. Do not scrape pirate repositories.

---

## Phase 2: Classify and Extract

### 2.1 Classify PDF Type
```python
import fitz
doc = fitz.open("book.pdf")
text_pages = sum(1 for i in range(min(10, len(doc))) 
                 if doc[i].get_text().strip())
is_scanned = text_pages < 3
print(f"Scanned: {is_scanned}, Pages: {len(doc)}")
```

### 2.2 Text-based → Extract via PyMuPDF
```python
import fitz
doc = fitz.open("book.pdf")
toc = doc.get_toc()

# Map chapter number → start page
chapters = []
for level, title, page in toc:
    m = re.match(r'^(\d+)\s+(.*)', title.strip())
    if m and level == 1:
        chapters.append((int(m.group(1)), page, m.group(2)))

for i, (ch_num, start, name) in enumerate(chapters):
    end = chapters[i+1][1] if i+1 < len(chapters) else len(doc)+1
    text = "\n".join(doc[p-1].get_text() for p in range(start, min(end, len(doc)+1)))
    # Save to notes/
```

### 2.3 Scanned → OCR
```bash
# Quick OCR test (first 3 pages)
pdftoppm -r 200 -png book.pdf /tmp/page
for f in /tmp/page-0{1,2,3}.png; do tesseract "$f" stdout -l chi_sim+eng 2>/dev/null | head -5; done

# Full batch (see references/ocr-pipeline.md)
pdftoppm -r 300 -png book.pdf /tmp/pages
for p in /tmp/pages*.png; do tesseract "$p" "${p%.png}" -l chi_sim+eng --psm 6; done
cat /tmp/pages*.txt > raw/book_raw.txt
```

### 2.4 OCR Text Cleaning
```python
def clean_ocr(text):
    # 1. Remove inter-letter spacing: "L i x e" → "Lixe"
    text = re.sub(r'(?<=[a-z])\s+(?=[a-z])', '', text)
    # 2. Hyphenated line breaks: "word-\nnext" → "wordnext"
    text = re.sub(r'-\n(\w)', r'\1', text)
    # 3. Control characters
    text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]', '', text)
    # 4. Collapse whitespace
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()
```

---

## Phase 3: Split into Chapters

**Filename format:** `{book_id}_ch{n}_notes.md`

**Chapter header template:**
```markdown
# {Author}《{Title}》第{n}章

> **Source:** {Full citation}  
> **Pages:** p.{start}-{end}  
> **Extraction:** ✅ Clean text PDF | ⚠️ OCR-cleaned

---

## {Chapter Title}

[extracted and cleaned content]
```

**Content rules:**
- ✅ Keep: equations (as LaTeX), theorems, definitions, example problem statements, figure captions, page references
- ❌ Remove: page headers/footers, copyright notices, dedication pages, blank pages
- ❌ **Never fabricate** content not present in the source PDF

---

## Phase 4: Reproduce Examples in Python

**Priority:**
1. **Numeric formulas** — compute and plot (impedance, propagation constant, skin depth)
2. **Example problems** — with known inputs/outputs from the book
3. **Figure-generating code** — reproduce key curves (Bode plots, field patterns, Smith charts)
4. Skip: pure prose concepts, proofs requiring symbolic manipulation, proprietary simulation

**Code template:**
```python
#!/usr/bin/env python3
"""
{Book} Ch{n}: {Topic}
Example {X.Y} — {brief description}
Ref: p.{page}
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.constants import c, epsilon_0, mu_0, pi

OUT = str(Path(__file__).resolve().parent.parent / 'figures')  # script-relative output

# Physical constants ONLY from scipy.constants — never hardcode
# Variable names must reflect physics: Z_0, epsilon_r, alpha_dB, VSWR, gamma, beta
# Bad: a, x, val1  Good: Z_0, f_GHz, epsilon_r

# ... reproduce the example ...

# Scientific figure output (PNG + SVG pair: SVG for text-based transport like git APIs)
plt.style.use('science')
plt.savefig(f'{OUT}/book_ch{n}_example.png', dpi=150, bbox_inches='tight')
fig.savefig(f'{OUT}/book_ch{n}_example.svg')
```

**Physics variable naming (electromagnetics):**
| Quantity | Variable | Unit |
|----------|----------|------|
| Characteristic impedance | `Z_0` | Ω |
| Relative permittivity | `epsilon_r` | — |
| Propagation constant | `gamma` | rad/m |
| Attenuation constant | `alpha` | Np/m |
| Phase constant | `beta` | rad/m |
| Reflection coefficient | `Gamma` | complex |
| VSWR | `VSWR` | — |
| Skin depth | `delta_s` | m |
| Wavelength | `lambda_` | m |

---

## Phase 5: Quality Audit

Run after each chapter:

| Check | Threshold | If Fail |
|-------|-----------|---------|
| Per-chapter size | ≥5 KB (A-grade ≥15 KB) | Expand or investigate |
| LaTeX balance | Every `$` and `$$` closed | Fix regex errors |
| Python runs | `python3 code.py` exits 0 | Debug before continuing |
| Figure exists | ≥1 per chapter | Generate representative plot |
| Source cited | Header has author/title/pages | Add provenance block |

**Quality grades:**
- 🟢 **A**: ≥15 KB/chapter, code+figures, PDF-sourced
- 🟡 **B**: 5–15 KB, code or figures present
- 🟠 **C**: 5–15 KB, code or figures sparse
- 🔴 **D**: <5 KB/chapter — review: is content thin or just not extracted?

---

## Phase 6: Archive

Copy finished `textbooks/<book_id>/` into the user's canonical study library. The library location is platform-specific — ask once per deployment or read it from the platform's memory/convention (e.g. a workspace `knowledge/` dir, a git repo like `study_notes/{book_id}/`, etc.). Keep `progress.jsonl` (one JSON line per finished chapter: date, chapter, audit grade, validation numbers) so interrupted multi-round runs can resume.

---

## Quick Reference

| Need | Tool | Command |
|------|------|---------|
| PDF text extraction | `fitz` (PyMuPDF) | `doc.get_text()`, `doc.get_toc()` |
| PDF→images for OCR | `pdftoppm` | `pdftoppm -r 300 -png file.pdf prefix` |
| OCR | `tesseract` | `tesseract img.png out -l chi_sim+eng` |
| PDF OCR in-place | `ocrmypdf` | `ocrmypdf --sidecar out.txt in.pdf out.pdf` |
| Physical constants | `scipy.constants` | `c`, `epsilon_0`, `mu_0`, `pi` |
| Microwave/S-parameters | `skrf` | `rf.Network(s=S, frequency=freq)` |
| Scientific plots | `matplotlib` | `plt.style.use('science')` |

**Detailed references:**
- OCR tools, language packs, PSM modes → [references/ocr-pipeline.md](references/ocr-pipeline.md)
- Python code templates, physics variable names, plot styles → [references/python-templates.md](references/python-templates.md)
- Quality grading rubric and failure recovery → [references/quality-audit.md](references/quality-audit.md)
