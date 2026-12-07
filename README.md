# CellGemma lactylation audit — reproduction package

Deposit for the manuscript *Baseline, not knockdown: a controlled audit of lactylation
reporting in CellGemma, a released cellular foundation model*.

Repository: https://github.com/yangsitaoasprin/cellgemma-lactylation-audit
Licence: MIT for code, CC BY 4.0 for the dumps and the manuscript (`LICENSE`, `LICENSE-DATA`).
Inputs and their origins: `DATA_SOURCES.md`.

Data and code for *Baseline, not knockdown: a controlled audit of lactylation reporting in
CellGemma, a released cellular foundation model*.

## One command

```
python reproduce_all.py
```

Reads the prediction dumps in this directory and writes, into `manuscript_en/`:

- `DERIVED_NUMBERS.json` — the machine-readable ledger
- `NUMBER_PROVENANCE.md` — the same ledger as a table

Nothing outside this repository is needed for that command. Two further analyses want
third-party files that are not redistributed here: drop `controls_sample.json` from
`google/cellgemma-e4b` and a Hallmark GMT from MSigDB as `_h2023.gmt` into this directory and
the remaining five rows verify too. `DATA_SOURCES.md` lists every input, its origin and its licence.

Each row records the quantity, the value recomputed from the dump, the direction convention
(UP-only for hit counts, UP-union-DOWN for Jaccard sets), the number of seeds, the source file
and an evidential status:

| status | meaning |
|---|---|
| `verified-exact` | recomputed from a deposited dump and equal to what the text prints |
| `verified-descriptive` | recomputed; no inferential claim is attached to it |
| `not-verified` | the intermediate output is not in this deposit, so the number cannot be checked here |
| `recomputed-differs` | recomputed from the deposit and it does not equal what the text prints |

No row is `not-verified`. Three counts that were once untraceable are now traced:
the pooled fraction 35/585 = 6.0% is the sum of the thirteen per-prediction rows in
`通路级结论补空对照与修正_20261206.md` (45 pathways per prediction, so 13 x 45 = 585), the
94-prediction machinery summary is in `custom_geneset_eval.json`, and the Section 4.8 pathway
figures are in `corrected_pathway_eval.json` and `empty_controls.json`.

A sentence that stood here earlier claimed a "full corpus of 160 predictions" (125 untouched,
15 of 21 genes). That corpus never existed: the original analysis draft carries the 94-prediction
statement only, and no artifact, dump or log contains a 160-record set. The sentence was removed in
this revision rather than reproduced. Four counts that were unverifiable are now traced to
two analysis artifacts deposited here: `corrected_pathway_eval.json` reproduces 10/29 and 2/29 and
the per-cell empty-prompt noise whose range is the 5-19 printed in Section 4.8, and
`custom_geneset_eval.json` reproduces the 94-prediction machinery-touch summary (76 of 94 untouched,
9 of 21 genes appearing). Two rows that
were previously unverifiable are now checked against the released `controls_sample.json`: the
19,831-gene background reproduces exactly, and the K562 visibility count reproduces exactly
(1 of 19, HDAC1 at position 386).

Section 4.8 originally printed "5 to 19 of 50 significant Hallmark pathways, strongest at p = 4.2e-10".
The eight greedy empty-prompt runs were regenerated (`cellgemma_empty_greedy.py`,
`_empty_greedy_8sources.txt`) and tested with the top-60-per-side query against the 19,831-gene
background. The recomputation gives 1 to 19 (A549 matches the old upper bound exactly) and a strongest
single pathway of p = 1.5e-20 (HALLMARK_MTORC1_SIGNALING in K562); the manuscript now prints those
values. `recompute_hallmark.py` reruns the comparison.

## Layout

```
sources/*_source.json          the six constructed cell sentences (GEO accession in each file)
panel12_reset_genes.txt        twelve-gene panel, three seeds, seed reset per gene
panel_prompt_semantics.txt     description 2x2
panel_slot_control.txt         symbol/STRING 2x2
panel_empty_multiseed.txt      K562 and A549 empty prompt, five seeds
panel_empty_all_sources.txt    the remaining six cell sentences, three seeds each
_drugseed_s0-3_clean.txt       beta-alanine, four runs
_dauno_s0-2_clean.txt          daunorubicin, three runs
_seedtest_s1-3.txt             seed-stability runs; s3 is the fourth AARS1 run
ala_K562_genes.txt             beta-alanine / L-alanine / sodium lactate in K562
ala_A549_genes.txt             the same in A549
reproduce_all.py               builds the ledger
redraw_journal_style.py        rebuilds Figs 2-6 from the data files
redraw_fig1.py                 rebuilds Fig 1
corrected_pathway_eval.json    29 pre-declared hypotheses and the per-cell empty-prompt noise
custom_geneset_eval.json       machinery-touch summary for the 94-prediction subset
custom_genesets.py             the eleven hand-built gene sets used for those counts
empty_controls.json            the eight empty-prompt gene lists behind the Section 4.8 figures
pathway_eval.json              per-prediction pathway results for the 96-prediction subset
```

## What is not here

The manuscript and its figures are not part of this deposit and are not posted publicly before
review; they are supplied to the journal. This repository carries the data, the analysis code and
the ledger, which is what a reader needs to check a number.

## Notes on the numbers

- Hit counts use the up-regulated list only. A set member that appears in the down-regulated
  list is not counted. This is stated in Section 3.6 of the manuscript and is the convention the
  twelve-gene panel is printed under.
- Jaccard values are computed on the union of the up- and down-regulated sets, at full precision,
  and rounded once. Rounding each pair before averaging changes the third decimal (0.291 vs 0.292
  for SIRT1, 0.547 vs 0.546 for HDAC3).
- The manuscript cites CellGemma e4b weights, the released sample file and the per-dataset
  decoders from Google DeepMind; they are not redistributed here.

## Requirements

Python 3.10 or newer. `reproduce_all.py` uses the standard library only. Rebuilding the figures
additionally needs matplotlib, numpy and pypdf.

## Checking the deposit against the manifest

```
python build_dumps_manifest.py
```

writes `DUMPS_MANIFEST.json`. Each dump now opens with a header stating its claim, section, model,
decoder, seed count, prior, harness and a SHA-256 of the gene lists below it; the manifest parses
those headers and re-hashes each body, so `body_matches_header` tells you at a glance whether a file
is intact. To check a single file by hand:

```
python -c "import re,hashlib,sys;b=open(sys.argv[1],'rb').read();m=re.match(rb'((?:#[^
]*
)+)
',b);print(hashlib.sha256(b[m.end():]).hexdigest())" panel12_reset_genes.txt
```

and compare the result with the `body_sha256` line in that file's header.

## What a reader can and cannot check

| Layer | Status |
|---|---|
| Arithmetic: recompute a number from a deposited dump | yes, for all 52 ledger rows |
| Convention: which direction rule and seed count a number rests on | yes, stated per row |
| Provenance: that a dump is the file analysed, and under which declared protocol | yes: header plus SHA-256 |
| Provenance: that the model actually produced it | only by trusting our record |
| Regeneration: rerun the model to obtain the dumps again | yes with the weights and a GPU (we did; `cellgemma_empty_greedy.py`), not from the deposit alone |
| Three counts with no deposited intermediate output | no |
