# Second-round review (re-review) — v2.0 after revision

**Manuscript:** *The knockdown signature was the baseline: a controlled audit of lactylation in a cellular foundation model*
**Mode:** re-review (verification of first-round items + audit of changes)
**Date:** 2026-12-07
**Provenance note:** the five-seat dispatch for this round was interrupted and returned no output. This round was therefore run inline by the orchestrator, with the seats' criteria applied separately and labelled as such. It is **not** a role-separated panel and carries no independence claim. Panel status remains `NOT_CALIBRATED`.

---

## 1. Decision

**Minor Revision** (down from Major Revision in round one).

The paper now answers every empirical objection the first panel raised, and it answers the most damaging one — "your surviving signal is measured with an instrument you discredit" — by running the control and losing the signal. What remains is one structural limitation that revision cannot fix by writing (a single model) and one confound that revision can only bound, not eliminate (how each cell sentence was built).

---

## 2. Verification of first-round items

| Round-1 item | Seat | Status | Evidence in the revised text |
|---|---|---|---|
| DA#6 no prompt-semantics control | DA | **RESOLVED** | §4.4 description arm: shuffled 7/8/8/8, transplanted 0/8 x3 |
| Residual symbol-slot artefact | DA | **RESOLVED** | §4.4 + Fig. 6: STRING removed 0-1/8, transplanted 7-8/8 |
| C4 empty-prompt null had no variance | R1 | **RESOLVED** | Table 2: 5 seeds x 2 contexts, 3 x 6 contexts |
| C3 ratio was a point comparison | R1/R3 | **RESOLVED** | §4.6: 0.506 [0.492,0.521] vs 0.694 [0.660,0.714], ratio 0.73 [0.70,0.75], 5,000 draws |
| C5 counts did not reconcile | R1 | **RESOLVED** | 15-gene set renamed; 19,831 vs 19,881 vs 18,238 distinguished in §3.6; eight contexts tabled; 585 removed |
| C2 descriptive/inferential ledger contradicted Results | EIC | **RESOLVED** | Table 3, claim by claim |
| §4.9 molecular layer off-topic | EIC/R1/R3 | **RESOLVED** | section and figure removed, refs 20-24 re-homed |
| C1 scope exceeded one model | EIC | **PARTLY** | title now "one transcriptome-only cellular foundation model"; §5.1 partitions which properties generalise; the class-level claim is gone, but the base is still n = 1 |
| M2 pre-registration unverifiable | R1 | **PARTLY** | §6 now states no registry, timestamp or hash exists — honest, still unverifiable |
| Data transparency | R1 | **RESOLVED** | Statements list 14 named artefacts; all verified present on disk |
| M4 no reusable method artefact | EIC | **RESOLVED** | three controls + ratio rule + per-cell-line baseline are named procedures |
| Evidence breadth (one cell line carries the main result) | EIC | **NOT ADDRESSED** | K562 still carries every main experiment; A549 and six others serve as boundary checks |

---

## 3. New findings this round

**N1 (substantive, now closed).** The empty-prompt programme could have been the model echoing its source sentence. It is not: the K562 source contains only ATF4 and EIF4EBP1 of the eight core ISR genes and MTHFD2 of the seven one-carbon genes, while the empty prompt returns all fifteen. Six core and six one-carbon genes are generated, not copied. A549 also carries ATF4 in its window and returns none of the core set, so presence in the window does not determine the output either. Added to §4.2.

**N2 (confound, bounded not eliminated).** The baseline exists only in K562. K562 and A549 both come from the released `controls_sample.json`; the other six sentences were built here from public matrices. So "cell-line specificity" could in principle be "sentence-construction specificity". The paper's own data argue against the simplest version of that: A549 is released too and shows 0-1 of 8. But no experiment holds construction constant across cell lines, and none can be run without rebuilding the K562 sentence through the same pipeline. §4.4 should say this explicitly rather than assert "property of the K562 cell sentence" without qualification.

**N3 (fixed).** §4.4 mixed one older run into a new 2x2 without saying so. Provenance is now stated: the AARS1-with-own-description row is the §4.3 run; the other three were generated for this control.

**N4 (fixed).** Both transplanted conditions are prompt shapes the model never sees in training, so "malformed prompt" is a candidate explanation. The paper now notes that the AARS1-with-HDAC3's-lines condition is equally malformed and returns 0, so malformedness alone is not the cause.

**N5 (minor).** §5.1 claims two of three properties follow by construction. Budget truncation and the 1,000-gene window do; the batch-position effect is stated as sampler-specific, which is right, but the paper does not say whether the same sampler is shared across the model family. One clause would close it.

**N6 (minor).** Figure 6 shows only the STRING arm of the 2x2. The caption now says the description arm is reported in the text, but a reader comparing figure and section may still look for four rows that are not there.

---

## 4. What still blocks acceptance

1. **n = 1 model.** The remaining class-level language is now confined to two properties argued from construction, which is defensible; but a reviewer at a methods venue will still ask for a second checkpoint or a second model before accepting "the channel".
2. **Sentence-construction confound (N2).** Either state it in the same sentence that makes the claim, or rebuild one non-K562 sentence through the K562 pipeline.

Neither requires new biology. Both require a decision by the author about scope, not more editing.

---

## 5. Assessment of the revision itself

The revision is unusually honest and, in one respect, self-damaging: it withdraws the paper's only positive result on the strength of a control the paper itself designed. That is the correct outcome and it should not be punished — but it does mean the contribution has moved from "a finding about lactylation" to "a measurement discipline demonstrated by its own failure". Venues differ in whether they will take the second. This is now a positioning decision, not a quality one.
