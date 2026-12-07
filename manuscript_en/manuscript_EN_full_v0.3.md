# A methodologically defined boundary of post-translational modification observability in cellular foundation models: computational evidence from lactylation

**Sitao Yang**

College of Pharmacy, Dali University; Dali Bai Autonomous Prefecture People's Hospital, Dali 671000, Yunnan, China

**Correspondence** Sitao Yang, Deputy Chief Pharmacist, E-mail: yangsitaoasprin@swpu.edu.cn

**Funding** Yunnan Provincial Department of Education Scientific Research Fund (2026J0890)

**Article type** Methods / Technical Note

**Target journal** Briefings in Bioinformatics

**Version** v0.3 — full manuscript (2026-12-05). All quantitative values are traceable to the Chinese-language source manuscript and the per-experiment reports in the same directory.

---

## Abstract

**Motivation** Cellular foundation models (CFMs) map gene-expression profiles onto a learned token space and predict transcriptional responses to drugs, cytokines and CRISPR perturbations. Whether such models can represent a post-translational modification (PTM) — a biochemical state that is neither encoded in the genome nor measured in a transcriptome — has not been systematically examined. Lysine lactylation (Kla), a lactate-derived acyl modification written by p300/KATs and by AARS1/AARS2 and erased by HDAC1–3 and SIRT1–3, is a stringent test case because its writers and erasers are themselves transcriptionally regulated genes.

**Results** Using CellGemma (Gemma 4 E4B backbone; 4.5 billion effective parameters; 19,881 gene-specific tokens) in K562 and A549 cells, we ran five computational experiment rounds plus one site-layer complement. (i) Four lactate-axis drugs across two cell lines yielded near-zero hits among lactylation writer/eraser genes and only 14–24 shared differentially expressed genes between cell lines (Jaccard 0.029–0.050). (ii) Single-gene CRISPRi of AARS1 produced a coherent integrated stress response (ISR) signature of 15 genes in K562, reproducible across four random seeds (15.00 ± 0.00 genes), whereas EP300, KAT2A and HDAC3 produced 0, 1 and 0 hits. (iii) A 12-member writer/eraser family map showed that this signature is shared by AARS1 (8/8 core genes), AARS2 (8/8) and SIRT3 (7/8), and is essentially absent for EP300, KAT2A, KAT5, KAT8 and HDAC1–3. (iv) Across four seeds, the AARS1 competitive inhibitor β-alanine reproduced the AARS1-knockdown profile in K562 (Jaccard 0.558 ± 0.026, 177–189 shared genes, zero direction conflicts), but the natural substrate L-alanine produced a nearly identical ISR programme in two of four seeds (ISR hits 14 and 16; Jaccard 0.524 and 0.507) and no ISR hits in the other two (Jaccard 0.141 and 0.119); the advantage narrowed in A549 (0.386 vs 0.318 and 0.237). We therefore retain only the claim of phenotype mimicry, not target-specific discrimination. (v) Paired perturbations produced no detectable epistasis. (vi) As a site-layer complement, HybridKla scored 153 lysine residues across p53, AARS1, YAP1 and cGAS; three independent submissions were identical at every site (maximum absolute difference 0.000000), nominating cGAS and AARS1 residues as high-confidence sequence candidates, whereas the literature-reported p53 K120/K139 were not supported (scores 0.6469 and 0.1421). Cross-checking against PTMBenchmark-40, a public database of 3,101,814 experimentally annotated sites, revealed site-level conflicts: p53 K120/K139 are experimental positives in the database but scored low by HybridKla, whereas cGAS K50 is annotated negative yet received the highest score across all 153 sites. The two site-layer evidence sources therefore disagree.

**Conclusions** In this CFM the PTM layer is unobservable in both directions: no input token encodes modification site or stoichiometry, and no output token reports it. Knocking down an enzyme therefore recovers downstream transcriptional phenotype, not modification-level evidence, and the AARS1-associated signature reflects an aminoacylation/mitochondrial stress axis shared with AARS2 and SIRT3 rather than a lactylation-writer axis. A dedicated sequence model can nominate candidate sites but conflicts with experimental annotations at individual residues and cannot establish modification state; the p53 K120/K139 case shows why sequence context alone misses interaction- or structure-driven lactylation. We therefore propose an explicit layered workflow: CFMs generate transcriptional hypotheses, site-specific predictors supply candidate residues to be cross-checked against experimental-annotation databases, and modification-level claims are reserved for site-resolved mass spectrometry. PTM observability should be stated as a boundary condition whenever CFMs are used to prioritise PTM targets.

**Keywords** lactylation; post-translational modification; cellular foundation model; observability; AARS1; HybridKla; lactylation site prediction; methodological boundary

---

## Significance statement

Foundation models of the cell are increasingly used to nominate targets for modification-driven pharmacology. We show, with a pre-specified six-part computational design in one publicly released model, that this nomination cannot carry modification-level information: the model's vocabulary contains no PTM dimension, and the transcriptional signature that a writer-knockdown experiment retrieves is shared with unrelated enzymes operating on the same stress axis. The result is not a criticism of model scale but a statement about the observable subspace, and it is measurable with controls that any laboratory can reproduce. We pair this boundary with a constructive alternative: a layered workflow in which the foundation model generates transcriptional hypotheses, a dedicated site predictor nominates residues, and site-resolved mass spectrometry settles the modification-level claim — illustrated here by reproducible high-confidence cGAS and AARS1 candidates that contrast with the unsupported p53 K120/K139 pair.

---

## 1 Introduction

Lysine lactylation (Kla) was reported in 2019 as a histone modification whose acyl donor derives from lactate, linking glycolytic flux to chromatin state and to the expression of repair-associated genes [1]. The modification has since acquired a defined enzymology. Two writing routes are recognised: a lactyl-coenzyme A (lactyl-CoA)-dependent route mediated by p300/CBP and other KAT-family acetyltransferases [1,2], and a lactyl-CoA-independent route in which AARS1 and AARS2 use lactate and ATP to form a lactyl-adenosine monophosphate (lactyl-AMP) intermediate and transfer the lactyl group directly [3,4]. Erasure is attributed mainly to class I histone deacetylases HDAC1–3 and to selected sirtuins [2], and lactylation of non-histone substrates has been connected to DNA repair, immune signalling and metabolic control [5,7,10]. Because the writers, erasers and readers are ordinary genes, their activity appears in a transcriptome as a change in mRNA abundance; the modification itself does not.

In parallel, single-cell foundation models have moved from representation learning toward perturbation prediction. Cell2Sentence reframes a cell as a sentence of ranked gene tokens [8]; scGPT, Geneformer and scFoundation scale the same intuition to tens of millions of cells [11–13]; and GEARS predicts transcriptional outcomes of unseen multigene perturbations from a graph of gene relationships [14]. CellGemma extends the framing to a Gemma 4 E4B backbone with 4.5 billion effective parameters and a vocabulary of 19,881 gene-specific tokens, and accepts four intervention modalities — small molecules as simplified molecular-input line-entry system (SMILES) strings, cytokines, CRISPR perturbations and real-world treatments — emitting a residual differential-expression sequence relative to a population baseline [6]. These systems are now marketed as in-silico screens and are increasingly asked to answer questions that are, strictly, about post-translational states: which writer to inhibit, which eraser to spare, whether a lactate-axis drug acts on the modification or on metabolism.

The two literatures meet at a question that has not been posed as a measurement problem. A cellular foundation model receives gene identities and expression values; a PTM is a covalent state of a protein that is invisible at both ends of that channel. Observability, in the control-theoretic sense, is a property of the pair (state, measurement): a state is observable if its value can be reconstructed from the outputs available. Applied here, lactylation is unobservable if no admissible input encodes its site occupancy and no admissible output reports it. The corollary is what matters experimentally: the popular proxy — knock down the enzyme that writes the mark and read the transcriptional consequence — measures the downstream programme of an enzyme, not the mark. Whether that proxy is informative is an empirical question about how much of the enzyme's transcriptional footprint is specific to its catalytic function.

Figure 1 gives the problem framework. The observable dimensions of the model are jointly defined by its input tokens and output target; lactylation falls inside a two-sided gap.

![Figure 1](figures/fig1_token_space_gap_EN.png)

**Figure 1** Input/output dimensionality of a cellular foundation model and the observability gap for lactylation. **A** Input token space (gene tokens, small-molecule SMILES, cytokines and CRISPR perturbations), none of which encodes modification site or stoichiometry; **B** output as a residual differential-expression token sequence relative to the population mean, resolved only at transcript abundance; **C** lysine lactylation (Kla) is neither encodable at the input nor recoverable from the output, so knockdown-based inference yields downstream transcriptional phenotype rather than modification-level evidence.

We therefore treat lactylation as a test case and ask three questions. First, can a CFM report the state of the lactylation machinery at all — do writer and eraser genes appear among predicted differentially expressed genes when the lactate axis is perturbed? Second, is the signal that a writer knockdown does produce specific to that writer, or is it a shared stress programme recruited by any perturbation of the same pathway? Third, does a target-specific small molecule that inhibits the writer phenocopy the knockdown in the model's representation, and does the model distinguish it from a structurally related substrate analogue? To answer them we designed five computational rounds in CellGemma, spanning metabolic drugs, single-gene CRISPRi across a 12-member writer/eraser family, a pharmacological closed loop, and paired perturbations, in two cell lines, with four random seeds for the load-bearing comparisons. A sixth, site-layer analysis with a dedicated sequence model was added to delineate the practical boundary of what "unobservable" means.

The paper makes four contributions. It defines PTM observability for CFMs as a testable property rather than an assumption, and supplies the measurement protocol (hit counting on writer/eraser genes, cross-cell-line Jaccard, family-wide signature sharing, direction-resolved closed loop). It reports that the boundary is closed in the model we tested: the machinery is not reported, the knock-down signature is shared across unrelated enzymes, and the inhibitor-versus-substrate discrimination is unstable. It converts the negative result into a design rule — the informative use of CFMs on modification biology is to predict the transcriptional consequences of a perturbation, and to hand the modification-level claim back to a measurement that can see the mark. A site-layer demonstration with HybridKla operationalises this rule: candidate residues can be nominated reproducibly from sequence, but the same analysis shows why such nominations cannot substitute for direct modification measurements.

---

## 2 Methods

### 2.1 Model and data

CellGemma weights (15 GB, three safetensors shards) were used together with the accompanying `controls_sample.json` (baseline cells), `kg_sentences.json` (STRING protein–protein interaction triples covering all 19,881 genes), and three dataset decoders (tahoe/A549, k562/K562, l1000). The runtime was WSL Ubuntu-24.04 with a conda `cellgemma` environment (Python 3.12, PyTorch with CUDA 12.8, transformers 5.25) on a single RTX 5090 Laptop GPU (24.5 GB); loaded model memory was 15.5 GB. Drug SMILES strings were resolved through PubChem and cached locally.

### 2.2 Drug-perturbation protocol

The official drug prompt template was used: drug name + SMILES + concentration + Source (baseline cell sentence) + Mean Global prediction + Target. Generation was capped at 512 tokens per drug with seed 0 and temperature 0.7; `+GENE`/`−GENE` tokens were parsed into differential gene sets.

### 2.3 Gene-perturbation protocol

The combinatorial-perturbation schema of Table M.3 in the CellGemma technical report was implemented independently: `Gene inhibition` + gene name + the first 24 STRING protein–protein interaction (PPI) triples + Gene description + Cell name, followed by Source and Mean Global prediction. The original drug script was left unchanged. For paired perturbations, the PPI triples and descriptions of both genes were placed in the same prompt.

### 2.4 Metrics

Four readouts were used. (1) Jaccard similarity of differential gene sets. (2) Direction concordance: sign agreement and conflict counts across the up-/down-regulated intersections of two gene sets. (3) Signature-gene hits: a core integrated stress response / one-carbon metabolism set (ATF4, ATF3, ATF5, DDIT3, DDIT4, TRIB3, XBP1, CHAC1, EIF4EBP1, MTHFD2, PHGDH, PSAT1, PSPH, SHMT2, SLC7A11, CTH and related genes). (4) Self-hits among writer/eraser genes.

### 2.5 Experimental design and replication

Five rounds were run: (i) four drugs (2-deoxyglucose, sodium oxamate, dichloroacetate, sodium lactate) × two cell lines; (ii) AARS1, EP300, KAT2A, HDAC3 × two cell lines; (iii) β-alanine, L-alanine, sodium lactate × two cell lines; (iv) eight additional genes (AARS2, KAT5, KAT8, KAT7, SIRT1, SIRT3, HDAC1, HDAC2) × K562; (v) three paired perturbations (AARS1+ATF4, AARS1+DDIT3, AARS1+AARS2) × K562.

To assess technical reproducibility, the load-bearing comparisons (AARS1 knockdown, β-alanine and controls) were re-run with random seeds 1, 2 and 3 and pooled with the original seed 0 as n = 4 technical replicates. Statistics are mean ± standard deviation and descriptive; no between-group significance tests were performed because seeds are not independent biological replicates.

### 2.6 Site-layer candidate prediction

To delineate the applicable boundary of "unobservable" and provide an actionable alternative, HybridKla [15] was introduced as a site-layer complement. The tool was trained on a benchmark of 23,984 experimentally verified Kla sites in 7,297 proteins from 14 species, integrating two automated encoding strategies (an ESM2 protein language model and a six-layer long short-term memory network, LSTM) with six hand-crafted feature encodings (ACF, AAINDEX, CKSAAP, GPS, OBC, PseAAC), fused by deep neural networks to output a Kla probability per lysine residue (area under the curve, AUC 0.8460).

Inputs were human UniProt sequences: p53 (P04637, 393 aa), AARS1 (P49588, 968 aa), YAP1 (P46937, 504 aa) and cGAS (Q8N884, 522 aa). Each lysine was scored as a KSP(25,25) peptide — the target residue plus 25 residues upstream and downstream — giving 153 K sites in total. The web service applies three built-in thresholds: high 0.8562, medium 0.7912, low 0.7144. To exclude server-side stochasticity, the same batch was submitted three times independently and compared site by site. It must be emphasised that HybridKla predicts sequence-context site propensity, not whether a residue is actually lactylated in a cell. For an independent evidence source we examined the public training dataset PTMBenchmark-40 [16], comprising 3,101,814 site records across 40 PTM classes, including 3,152 lactylation entries (1,455 human; train/test/validation 2,986/118/48), with labels derived from UniProt and dbPTM experimental annotations. We examined the dataset annotations only; the ProtSyntax model itself was not run because its weights are not publicly released. Database annotations and sequence-model predictions are distinct evidence types.

---

## 3 Results

### 3.1 Metabolic drugs do not report the lactylation machinery

All eight drug × cell-line combinations executed successfully. Writer/eraser genes showed near-zero hits (only CREBBP down-regulation was hit by 2-deoxyglucose and dichloroacetate in A549). Shared differentially expressed genes between K562 and A549 for the same drug numbered only 14–24 (Jaccard 0.029–0.050) and were dominated by housekeeping genes. Glycolytic genes changed in opposite directions across the two cell lines (mostly down in K562, up in A549), indicating sensitivity to baseline metabolic context but no access to the lactylation layer.

### 3.2 AARS1 knockdown yields a reproducible ISR signature

AARS1 knockdown in K562 produced up-regulation of 15 ISR / one-carbon metabolism genes (ATF4, ATF3, ATF5, DDIT3, DDIT4, TRIB3, XBP1, EIF4EBP1, MTHFD2, PHGDH, PSAT1, PSPH, SHMT2, SLC7A11, CTH), whereas EP300, KAT2A and HDAC3 gave 0, 1 and 0 hits respectively.

### 3.3 A target-specific inhibitor phenocopies knockdown, with unstable substrate discrimination

β-Alanine is a documented competitive inhibitor of AARS1 (binding Kd 2.7 μM for the *E. coli* enzyme and 4.0 μM for the human enzyme, lower than the 13/35 μM of lactate) [3]. In K562, β-alanine and AARS1 knockdown shared 177–189 differentially expressed genes with Jaccard 0.558 ± 0.026 across four seeds, with zero direction conflicts in every seed; the ISR hit count of AARS1 knockdown was stable at 15.00 ± 0.00. The phenocopy itself is therefore reproducible.

However, the natural-substrate control L-alanine produced a nearly identical ISR programme in two of four seeds (ISR hits 14 and 16; Jaccard 0.524 and 0.507) and no ISR hits in the other two (Jaccard 0.141 and 0.119). In half of the random seeds the model therefore could not distinguish a competitive inhibitor from its natural substrate. This instability suggests that CellGemma represents amino-acid-like small molecules at a coarse category level rather than through precise molecule–target interaction. In A549 the between-group gap was small to begin with (β-alanine 0.386 vs L-alanine 0.318), likewise failing to support specificity.

### 3.4 The ISR signature is shared across the writer/eraser family

Across twelve genes, core ISR hits formed three clusters: AARS1 (8/8), AARS2 (8/8) and SIRT3 (7/8) formed the high-hit cluster, with AARS1–AARS2 Jaccard 0.60 and AARS1–SIRT3 0.50; EP300, KAT2A, KAT5, KAT8 and HDAC1–3 gave zero hits, with EP300–HDAC3 clustering together at Jaccard 0.51. This distribution is incompatible with a lactyl-CoA-dependent KAT-writing route and consistent with an aminoacylation/mitochondrial metabolism axis (Figure 2).

![Figure 2](figures/fig2_isr_family_matrix_EN.png)

**Figure 2** Core integrated stress response (ISR) hit matrix for 12 lactylation writer/eraser genes under CRISPRi in K562 (one prediction per gene). Rows are grouped by enzymatic class: alanyl-tRNA synthetases (AARS1, AARS2), delactylases (SIRT3, SIRT1, HDAC1–3) and acetyl/lactyltransferases (KAT7, EP300, KAT2A, KAT5, KAT8); columns are the eight core ISR genes; the right-hand bars give hit counts. Red denotes up-regulation of the corresponding ISR gene upon knockdown. The signal is confined to AARS1/AARS2 (8/8 each) and SIRT3 (7/8), whereas all lactyl-CoA-dependent p300/KAT writers and HDAC erasers are zero.

### 3.5 Paired perturbations show no epistasis

Under AARS1+ATF4 dual inhibition, all 14 ISR genes other than ATF4 itself remained up-regulated; AARS1+DDIT3 produced no rescue. Jaccard between the three pairs and AARS1 single inhibition was only 0.34–0.35 (the longer prompt reordered the output genes). This implementation of paired perturbation does not support mechanistic rescue judgement and is recorded as a negative result.

### 3.6 HybridKla nominates high-confidence candidate lactylation sites

All 153 K sites were scored. Three independent submissions were identical at every site (maximum absolute difference 0.000000; unchanged TOP10 ranking), indicating deterministic service output. At the high-confidence threshold of 0.8562, cGAS yielded five hits (K50 0.8915, K21 0.8883, K63 0.8836, K7 0.8760, K198 0.8703) and AARS1 four (K641 0.8820, K396 0.8783, K762 0.8649, K338 0.8646); YAP1 (best K90 0.7147) and p53 (best K164 0.6697) had no high-confidence site. These scores reflect sequence-context propensity only.

Cross-checking against the experimental-evidence database PTMBenchmark-40 revealed site-level conflicts (Table 1). p53 K120 and K139 are annotated as experimental positives (source = uniprot, evidence = gold, Tier 2) yet scored 0.6469 (rank 35/153) and 0.1421 (rank 88/153); YAP1 K90 is likewise a database positive but scored 0.7147 (low tier only); conversely, cGAS K50 is explicitly annotated negative (source = negative_same_residue) while receiving the highest score of all 153 sites (0.8915); AARS1 K641 has no lactylation record in the database despite a score of 0.8820.

Our earlier suggestion to prioritise cGAS K50/K21/K63 and AARS1 K641/K396 for validation is therefore withdrawn: cGAS K50 directly conflicts with the database, and the remaining sites lack independent experimental annotation. Two site-layer evidence sources giving opposite conclusions on the same proteins indicates that sequence propensity cannot set site priority; site-level claims require site-specific mass spectrometry.

---

**Table 1** Cross-check of key sites between sequence-model prediction and experimental-annotation database.

| Site | PTMBenchmark-40 annotation | HybridKla score | Agreement |
|---|---|---:|---|
| p53 K120 | Positive (UniProt, gold, Tier 2) | 0.6469 | discordant |
| p53 K139 | Positive (UniProt, gold, Tier 2) | 0.1421 | strongly discordant |
| YAP1 K90 | Positive (UniProt, gold, Tier 2) | 0.7147 (low tier) | directionally concordant |
| cGAS K50 | Negative (negative_same_residue) | 0.8915 (highest) | opposite |
| AARS1 K641 | No lactylation record | 0.8820 | no comparator |

Annotations derive from UniProt/dbPTM experimental records compiled in PTMBenchmark-40; they are not model predictions.

## 4 Discussion

Five methodological conclusions follow.

**First, PTMs are not directly observable in current cellular foundation models.** The CellGemma token system comprises genes, small-molecule structures and cytokines, with no dimension for PTMs such as lactylation or acetylation. Any inference about lactylation function is therefore indirect. Knocking down a writer or eraser does produce a genuine transcriptional phenotype, but that phenotype mixes all functions of the enzyme and cannot be attributed to the modification itself. In this study, KAT-family knockdown gave zero ISR hits while the AARS1 signal clustered with the AARS family and SIRT3, directly illustrating the point. Caution is warranted: KAT family members are functionally redundant and CRISPRi is inhibition rather than complete knockout, so a zero hit means only that no ISR was observed under these conditions, not that the pathway cannot produce stress.

**Second, the model captures phenotypic similarity but cannot stably discriminate structurally related molecules.** The Jaccard of 0.558 ± 0.026 with zero direction conflicts between β-alanine and AARS1 knockdown shows that molecule-perturbation / gene-perturbation phenocopy is stable; yet the natural substrate L-alanine triggered a nearly identical ISR programme in half of the seeds (J up to 0.524). The data therefore support phenotype mimicry but not target-specific binding as its cause. This negative result further indicates that the model's representation of inputs remains at category level. Moreover, even if specificity were established, AARS1 has dual identity as an alanyl-tRNA synthetase and a lactyltransferase, so transcriptional phenotype is still not modification-level evidence; determining modification change requires direct measurement such as site-specific mass spectrometry of p53 K120/K139la.

**Third, paired perturbations cannot be used for mechanistic inference.** Under the simplified prompt implementation, dual perturbations produced no epistasis. This primarily reflects a limitation of the implementation and cannot be extrapolated into a general statement about model capability; it is nevertheless sufficient to warn that mechanistic chains built from single perturbations should not be extended directly to combinations. This is consistent with the official benchmark, where paired perturbations require a dedicated additive-prior field [6].

**Fourth, site candidates and experimental-annotation databases disagree; computation cannot adjudicate modification state.** Scanning four target proteins with HybridKla and cross-checking against UniProt/dbPTM annotations in PTMBenchmark-40 showed that p53 K120/K139 and YAP1 K90 are experimental positives scored low by HybridKla, whereas cGAS K50 is annotated negative yet received the highest score. On one hand this shows that the model cannot see PTMs is not absolute; a purpose-trained model yields a candidate list. On the other, the two site-layer evidence sources directly conflict, so sequence propensity can neither confirm nor refute modification at a given residue. In a layered workflow, sequence-model output is therefore only a hypothesis to be cross-checked against experimental databases, with modification-level claims settled by site-specific mass spectrometry. Lactylation is scarce in PTMBenchmark-40 (3,152 entries, 0.10%, 1/590 of phosphorylation), which itself contributes to instability of computational site-level conclusions.

**Fifth, reframing the question cannot circumvent the observability boundary.** A natural proposal is to bypass the modification event and instead predict the transcription programme that depends on it — for example, comparing transcriptional responses to lactylation-writer knockdown versus a K→R (lysine-to-arginine) substitution that cannot be lactylated, thereby reading out modification function indirectly. Examination of the CellGemma technical report shows that this route is closed. Its prompt schema (Table M.3) contains only perturbation type (Gene activation/inhibition), gene name, STRING PPI triples, gene description and cell name; there is no field for residue number, amino-acid substitution or mutant identity. Its 15,905 perturbations span four categories (small molecules, CRISPRi/a genes, cytokines, clinical), with all genetic perturbations at gene level and no point-mutant or saturation-mutagenesis screens. Writing "p53 K120R" into the gene-description field would be treated as ordinary text with no learned phenotype correspondence — the same failure mode as writing "lactylates lysine residues" into HybridKla prompts. The boundary is therefore structural, jointly determined by vocabulary, training objective and output space, and cannot be sidestepped by reformulating the question.

This study has limitations. Only one foundation model was evaluated; all results are computational predictions without wet-laboratory validation; only two cell lines were used; and site-level perturbations such as K→R substitutions are outside the model's supported input space, precluding an indirect test.

---

## 5 Conclusion

Cellular foundation models do not offer direct observability of lactylation and other post-translational modifications. The strategy of inferring modification function indirectly by knocking down the encoding enzyme largely fails in current models; molecular perturbations can stably mimic gene knockdown at the transcriptional-phenotype level, but the model cannot stably distinguish a target inhibitor from its natural substrate, and transcriptional phenotype is not modification-level evidence. For PTM-focused studies we recommend a layered workflow: cellular foundation models are limited to transcriptional-hypothesis generation, dedicated sequence models such as HybridKla supply site candidates, and modification-level conclusions are reserved for site-specific experiments; because site-level perturbations are outside the input space of cellular foundation models, reframing the question cannot circumvent this boundary.

---

## Data and code availability

All prediction outputs, analysis scripts and figure sources are listed in the Chinese-language source manuscript and its appendix (same directory). CellGemma weights and accompanying data are publicly released by Google DeepMind (technical report: reference [6]); no unpublished data were used. HybridKla predictions were obtained through its public web service (reference [15]); raw returns, ranked site tables and technical-replicate statistics are archived locally and available on reasonable request. The HybridKla weights were downloaded from the authors' official service and contain an ESM2 (Evolutionary Scale Modeling 2) protein language model, not an ESMFold (Evolutionary Scale Modeling Fold) structure-prediction model; the configuration file (`esmfold_config: null`, `is_folding_model: false`), complete weight-file inventory and SHA-256 checksums are documented in `HybridKla_模型配置溯源附录_20261205.md`. The authors' released package omits `Meta_model.pth`, precluding local reproduction; we therefore used the web service with three technical replicates instead.

## Author contributions

Sitao Yang: study design, model deployment and computation, data analysis, manuscript writing.

## Funding

Yunnan Provincial Department of Education Scientific Research Fund (2026J0890).

## Conflict of interest

The author declares no conflict of interest.

## Ethics

This study used only publicly available models and data, involved no human or animal subjects, and required no ethical approval.

---

## References

[1] Zhang D, Tang Z, Huang H, et al. Metabolic regulation of gene expression by histone lactylation. Nature, 2019, 574(7779):575–580. doi:10.1038/s41586-019-1678-1. PMID:31645732.

[2] Moreno-Yruela C, Zhang D, Wei W, et al. Class I histone deacetylases (HDAC1–3) are histone lysine delactylases. Science Advances, 2022, 8(3):eabi6696. doi:10.1126/sciadv.abi6696. PMID:35044827.

[3] Zong Z, Xie F, Wang S, et al. Alanyl-tRNA synthetase, AARS1, is a lactate sensor and lactyltransferase that lactylates p53 and contributes to tumorigenesis. Cell, 2024, 187(10):2375–2392.e33. doi:10.1016/j.cell.2024.04.002. PMID:38653238.

[4] Li H, Liu C, Li R, et al. AARS1 and AARS2 sense L-lactate to regulate cGAS as global lysine lactyltransferases. Nature, 2024, 634(8036):1229–1237. doi:10.1038/s41586-024-07992-y. PMID:39322678.

[5] Chen H, Li Y, Li H, et al. NBS1 lactylation is required for efficient DNA repair and chemotherapy resistance. Nature, 2024, 631(8021):663–669. doi:10.1038/s41586-024-07620-9. PMID:38961290.

[6] Google DeepMind. CellGemma: Predicting transcriptional responses to diverse perturbations. Technical report, 2026. https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf (preprint technical report; no formal journal volume).

[7] Liu H, Ge B. Lactylation as a post-translational regulator of cGAS and immunity. Molecular Cell, 2024, 84(23):4483–4485. doi:10.1016/j.molcel.2024.11.018. PMID:39642855.

[8] Levine D, Rizvi SA, Lévy S, et al. Cell2Sentence: teaching large language models the language of biology. bioRxiv, 2024. doi:10.1101/2023.09.11.557287. PMID:39554079. PMCID:PMC11565894.

[9] Li Y, Chen L, Jin Y. Writers, erasers and readers of lactylation. Chinese Journal of Biochemistry and Molecular Biology, 2025, 41(7):925–932. doi:10.13865/j.cnki.cjbmb.2025.05.1057. (in Chinese)

[10] Wu P, Zhang J, Jiang Z, et al. Lactate-lactylation in tumor angiogenesis and progression: mechanisms, biomarker potential, and therapeutic implications. Biomarker Research, 2026, 14(1):21. doi:10.1186/s40364-026-00898-z. PMID:41593811. PMCID:PMC12857134.

[11] Cui H, Wang C, Maan H, et al. scGPT: toward building a foundation model for single-cell multi-omics using generative AI. Nature Methods, 2024, 21:1470–1480. doi:10.1038/s41592-024-02201-0. PMID:38409223.

[12] Theodoris CV, Xiao L, Chai Z, et al. Transfer learning enables predictions in network biology. Nature, 2023, 618:616–624. doi:10.1038/s41586-023-06139-9. PMID:37258680.

[13] Hao M, Gong J, Zeng X, et al. Large-scale foundation model on single-cell transcriptomics. Nature Methods, 2024, 21:1481–1491. doi:10.1038/s41592-024-02305-7. PMID:38844628.

[14] Roohani Y, Huang K, Leskovec J. Predicting transcriptional outcomes of novel multigene perturbations with GEARS. Nature Biotechnology, 2024, 42:927–935. doi:10.1038/s41587-023-01905-6. PMID:37592036.

[15] Ning W, Qin F, Zhou Z, et al. HybridKla: a hybrid deep learning framework for lactylation site prediction. Briefings in Bioinformatics, 2025, 26(4):bbaf375. doi:10.1093/bib/bbaf375. PMID:40736746.
[16] Lin Y, Wu J, Zhou Y, et al. ProtSyntax: a protein large language model for decoding post-translational modification syntax and function. bioRxiv preprint, 2026. doi:10.64898/2026.07.18.739331. Dataset PTMBenchmark-40: https://huggingface.co/datasets/Ethan-Lin/PTMBenchmark-ProtSyntax (preprint under review; only public dataset annotations were used; model weights are not released and the model was not run).

---

## Figure legends

**Figure 1** Input/output dimensionality of a cellular foundation model and the observability gap for lactylation. **A** Input token space (gene tokens, small-molecule SMILES, cytokines and CRISPR perturbations), none of which encodes modification site or stoichiometry; **B** output as a residual differential-expression token sequence relative to the population mean, resolved only at transcript abundance; **C** lysine lactylation (Kla) is neither encodable at the input nor recoverable from the output, so knockdown-based inference yields downstream transcriptional phenotype rather than modification-level evidence.

**Figure 2** Core integrated stress response (ISR) hit matrix for 12 lactylation writer/eraser genes under CRISPRi in K562 (one prediction per gene). Rows are grouped by enzymatic class: alanyl-tRNA synthetases (AARS1, AARS2), delactylases (SIRT3, SIRT1, HDAC1–3) and acetyl/lactyltransferases (KAT7, EP300, KAT2A, KAT5, KAT8); columns are the eight core ISR genes; the right-hand bars give hit counts. Red denotes up-regulation of the corresponding ISR gene upon knockdown. The signal is confined to AARS1/AARS2 (8/8 each) and SIRT3 (7/8), whereas all lactyl-CoA-dependent p300/KAT writers and HDAC erasers are zero.

---

> Traceability note: all numerical values in this manuscript are transcribed from the Chinese-language source manuscript `../方法学论文_基础模型对乳酸化修饰的可观测性边界.md` and the per-experiment reports in `D:\pmodel\results\cellgemma_lactate\`. Reference numbering follows the English version ([11] scGPT, [15] HybridKla) and differs from the Chinese version ([11] HybridKla).
