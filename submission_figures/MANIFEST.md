# Figure files for submission to BMC Bioinformatics

Generated from `figures_en/` on 2026-12-07. Every figure is one composite file containing all of its panels, as the guidelines require.

## What to upload

Upload the **six PDF files** `Fig1.pdf` ... `Fig6.pdf`, in that order (the order of first mention in the text). They are vector files with all fonts embedded, which is the format BMC prefers for diagrams.

`raster_backup/` holds a 600 dpi RGB PNG of each figure. Use these **only** if the submission system refuses PDF; do not upload both formats for the same figure.

## File table

| Figure | Upload file | Page size (mm) | Pages | Fonts embedded | Raster inside PDF | Size | Source |
|---|---|---|---|---|---|---|---|
| Fig1 | `Fig1.pdf` | 156 x 57 | 1 | 3 (Arial-ItalicMT, Arial-BoldMT, ArialMT) | none (pure vector) | 53 KB | `Fig1_conceptual.pdf` |
| Fig2 | `Fig2.pdf` | 157 x 91 | 1 | 2 (Arial-BoldMT, ArialMT) | none (pure vector) | 47 KB | `Fig2_ISR_matrix.pdf` |
| Fig3 | `Fig3.pdf` | 153 x 83 | 1 | 2 (Arial-BoldMT, ArialMT) | none (pure vector) | 53 KB | `Fig3_reproducibility.pdf` |
| Fig4 | `Fig4.pdf` | 157 x 79 | 1 | 2 (Arial-BoldMT, ArialMT) | none (pure vector) | 49 KB | `Fig4_control_hierarchy.pdf` |
| Fig5 | `Fig5.pdf` | 168 x 85 | 1 | 2 (Arial-BoldMT, ArialMT) | none (pure vector) | 48 KB | `Fig5_visibility.pdf` |
| Fig6 | `Fig6.pdf` | 147 x 82 | 1 | 2 (Arial-BoldMT, ArialMT) | none (pure vector) | 43 KB | `Fig6_slot_control.pdf` |

## Compliance measurements

| Figure | PNG | dpi at 170 mm | Smallest type at 170 mm | White border |
|---|---|---|---|---|
| Fig1 | 3684x1350 px, RGB, 275 KB | 550 dpi | 6.70 pt | 1.7 mm |
| Fig2 | 3697x2153 px, RGB, 345 KB | 552 dpi | 6.70 pt | 0.7 mm |
| Fig3 | 3625x1957 px, RGB, 334 KB | 542 dpi | 6.70 pt | 0.7 mm |
| Fig4 | 3718x1864 px, RGB, 344 KB | 556 dpi | 6.70 pt | 0.6 mm |
| Fig5 | 3963x2006 px, RGB, 472 KB | 592 dpi | 6.70 pt | 2.2 mm |
| Fig6 | 3463x1942 px, RGB, 325 KB | 517 dpi | 6.70 pt | 0.6 mm |

## Requirement check

| Guideline | Requirement | Measured |
|---|---|---|
| File format | EPS / PDF / Word / PPT / TIFF / JPEG / PNG / BMP | PDF (vector) + PNG fallback |
| Page width | 85 mm half page / 170 mm full page | 147-168 mm, all within the full-page width |
| File size | each figure <= 10 MB | max 0.05 MB |
| Multi-panel figures | single composite file | 1 file per figure, all panels inside |
| Resolution | ~300 dpi at final size | 517-592 dpi at 170 mm |
| Legibility | all text legible at final size | smallest type 6.70 pt at 170 mm |
| Line width | > 0.25 pt at standard width | thinnest line 0.55 pt at design size |
| Fonts | all fonts embedded | 2-3 embedded subsets per file, none missing |
| Cropping | closely cropped, minimal white space | <= 2.2 mm on every side |
| Titles and legends | in the manuscript, not in the graphic | none in the files |
| Figure keys | inside the graphic | legends and keys drawn inside every panel |

## Content of each figure

- **Fig1** (Fig1_conceptual): workflow diagram: protein state -> transcriptome -> model channel
- **Fig2** (Fig2_ISR_matrix): replicate hits per probe (A) and core ISR hits per gene (B)
- **Fig3** (Fig3_reproducibility): seed-to-seed Jaccard per gene (A) and within vs cross (B)
- **Fig4** (Fig4_control_hierarchy): control hierarchy funnel (A), pooled pairs (B), decoy vs real (C)
- **Fig5** (Fig5_visibility): visibility matrix (A), islet selection contrast (B), window positions (C)
- **Fig6** (Fig6_slot_control): description arm (A) and STRING-block arm (B)

## Checksums (PDF)

- `Fig1.pdf` md5 `6c0203b814e4`
- `Fig2.pdf` md5 `49f99dbc8996`
- `Fig3.pdf` md5 `65ca910f0bbb`
- `Fig4.pdf` md5 `9082e45cf0ed`
- `Fig5.pdf` md5 `f4dccae0e531`
- `Fig6.pdf` md5 `6b1bd8dc1d84`
