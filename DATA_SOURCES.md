# Where every input comes from

The deposit is built so that `python reproduce_all.py` needs nothing outside this repository.
Four ledger rows still need two third-party files that are **not** redistributed here because they
belong to someone else; both are free to obtain, and the script names whichever is missing.

## Files in this repository (ours)

| Path | What it is | Origin |
|---|---|---|
| `data/sources/*_source.json` | the six constructed cell sentences: the 1,000-gene source sentence and its cell-line identifiers | derived here from public GEO expression matrices; each file records its accession in `gse` |
| `data/dumps/*_genes.txt` | model prediction dumps, one block per condition (`### name` / `UP:` / `DOWN:`) | generated with `src/generation/` against google/cellgemma-e4b |
| `data/dumps/_empty_greedy_8sources.txt` | the eight greedy empty-prompt runs behind Section 4.8 | `src/generation/cellgemma_empty_greedy.py` |
| `data/artifacts/corrected_pathway_eval.json` | 29 pre-declared hypotheses (10 raw, 2 corrected hits) and the per-cell empty-prompt noise | the sibling analysis of the same project |
| `data/artifacts/custom_geneset_eval.json` | machinery-touch summary for the 94-prediction subset: 76 untouched, 9 of 21 genes | the same analysis |
| `data/artifacts/custom_genesets.py` | the eleven hand-built lactylation and histone gene sets | written for this study |
| `data/artifacts/empty_controls.json` | the eight empty-prompt gene lists behind the Section 4.8 figures | the same analysis |
| `data/artifacts/pathway_eval.json` | per-prediction pathway results for the 96-prediction subset | the same analysis |
| `docs/pathway_per_prediction_20261206.md` | the per-prediction table whose thirteen rows sum to 35/585 | written for this study |

K562 and A549 are not constructed here: they come from the released sample file below. The GEO
accessions behind the six constructed sentences are recorded inside each file.

## Third-party files (download, do not expect in the repository)

| File the scripts expect | Where to get it | Licence / note |
|---|---|---|
| `controls_sample.json` (65 MB) | `google/cellgemma-e4b` on Hugging Face | ships with the released model; Apache-2.0 |
| `kg_sentences.json` (30 MB) | same repository | same |
| `decoders/<dataset>/mean_delta_global.json` | same repository, `decoders/` tree | same |
| `_h2023.gmt` (any Hallmark GMT) | MSigDB, `h.all.v2023.2.Hs.symbols.gmt` | free for academic use, registration required |

**How to download the model, install it and run it is written out step by step in
`docs/DEPLOYMENT.md`**, with the VRAM, timing and version numbers measured on the machine that
produced this deposit.

Put the files at the repository root. With `controls_sample.json` present, three ledger rows become
`verified-exact` (the 19,831-gene background, the K562 visibility count, and the strongest
empty-prompt p); with the Hallmark GMT present as `_h2023.gmt`, two more follow (the side-summed
counts and the Section 4.8 comparison).

## What is deliberately absent

- Model weights (15.6 GB): download from `google/cellgemma-e4b`. Only needed to regenerate
  predictions, not to recompute any number in the manuscript.
- The manuscript and its figures: not posted here before review; they go to the journal.
- Expression matrices behind `data/sources/*_source.json`: public GEO series; the derived
  sentences in this repository are sufficient to rebuild the prompts.
- The full sibling analysis directory (`hybridkla_kla/`): only the outputs the manuscript cites
  are copied here.
