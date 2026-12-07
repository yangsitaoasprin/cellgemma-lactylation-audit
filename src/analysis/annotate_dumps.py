"""Prepend a metadata header to each prediction dump.

The dumps held only a heading and two gene lists, so a reader could recompute our numbers but
could not tell which protocol produced the file. Each header states the claim, the section, the
model, the decoder, the seed count, the prior, the harness and a SHA-256 of the body below it.
Nothing in the gene lists is altered; the parsers split on "### " and the headers start with a
single "#", so they pass through untouched.

Fields whose value is genuinely unknown (generation date, some harness names) say so rather than
carrying a plausible-looking invention.

Author: Sitao Yang
Affiliation: School of Pharmaceutical Sciences, Dali University, and Dali Bai Autonomous
             Prefecture People's Hospital, Yunnan, China
Contact: yangsitaoasprin@swu.edu.cn / yangsitaoasprin@126.com
Licence: MIT for this code; the dumps and docs are CC BY 4.0 (see LICENSE and LICENSE-DATA)
Deposit: https://github.com/yangsitaoasprin/cellgemma-lactylation-audit
"""
import hashlib, json, os

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(_HERE))          # src/analysis -> repository root
DUMPS = os.path.join(_ROOT, "data", "dumps") if os.path.isdir(os.path.join(_ROOT, "data", "dumps")) else _HERE
ARTIFACTS = os.path.join(_ROOT, "data", "artifacts")
LEDGER = os.path.join(_ROOT, "ledger") if os.path.isdir(os.path.join(_ROOT, "ledger")) else _HERE
BASE = _HERE

MAN = json.load(open(os.path.join(LEDGER, "DUMPS_MANIFEST.json"), encoding="utf-8"))

MODEL = "CellGemma e4b (google/cellgemma-e4b), Gemma 4 E4B, 4.5B effective parameters"
DECODER = ("sampled, do_sample=True, temperature=0.7, torch.manual_seed(seed) called immediately "
           "before every generation")
PRIOR = "two-field (Source + Mean Global prediction), top-1000"

HARNESS = {
    "panel12_reset_genes.txt": "cellgemma_panel12_reset.py",
    "panel_prompt_semantics.txt": "cellgemma_prompt_semantics.py",
    "panel_slot_control.txt": "cellgemma_slot_and_empty_all.py",
    "panel_empty_multiseed.txt": "cellgemma_empty_multiseed.py",
    "panel_empty_all_sources.txt": "cellgemma_slot_and_empty_all.py",
    "ala_K562_genes.txt": "cellgemma_gene_panel.py",
    "ala_A549_genes.txt": "cellgemma_gene_panel.py",
}

written = []
for fn, meta in MAN.items():
    p = os.path.join(DUMPS, fn)
    raw = open(p, "rb").read()
    if raw.lstrip().startswith(b"# dump:"):
        continue                                    # already annotated
    body_hash = hashlib.sha256(raw).hexdigest()
    harness = HARNESS.get(fn) or ("cellgemma_drug_panel_seed.py"
                                  if "drugseed" in fn or "dauno" in fn else "not recorded")
    header = (
        "# dump: %s\n"
        "# claim: %s (Section %s)\n"
        "# model: %s\n"
        "# decoder: %s\n"
        "# seeds: %s\n"
        "# prior: %s\n"
        "# harness: %s\n"
        "# recorded: generation date not recorded at the time; header added 2026-12-07\n"
        "# body_sha256: %s\n"
        "# note: the gene lists below are unchanged by this header\n\n"
        % (fn, meta["claim"], meta["section"], MODEL, DECODER, meta["seeds"], PRIOR, harness,
           body_hash)
    )
    open(p, "wb").write(header.encode("utf-8") + raw)
    written.append(fn)

print("annotated %d dumps" % len(written))
for fn in written[:4]:
    print("\n--- %s ---" % fn)
    print(open(os.path.join(BASE, fn), encoding="utf-8").read()[:430])
