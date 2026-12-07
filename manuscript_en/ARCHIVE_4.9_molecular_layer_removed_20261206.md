# Archived: former section 4.9 (molecular layer)

Removed from the manuscript on 2026-12-06 because the reported AUC values (0.973 / 0.918 / 0.907 / 0.807 +/- 0.020 / 0.784 / 0.843) have no local provenance: they exist only in the text of the previous draft, and a search of the analysis directories finds no source file. Kept here verbatim so the text is not lost; restore only if the underlying run can be produced.

---

### 4.9 At the molecular layer, apparent site predictability collapses under controls

A site-level probe is reported in Fig. 6. Sequence-based site predictors — from general deep-learning frameworks to protein-language-model hybrids [21,22,23,24] — are the tools this community would reach for, so we asked what their apparent performance survives. Cross-protein AUC for ESM-2 embeddings of 956 annotated lactylation sites (213 proteins) falls from 0.973 with duplicated windows, to 0.918 after duplicate removal, to 0.907 after composition matching; the within-protein label-permutation null already reaches 0.807 ± 0.020, and within proteins leave-one-out AUC is 0.784 for embeddings against 0.843 for a 20-dimensional composition baseline. Apparent site predictability is therefore largely protein identity and amino-acid composition.

