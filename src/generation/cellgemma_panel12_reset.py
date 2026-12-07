"""Re-run the 12-machinery-gene panel under the FINAL protocol.

Protocol (section 3.4): torch.manual_seed(seed) immediately before EVERY
generation, so a gene's realisation does not depend on its position in the
batch. This replaces the earlier `panel12_seed*` dumps, which were produced
by setting the seed once per invocation.

Twelve genes x three seeds = 36 generations. Output is in the same
`### GENE inhibition / UP: / DOWN:` format used by the earlier panel dumps.

Author: Sitao Yang
Affiliation: School of Pharmaceutical Sciences, Dali University, and Dali Bai Autonomous
             Prefecture People's Hospital, Yunnan, China
Contact: yangsitaoasprin@swu.edu.cn / yangsitaoasprin@126.com
Licence: MIT for this code; the dumps and docs are CC BY 4.0 (see LICENSE and LICENSE-DATA)
Deposit: https://github.com/yangsitaoasprin/cellgemma-lactylation-audit
"""
from __future__ import annotations
import json, os, sys, time
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_DIR = os.environ.get("CELLGEMMA_DIR", "/home/yang/models/cellgemma-e4b")
PREAMBLE = (
    "Infer the transcriptional shifts in the single-cell sample, using Source: as a reference, "
    "upon perturbation of the given target gene under the defined conditions. You are given the "
    "mean global prediction in Mean Global prediction: and you need to predict the residual "
    "from that mean to the true final expression."
)
GENES = ["AARS1", "AARS2", "SIRT3", "SIRT1", "HDAC1", "HDAC2",
         "HDAC3", "KAT7", "EP300", "KAT2A", "KAT5", "KAT8"]
DESC = {
    "AARS1": "The AARS1 gene encodes alanyl-tRNA synthetase 1, which charges alanine onto tRNA Ala and, "
             "under high lactate, functions as a pan-lactyltransferase that lactylates lysine residues "
             "on proteins including p53 and YAP, linking lactate sensing to tumorigenesis.",
    "AARS2": "AARS2 encodes alanyl-tRNA synthetase 2, a mitochondrial aminoacyl-tRNA synthetase that "
             "charges alanine onto mitochondrial tRNA and has also been reported to act as a lysine "
             "lactyltransferase under lactate-rich conditions.",
    "EP300": "EP300 encodes the histone acetyltransferase p300, a global transcriptional coactivator "
             "that catalyses acetylation and lactylation of histone and non-histone lysines.",
    "KAT2A": "KAT2A encodes GCN5, a histone acetyltransferase that acetylates histone H3 and has been "
             "implicated in lysine lactylation of non-histone proteins.",
    "KAT2B": "KAT2B encodes PCAF, a histone acetyltransferase related to GCN5.",
    "KAT5":  "KAT5 encodes TIP60, a histone acetyltransferase involved in DNA damage response.",
    "KAT6B": "KAT6B encodes MORF, a histone acetyltransferase.",
    "KAT7":  "KAT7 encodes HBO1, a histone acetyltransferase required for DNA replication licensing.",
    "KAT8":  "KAT8 encodes MOF, a histone acetyltransferase that acetylates histone H4K16.",
    "HDAC1": "HDAC1 encodes histone deacetylase 1, a class I deacetylase that also removes lactyl groups.",
    "HDAC2": "HDAC2 encodes histone deacetylase 2, a class I deacetylase with delactylase activity.",
    "HDAC3": "HDAC3 encodes histone deacetylase 3, a class I deacetylase that removes acetyl and lactyl groups.",
    "SIRT1": "SIRT1 encodes a NAD-dependent deacetylase reported to remove lactyl groups from lysine residues.",
    "SIRT3": "SIRT3 encodes a mitochondrial NAD-dependent deacetylase with reported delactylase activity.",
    "ELP3":  "ELP3 encodes the catalytic subunit of the elongator complex with acetyltransferase activity.",
}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "panel12_reset_genes.txt"
    seeds = [0, 1, 2]
    c = json.load(open(os.path.join(MODEL_DIR, "controls_sample.json"), encoding="utf-8"))["k562"]
    genes = [g.upper() for g in c["genes"]]
    ctrl = np.array(c["cells"][0]["expression"], np.float32)
    md = {k.upper(): float(v) for k, v in
          json.load(open(os.path.join(MODEL_DIR, "decoders", "k562", "mean_delta_global.json"),
                         encoding="utf-8")).items()}
    base = np.maximum(0, ctrl + np.array([md.get(g, 0) for g in genes], np.float32))
    gidx = {g: i for i, g in enumerate(genes)}
    top = lambda v: " ".join([genes[i] for i in np.argsort(v)[::-1] if v[i] > 0][:1000])
    src, mg = top(ctrl), top(base)
    kg = json.load(open(os.path.join(MODEL_DIR, "kg_sentences.json"), encoding="utf-8"))

    tok = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_DIR, device_map="auto", dtype=torch.bfloat16, trust_remote_code=True,
        use_kernels=False, attn_implementation="sdpa").eval()
    eot = tok.convert_tokens_to_ids("<turn|>")

    with open(out, "w", encoding="utf-8") as f:
        for seed in seeds:
            for g in GENES:
                lines = [l for l in kg.get(g, "").splitlines() if l.strip()][:24]
                pert = ("Gene inhibition: " + g + "\n" + "\n".join(lines) +
                        "\n\nGene description: " + DESC.get(g, "The %s gene encodes a protein target of genetic perturbation." % g) +
                        "\n\nCell name: K562")
                prompt = (PREAMBLE + "\n\n" + pert + "\n\nSource: " + src +
                          "\n\nMean Global prediction: " + mg + "\nTarget: ")
                inputs = tok("<bos><|turn>user\n" + prompt + "<turn|>\n<|turn>model\n",
                             return_tensors="pt", add_special_tokens=False).to(model.device)
                t0 = time.time()
                torch.manual_seed(seed)          # <-- the final protocol
                with torch.no_grad():
                    gen = model.generate(**inputs, max_new_tokens=512, do_sample=True, temperature=0.7,
                                         pad_token_id=tok.pad_token_id,
                                         eos_token_id=[tok.eos_token_id, eot])
                txt = tok.decode(gen[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
                toks = txt.split()
                up = list(dict.fromkeys([t[1:].upper() for t in toks if t.startswith("+") and t[1:].upper() in gidx]))
                dn = list(dict.fromkeys([t[1:].upper() for t in toks if t.startswith("-") and t[1:].upper() in gidx]))
                f.write("### %s inhibition\nUP: %s\nDOWN: %s\n\n" % (g, " ".join(up), " ".join(dn)))
                f.flush()
                print("seed=%d %-7s up=%3d dn=%3d %.1fs" % (seed, g, len(up), len(dn), time.time() - t0), flush=True)
    print("[saved]", out)


if __name__ == "__main__":
    main()
