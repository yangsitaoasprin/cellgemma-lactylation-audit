# Editorial Decision Package — v2.0_FULL_manuscript

**Manuscript:** *What a transcriptome-only channel can report: a controlled boundary analysis of lactylation in a cellular foundation model*
**Panel:** 5-seat, role-separated (Journal-Fit · Methodology · Domain · Perspective · Devil's Advocate)
**Mode:** full (pre-submission)
**Date:** 2026-12-06
**Calibration status:** `NOT_CALIBRATED` — this panel produces feedback, not a peer-review substitute, and no accept probability can be inferred from it.

---

## 1. Editorial Decision

**Major Revision.**

Unanimous across all five seats. No seat recommended Accept; none recommended Reject outright. The panel's shared judgement is that the empirical work and the control discipline are real and worth publishing, but that the manuscript currently (i) claims channel-level generality from a single model, (ii) states several counts that do not reconcile, and (iii) does not apply its own ratio rule to its one surviving positive claim.

Two findings are strong enough to survive any revision and should become the paper's centre:
- budget truncation with no end-of-sequence token (§4.6);
- the empty-prompt floor and the 34% → 7% collapse (§4.7).

---

## 2. Consensus (≥4 of 5 seats)

| # | Issue | Raised by | Weight |
|---|---|---|---|
| C-1 | **Scale of claim exceeds n = 1 model.** Title and §5.1 speak of "any model of this channel"; §6 concedes one model, one backbone. Two of three headline properties are decoder/sampler facts, not channel facts. | EIC, Perspective, DA | Critical |
| C-2 | **Inference is thinner than the prose.** No confidence interval anywhere; n = 3–4 seeds; the "specificity ratio" has no calibrated null; min–max ranges over three pairwise values presented as a 4.6-fold effect. | Methodology, Perspective, DA | Critical |
| C-3 | **Counts do not reconcile.** "16-gene set" but 8 + 7 = 15; 19,831 vs 19,881 vocabulary; six/seven/eight contexts; 585 pairs underived; "15 of 21 machinery genes" followed by eight names. | Methodology, Perspective, EIC | Critical |
| C-4 | **The descriptive/inferential ledger contradicts the Results.** §6 says every similarity figure in §4.2–4.5 is cross-batch and descriptive, yet §4.3 supports P2 with seed-reset data and §4.2 reports four-seed replication. | EIC, Methodology, Perspective | Critical |
| C-5 | **§4.9–4.10 are a different paper.** The ESM-2 site probe tests a protein-language model, not the cellular channel; the vocabulary audit is representational. | EIC, Methodology, Perspective | Major |
| C-6 | **Pre-registration is unverifiable** and the paper's own SIRT3 reversal is exactly the case where a timestamp matters. | Methodology, Perspective | Major |

---

## 3. The single most damaging challenge (Devil's Advocate #6, validated)

**No prompt-semantics control for the one surviving positive claim.**

In K562, AARS1 is **not visible** in the input — only HDAC1 is (§4.8). The knockdown is therefore delivered entirely as text: `Gene inhibition: <symbol>`, up to 24 STRING lines, and a gene description (§3.3). The ISR genes are the canonical textual response to tRNA-charging stress and are semantically adjacent to any aminoacyl-tRNA synthetase description. The paper's own decoy data show unrelated prompts sharing five of seven significant pathways (§4.7).

**The control that would settle this was never run:** a scrambled or permuted AARS1 description, and a non-synthetase gene described in tRNA-charging language, under the seed-reset protocol. Until it is, "8/8/8 in all three repeats" cannot be separated from "the prompt says an aminoacyl-tRNA synthetase is inhibited, and the model writes the canonical answer."

This is now the highest-priority experiment in the revision.

---

## 4. Second-order challenge (Devil's Advocate #2, validated)

**Identical 8/8 ISR scores with Jaccard only 0.590 means the overlap is the scorecard, not the programme.**

Two gene sets that share 59 % of their members both contain the same eight designed probes. An 8/8 overlap on a hand-picked 8-gene set is a much weaker statement than "two enzymes converge on a shared transcriptional programme". The paper's own ratio rule (0.91 ≤ 1) already says the two responses are no more similar than each is to itself; §4.3 nevertheless writes "converge on it".

**Required:** a test that separates 8/8 from KAT7's 1/2/2 while accounting for per-gene repeatability (0.409–0.683 across the same panel), or a reframing from "shared programme" to "shared scorecard hits".

---

## 5. Disagreement and adjudication

**D-1. Should §4.9–4.10 be cut?**
EIC: cut or split into a companion paper. R1: the cross-protein vs within-protein comparison is invalid as drawn. R3: the like-for-like comparison has no margin. R2: keep as a negative control but reframe.
**Adjudication:** keep only if two fixes are made — (a) compare like with like (within-protein embeddings 0.784 vs composition 0.843: the embeddings *lose*; "narrow margin" is not defensible), and (b) state the permutation count so that 0.807 ± 0.020 can be checked. If neither can be done, cut §4.9 and the figure.

**D-2. Is P2 a valid test?**
R2: biologically ill-posed — writers (↓lactylation) and erasers (↑lactylation) are opposite perturbations, so requiring both to share an ATF4 programme is unmotivated; and ISR is the wrong assay for lactylation. R3/DA: the scorecard overlap is not a programme.
**Adjudication:** R2's objection is the strongest biological statement in the panel and is upheld. P2 should be reframed from "writer-specificity fails" to "an ISR readout cannot be used as evidence for or against lactyltransferase specificity". This *narrows* the claim, and the abstract must follow.

**D-3. KAT2A / GDF15.**
R2 is correct that GDF15 is a canonical ATF4 target and that dismissing it as "outside that set" is selective. **Uphold:** report it and confront it.

---

## 6. Verification of reviewer arithmetic (orchestrator check)

The panel was instructed to be specific; three of its numeric objections were checked against the file. Two hold, one does not.

| Reviewer claim | Check against manuscript | Verdict |
|---|---|---|
| "16-gene set" but 8 core + 7 one-carbon = 15 | §3.6 line 107 enumerates exactly 8 + 7 | **Correct — real arithmetic error** |
| 19,831 vs 19,881 vocabulary | §3.6 "19,831-gene vocabulary"; §3.1 and abstract "19,881 gene tokens" | **Correct — real inconsistency** |
| Six / seven / eight contexts | §3.2 table lists six rows; abstract says seven; §4.7 says eight sources; K562 and A549 have no documented construction | **Correct — real inconsistency** |
| "585 pairs not reconstructible" | §4.7 states 585 with no derivation anywhere | **Correct as a documentation gap** (the number itself is real output) |
| "15 of 21 + eight names = 23 > 21" | Line 183: six of those eight names are machinery genes (KAT5, KAT7, ELP3, SIRT2, SIRT3, SIRT6); SLC16A1 and HCAR1 are transporters, not machinery | **Reviewer arithmetic wrong; wording genuinely ambiguous** — 15 + 6 = 21 is consistent, but the sentence must separate the two categories |

---

## 7. Data-provenance issue the panel could not see

**§4.9 and Fig. 6 report numbers with no local provenance in this project.**

The values 0.973 / 0.918 / 0.907 / 0.807 ± 0.020 / 0.784 / 0.843 exist only in the text of the previous draft. A search of the analysis directories finds no source file; the one hit for "0.918" is an unrelated gene-correlation value in a pathway-evaluation JSON.

This is not a reviewer objection but a record fact and it is material: a reviewer will ask for the underlying run. **Either produce the provenance or cut §4.9 and Fig. 6.** The figure was redrawn this session strictly from the values as stated in the earlier draft — nothing was interpolated — but redrawing does not create provenance.

---

## 8. Revision Roadmap (prioritised, immutable core)

### P0 — must do before resubmission

1. **Run the prompt-semantics control** (scrambled AARS1 description; a non-synthetase gene described in tRNA language; seed-reset protocol). Report side by side with real AARS1.
2. **Reconcile the numbers.** One manifest table: set membership (8 + 7 = 15, rename the set), vocabulary (state which of 19,831 / 19,881 is the gene vocabulary and which counts special tokens), context list with accessions for all eight, derivation of 585.
3. **Fix the descriptive/inferential ledger.** A claim-to-protocol table: for every claim, the decoder used, the seed vector, and whether the comparison is within-batch or seed-reset.
4. **Resolve §4.9 / Fig. 6** — provenance, or cut.
5. **Retitle and rescope** so the channel-level question is not answered by a one-model study; move the empty-prompt result to the centre.

### P1 — should do

6. Calibrate the ratio: run-level paired bootstrap for the cross-condition means (0.506, 0.694, 0.655) and for the 0.91 Special-case; report intervals, not point comparisons.
7. Replicate the empty-prompt control across seeds (n ≥ 5 per source) so the null has variance; then test 6.0 % against it rather than against nominal 5.0 %.
8. Reframe P2 per D-2; report GDF15 and the A549 reversal in the abstract, not only in §4.2.
9. Give the 12-gene panel a pre-specified hit-stability rule (e.g. 3/3 or ≥2/3) applied blind.
10. Public archive: seed schedule, per-run dumps, control outputs with the exact prior field, the 585-pair table, analysis scripts at a pinned commit.

### P2 — nice to have

11. Second model or second backbone for at least the truncation and empty-prompt findings.
12. Position against the existing benchmark-critique literature rather than asserting novelty.
13. Name the figure toolchain; add software versions and a lock file.

---

## 9. What the panel agreed the paper already does well

Stated so the revision does not damage it: the disclosure of three withdrawn claims is unusual and should be kept; the honest descriptive/inferential distinction in §6 (once reconciled) is a model for the field; the greedy 15/15 byte-identity check is a genuinely useful reproducibility datapoint; and the controls hierarchy (empty prompt, decoy, seed reset, ratio-to-repeatability) is the transferable contribution regardless of what happens to the lactylation framing.

---

## 10. Panel provenance

| Seat | Role | Verdict |
|---|---|---|
| EIC | Journal-Fit Reviewer | Major Revision |
| R1 | Methodology | Major Revision |
| R2 | Domain (lactylation / cell biology) | Major Revision |
| R3 | Perspective (ML evaluation) | Major Revision |
| DA | Devil's Advocate (fixed seat) | Adversarial — 7 challenges, 5 unresolved |

Role separation was enforced by dispatching each seat in an isolated context with no visibility of peer outputs (**Iron Rule #2**). No manuscript file was modified during review (**Iron Rule #6**). DA CRITICAL issues #2 and #6 are adjudicated as validated in §3–4; #1, #3, #4, #5 and #7 are recorded as unresolved and are carried into the roadmap (P0.1, P0.3, P1.8, P1.9, P0.5).

---

## 11. Post-review update (same session) — DA challenge #6 resolved

The highest-priority experiment from the roadmap (P0.1) was executed after the panel closed. The 2x2 prompt-semantics control was run on K562, three seeds per condition, with the random seed reset before every generation.

| Slot gene | Description | Core ISR hits (3 repeats) |
|---|---|---|
| AARS1 | own description | 8 / 8 / 8 *(existing)* |
| AARS1 | **word-shuffled** (same vocabulary, syntax destroyed) | **7 / 8 / 8** |
| HDAC3 | **verbatim AARS1 description** | **0 / 8 / 0 / 8 / 0 / 8** -> 0/8 in all three |
| HDAC3 | own description | 0 / 0 / 0 *(existing)* |

**Outcome: Devil's Advocate challenge #6 is refuted for the description field.**

Destroying the syntax of the description does not remove the ISR programme, and transplanting the description onto a non-synthetase gene does not create it. The signal therefore tracks the **gene slot and its interaction neighbourhood**, not the prose. This converts the paper's weakest point into a reported control and materially strengthens 4.3.

**What remains open:** the symbol slot itself. A non-synthetase gene carrying AARS1-like STRING interaction lines has not been run; that is the residual artefact hypothesis and should be the first experiment of the next round.

**Effect on the decision:** the decision stays Major Revision, but the single most damaging challenge is now answered with data rather than argument. Challenges #2 (scorecard overlap), #3 (set definition), #4 (bimodal SIRT3), #5 (overgeneralisation) and #1 (analytic premise) remain as adjudicated in sections 3-6.

**P0.4 resolution (same session).** Section 4.9 and Figure 6 were **removed**: the reported values have no local provenance, so they cannot be defended at review. The text is preserved verbatim in `ARCHIVE_4.9_molecular_layer_removed_20261206.md` and can be restored only if the underlying run is produced. The site-predictor citations [21-24] were re-homed into the surviving section 4.9 (formerly 4.10), so no reference is orphaned: all 24 remain cited. The manuscript now carries five figures, each with an embedded image and a legend directly beneath it.

---

## 12. Post-review update 2 — the surviving positive claim is also withdrawn

The panel's Perspective Reviewer (C1) and Devil's Advocate (#1) both argued that the one positive result was being measured with an instrument the paper itself discredits: the ISR hit count had never been compared with the empty-prompt count on the same gene set. That control was run (K562 and A549, five seeds, seed reset before every generation).

**Result.**

| Cell | Empty-prompt core ISR (5 seeds) | Empty-prompt one-carbon |
|---|---|---|
| K562 | **8/8, 8/8, 8/8, 8/8, 8/8** | 7/7 in all five |
| A549 | 0/8, 1/8, 0/8, 1/8, 1/8 | 0/7 in all five |

The K562 empty prompt emits all eight core ISR genes and the whole one-carbon arm **with no perturbation at all**. Its Jaccard with the AARS1 output is 0.564. The AARS1/AARS2 "signature" is therefore the cell sentence's default output, not an effect of knockdown.

**Consequences adopted in the manuscript.**

1. The AARS-family "shared programme" reading is **withdrawn** (a fifth withdrawal, after SIRT3, β-alanine, family clustering and the molecular layer). Section 4.3 now reads the panel as *suppression of a default*, not induction of a signature.
2. Every hit count is re-expressed against the baseline: AARS1 0, AARS2 0 to -1, KAT7 -6 to -7, KAT2A/EP300/HDAC3/SIRT3/SIRT1 -8. No perturbation exceeds the default.
3. Figure 2 now carries the baseline as a dashed red line at 8/8, and its legend states that the informative quantity is the shortfall.
4. The abstract's Results and Conclusions were rewritten: the paper no longer claims a biological finding.

**Net effect on the paper.** The surviving contribution is strictly methodological and, in our view, stronger for it: a transcriptome-only model reports what its cell sentence produces by default, and three controls (empty prompt, decoy, seed reset) are enough to show when a "signature" is the baseline. The β-alanine comparison is now also fully specified: cross-condition 0.506 [0.492, 0.521] against within-condition [0.660, 0.714] and [0.582, 0.712], ratio 0.73 [0.70, 0.75], below 1 in every bootstrap draw.

**This is the finding that should lead the next revision.** A paper that says "we set out to show an AARS signature, ran the control we had been asking others to run, and found our own signal was the baseline" is more useful to the field than one that reports the signature.

---

## 13. Post-review update 3 — both outstanding experiments run; the mechanism is now identified

**A. Symbol-versus-STRING control (K562, three seeds, seed reset).** Devil's Advocate #6 named "the symbol slot itself" as the residual artefact hypothesis; Perspective C1 asked what the surviving claim actually rests on.

| Condition | Symbol | STRING block | Description | Core ISR |
|---|---|---|---|---|
| A1 | AARS1 | AARS1 (24 lines) | AARS1 | 8 / 8 / 8 |
| A2 | AARS1 | **removed** | AARS1 | **1 / 0 / 1** |
| A3 | **HDAC3** | **AARS1 (24 lines)** | AARS1 | **7 / 8 / 7** |
| A4 | AARS1 | **HDAC3** | HDAC3 | **0 / 0 / 0** |

The STRING interaction block is **necessary and sufficient**; the symbol contributes nothing on its own. Combined with the earlier 2x2 (scrambled description leaves the score at 7-8/8; transplanted description leaves it at 0), the operative carrier is now identified: **the 24 lines of protein-interaction text**, not the gene, not the prose.

**B. Empty prompt across all eight cell sentences.** Methodology C4 objected that the null had no variance; the objection is now answered with a distribution, and the answer changes the claim's scope:

| Context | Empty-prompt core ISR | Seeds |
|---|---|---|
| K562 | **8/8 in all** | 5 |
| A549 | 0-1/8 | 5 |
| B-CPAP, IHH-4, TPC-1, FTC-133, glioma, islet | **0/8 in all** | 3 each |

The ISR default exists in **one of eight** contexts. It is a property of the K562 cell sentence, not a model-wide offset, which is why the subtraction rule must be applied per cell line and cannot be replaced by a global correction.

**Effect on the paper.** The negative result is now mechanistic rather than merely negative: a transcriptome-only model asked about an invisible gene answers from the text of its interaction list, and whether that answer looks like ISR depends on the cell sentence rather than on the perturbation. Sections 4.2, 4.4 (new), 5.2 and the abstract were updated; Table 2 (slot control) and Table 3 (baseline by context) were added; Table 4 is the ledger.
