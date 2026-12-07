2026-12-07

Dear Editor,

Please consider our manuscript, *"Baseline, not knockdown: a controlled audit of lactylation reporting in CellGemma, a released cellular foundation model"*, for publication in **BMC Bioinformatics** as a Research article. CellGemma's weights were released on 1 December 2026; to our knowledge this is the first independent audit of them, and it rests on our own inference and controls rather than on a re-analysis of the technical report's benchmarks.

The paper offers two things that transfer beyond this model. The first is a zero-point protocol: an empty prompt that keeps the cell sentence and deletes only the perturbation description, paired with a decoy perturbation and a per-generation seed reset. Applied to 29 pre-registered pathway hypotheses, it moves the hit rate from 10/29 to 2/29, which is what chance predicts (P(X ≥ 2) = 0.16). None of the three controls is specific to CellGemma; each applies to any model that maps a cell sentence to a gene list.

The second is a set of three measurement rules: counts are truncated by the token budget and should be read as ranks; the similarity between two perturbations means nothing without that perturbation's own repeatability as a denominator; and enrichment must be reported as an increment over a no-perturbation control. Applied together, the rules caught this paper's own false positive — an integrated stress response we had read as specific to AARS1 is what the K562 sentence emits with no perturbation at all.

This is an evaluation study rather than a tool release: one model, public data, every control and script reported, and the limits of each claim stated in the section that makes that claim.

The manuscript is not under consideration elsewhere, all authors have approved the submission, and we report no competing interests. All data are public. All numbers in the manuscript are recomputed from the deposited dumps by a single script that writes a provenance ledger; the deposit, its licence and the origin of every input are at https://github.com/yangsitaoasprin/cellgemma-lactylation-audit.

On behalf of all authors,

Yang Sitao (co-corresponding author)

School of Pharmaceutical Sciences, Dali University; Dali Bai Autonomous Prefecture People's Hospital, Dali, China

yangsitaoasprin@swpu.edu.cn
