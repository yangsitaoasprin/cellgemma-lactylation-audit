# BMC Bioinformatics — submission package checklist

**Target:** BMC Bioinformatics (Springer Nature) · Research article
**Manuscript:** *Baseline, not knockdown: a controlled audit of lactylation reporting in CellGemma, a released cellular foundation model*
**Prepared:** 2026-12-07

---

## 1. Why this journal

| Criterion | BMC Bioinformatics | Note |
|---|---|---|
| Scope fit | Evaluation and benchmarking studies are core content | The paper is a controlled audit, not a tool release |
| Article type | Research article | No word cap; our 7,950 words is ordinary here |
| Abstract cap | 350 words | Current abstract: **347** |
| Impact standing | Q2, Molecular Biology | Indexed in PubMed / Scopus / SCIE |
| Median submission to acceptance | ~140 days | Slower than BIB (39 d) but far less likely to be desk-rejected on scope |
| APC | ~US$2,990 | Check for institutional or waiver options before submitting |

Rejected alternatives: *Briefings in Bioinformatics* (higher IF and faster, but a review-oriented journal — a purely negative audit risks a scope rejection at the editor's desk) and *NAR Genomics and Bioinformatics* (good reproducibility fit, but a 200-word abstract cap and ~142-day turnaround).

---

## 2. Structure check (all verified in file)

| Item | Required | Present |
|---|---|---|
| Title | ≤ ~20 words, no abbreviations | 16 words |
| Authors + affiliations | Superscript numbers, corresponding author marked | 4 authors: Yang Sitao^1,2,*^ · Chen Jinhu^3^ · Wang Lin^1^ · Liu Heng^1,*^ (**Yang Sitao and Liu Heng are co-corresponding**) |
| Corresponding e-mail | Yes | Co-corresponding: Liu Heng lheng125@dali.edu.cn; Yang Sitao yangsitaoasprin@swpu.edu.cn / yangsitaoasprin@126.com |
| Abstract | Structured: Background / Results / Conclusions, ≤350 words | 347 words |
| Keywords | 3–10 | 5 |
| Main sections | Background/Introduction … Methods … Results … Discussion … Conclusions | 1–7 present |
| Declarations | Seven headed subsections | All seven present |
| References | Numbered, in citation order | 24, all cited, none orphaned |
| Figures | Cited in order, legends after references | 6 figures, 6 legends, placed after References |
| Tables | Numbered, cited in text | 3 tables, all cited |

---

## 3. Declarations — current wording

- **Ethics approval and consent to participate** — public models and public data only; no ethics approval required.
- **Consent for publication** — not applicable.
- **Authors' contributions** — Yang Sitao: study design, model deployment, computational implementation, data analysis and manuscript preparation; Chen Jinhu, Wang Lin and Liu Heng: data interpretation and critical revision of the manuscript.
- **Funding** — Yunnan Provincial Department of Education Scientific Research Fund (2026J0890).
- **Competing interests** — none declared.
- **Acknowledgements** — CellGemma team for released weights, sample file and decoders.
- **Availability of data and materials** — 14 named artefacts, each verified to exist.

---

## 4. Files to upload

| File type | Source | Status |
|---|---|---|
| Main document | `manuscript_en/v2.0_FULL_manuscript.docx` (generated 2026-12-07 from the .md) | ready |
| Figure 1 | `submission_figures/Fig1.pdf` (vector, fonts embedded) | ready |
| Figure 2 | `submission_figures/Fig2.pdf` | ready |
| Figure 3 | `submission_figures/Fig3.pdf` | ready |
| Figure 4 | `submission_figures/Fig4.pdf` | ready |
| Figure 5 | `submission_figures/Fig5.pdf` | ready |
| Figure 6 | `submission_figures/Fig6.pdf` | ready |
| Cover letter | `manuscript_en/COVER_LETTER_BMC.docx` | ready |
| Additional files | none required | — |

Upload the six PDFs in numerical order; each is a single composite file containing all of its panels. `submission_figures/raster_backup/` holds a 600 dpi RGB PNG of each figure — use those only if the system refuses PDF, and never upload both formats for one figure. `submission_figures/MANIFEST.md` records the measured page size, resolution, smallest type size, white border and checksums for every file.

---

## 5. Before you press submit

1. **Main document is now .docx** (regenerated 2026-12-07: 6 figures embedded at 16 cm, continuous line numbers, Times New Roman 12 pt, double-spaced, 2.5 cm margins). Upload that file; figures are also uploaded as separate files.
2. **Check the reference list against the BMC style**: `Author AA, Author BB, et al. Title. Journal. Year;Volume(Issue):Pages.` The current list matches, with DOIs where available.
3. **Pick the article type**: Research article. Do not choose "Methodology" — that type expects a new method.
4. **Suggested reviewers**: BMC asks for 3–5. Choose people who work on perturbation prediction or on reproducibility of foundation models; do not name anyone from the CellGemma team.
5. **APC**: ~US$2,990. Check whether Dali University has a Springer Nature agreement before paying.
6. **Keep the self-falsification framing in the cover letter.** It is the paper's strongest asset and the thing most likely to be misunderstood as a failed study if left implicit.

---

## 6. Known weaknesses a reviewer will raise

These are stated plainly here so the response letter can be prepared in advance.

| Weakness | Prepared position |
|---|---|
| One model, one checkpoint | The class-level claim was removed; two properties are argued from construction, the third is stated as sampler-specific (§5.1) |
| Main result rests on K562 | A549 and six further contexts are reported as boundary checks (Table 2) |
| Sentence construction and cell identity not fully separated | Stated as a limitation inside the claim sentence (§4.4) |
| Pre-registration not deposited | Declared unverifiable in §6 rather than implied |
| No wet-lab validation | Stated in §6; the paper's object is the model, not the biology |
