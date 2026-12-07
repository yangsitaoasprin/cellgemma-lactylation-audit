# Where every input comes from

The deposit is built so that `python reproduce_all.py` needs nothing outside this
repository. Two analyses additionally need third-party files that are **not** redistributed
here because they belong to someone else; both are free to obtain and the ledger names them.

## Files in this repository (ours)

| Path | What it is | Origin |
|---|---|---|
| `sources/*_source.json` | the six constructed cell sentences: the 1,000-gene source sentence and its cell-line identifiers | derived here from public GEO expression matrices; each file records its accession in `gse` |
| `*_genes.txt` | model prediction dumps, one block per condition (`### name` / `UP:` / `DOWN:`) | generated with `cellgemma_*.py` against google/cellgemma-e4b |
| `_empty_greedy_8sources.txt` | the eight greedy empty-prompt runs of Section 4.8 | `cellgemma_empty_greedy.py` |
| `corrected_pathway_eval.json` | 29 pre-declared hypotheses, 10 raw and 2 corrected hits, per-cell empty-prompt noise | `corrected_pathway_eval.py` (sibling analysis) |
| `custom_geneset_eval.json` | machinery-touch summary for the 94-prediction subset | `custom_genesets.py` + the prediction dumps |
| `custom_genesets.py` | the eleven hand-built lactylation and histone gene sets | written for this study |
| `empty_controls.json`, `pathway_eval.json` | empty-prompt gene lists and per-prediction pathway results | sibling analysis |
| `通路级结论补空对照与修正_20261206.md` | the per-prediction table whose thirteen rows sum to 35/585 | written for this study |

The GEO accessions behind the six constructed sentences are recorded in the files themselves.
K562 and A549 are not constructed here: they come from the released sample file below.

## Third-party files (download, do not expect in the repository)

| File the scripts expect | Where to get it | Licence / note |
|---|---|---|
| `controls_sample.json` (65 MB) | `google/cellgemma-e4b` on Hugging Face | ships with the released model; Apache-2.0 |
| `kg_sentences.json` (30 MB) | same repository | same |
| `decoders/<dataset>/mean_delta_global.json` | same repository, `decoders/` tree | same |
| `_h2023.gmt` (or any Hallmark GMT) | MSigDB, `h.all.v2023.2.Hs.symbols.gmt` | free for academic use, registration required |

Once `controls_sample.json` is in place, three ledger rows move from `not-verified` to
`verified-exact` (the 19,831-gene background, the K562 visibility count, and the strongest
empty-prompt p). Once the Hallmark GMT is present as `_h2023.gmt`, two more rows follow.
`python reproduce_all.py` names whichever is still missing.

## What is deliberately absent

- Model weights (15.6 GB): download from `google/cellgemma-e4b`. Only needed to regenerate
  predictions, not to recompute any number in the manuscript.
- Expression matrices behind `sources/*_source.json`: public GEO series; the derived sentences
  in this repository are sufficient to rebuild the prompts.
- The sibling analysis directory (`hybridkla_kla/`): only its outputs that the manuscript
  cites are copied here.
