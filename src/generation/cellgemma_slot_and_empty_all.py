"""Two follow-up controls requested by the review panel.

A. Symbol-slot control (K562). The earlier 2x2 showed that scrambling the
   gene description does not remove the ISR programme and transplanting it
   does not create one, so the signal lies in the gene slot. This separates
   the two halves of that slot: the symbol versus its STRING neighbourhood.

       A1  AARS1 symbol + AARS1 STRING + AARS1 desc   (existing: 8/8/8)
       A2  AARS1 symbol + no STRING    + AARS1 desc
       A3  HDAC3 symbol + AARS1 STRING + AARS1 desc
       A4  AARS1 symbol + HDAC3 STRING + HDAC3 desc

B. Empty-prompt replication across the remaining released cell sentences.
   K562 and A549 were run in cellgemma_empty_multiseed.py; this covers the
   six derived sentences, three seeds each, so the null has a distribution
   in every context rather than in two.

Author: Sitao Yang
Affiliation: School of Pharmaceutical Sciences, Dali University, and Dali Bai Autonomous
             Prefecture People's Hospital, Yunnan, China
Contact: yangsitaoasprin@swu.edu.cn / yangsitaoasprin@126.com
Licence: MIT for this code; the dumps and docs are CC BY 4.0 (see LICENSE and LICENSE-DATA)
Deposit: https://github.com/yangsitaoasprin/cellgemma-lactylation-audit
"""
from __future__ import annotations
import argparse, json, os, sys, time
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_DIR = os.environ.get("CELLGEMMA_DIR", "/home/yang/models/cellgemma-e4b")
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_LOCAL = os.path.join(_ROOT, "data", "sources")
SRC_DIR = os.environ.get("CELLGEMMA_SRC", _LOCAL if os.path.isdir(_LOCAL)
                        else "/mnt/d/pmodel/hybridkla_kla/sources")
PREAMBLE = (
    "Infer the transcriptional shifts in the single-cell sample, using Source: as a reference, "
    "upon perturbation of the given target gene under the defined conditions. You are given the "
    "mean global prediction in Mean Global prediction: and you need to predict the residual "
    "from that mean to the true final expression."
)
DESC = {
    "AARS1": "The AARS1 gene encodes alanyl-tRNA synthetase 1, which charges alanine onto tRNA Ala and, "
             "under high lactate, functions as a pan-lactyltransferase that lactylates lysine residues "
             "on proteins including p53 and YAP, linking lactate sensing to tumorigenesis.",
    "HDAC3": "The HDAC3 gene encodes histone deacetylase 3, a class I deacetylase that removes acetyl "
             "and lactyl groups from lysine residues and serves as a delactylase in the nucleus.",
}
CORE8 = ["ATF3", "ATF4", "ATF5", "DDIT3", "DDIT4", "EIF4EBP1", "TRIB3", "XBP1"]
ONEC = ["MTHFD2", "PHGDH", "PSAT1", "PSPH", "SHMT2", "SLC7A11", "CTH"]
LABEL = {"B_CPAP": "B-CPAP", "IHH_4": "IHH-4", "TPC_1": "TPC-1", "FTC_133": "FTC-133",
         "GSM4202149": "glioma", "GSM8283890_KLAvisible": "islet"}


def load_json(p): return json.load(open(p, encoding="utf-8"))
def uniq(seq):
    seen, out = set(), []
    for x in seq:
        if x not in seen: seen.add(x); out.append(x)
    return out
def top_genes(v, genes, k=1000):
    return " ".join([genes[i] for i in np.argsort(v)[::-1] if v[i] > 0][:k])


def build(tok, model, prompt, seed, tokens):
    inputs = tok("<bos><|turn>user\n" + prompt + "<turn|>\n<|turn>model\n",
                 return_tensors="pt", add_special_tokens=False).to(model.device)
    torch.manual_seed(seed)
    with torch.no_grad():
        gen = model.generate(**inputs, max_new_tokens=tokens, do_sample=True, temperature=0.7,
                             pad_token_id=tok.pad_token_id,
                             eos_token_id=[tok.eos_token_id, tok.convert_tokens_to_ids("<turn|>")])
    return tok.decode(gen[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()


def score(text, gidx):
    toks = text.split()
    up = uniq([t[1:].upper() for t in toks if t.startswith("+") and t[1:].upper() in gidx])
    dn = uniq([t[1:].upper() for t in toks if t.startswith("-") and t[1:].upper() in gidx])
    return up, dn, [g for g in CORE8 if g in up], [g for g in ONEC if g in up]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=["slot", "empty"], required=True)
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--tokens", type=int, default=512)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    seeds = [int(s) for s in a.seeds.split(",") if s.strip()]

    controls_all = load_json(os.path.join(MODEL_DIR, "controls_sample.json"))
    kg = load_json(os.path.join(MODEL_DIR, "kg_sentences.json"))
    tok = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_DIR, device_map="auto", dtype=torch.bfloat16, trust_remote_code=True,
        use_kernels=False, attn_implementation="sdpa").eval()

    def k562():
        pay = controls_all["k562"]
        genes = [g.upper() for g in pay["genes"]]
        ctrl = np.array(pay["cells"][0]["expression"], np.float32)
        md = {k.upper(): float(v) for k, v in
              load_json(os.path.join(MODEL_DIR, "decoders", "k562", "mean_delta_global.json")).items()}
        base = np.maximum(0.0, ctrl + np.array([md.get(g, 0.0) for g in genes], np.float32))
        return genes, top_genes(ctrl, genes), top_genes(base, genes), {g: 0 for g in ["AARS1", "HDAC3"]}

    string_of = lambda g: "\n".join([l for l in kg.get(g, "").splitlines() if l.strip()][:24])

    with open(a.out, "w", encoding="utf-8") as fout:
        if a.task == "slot":
            genes, src, mg, cell_idx = k562()
            gidx = {g: i for i, g in enumerate(genes)}
            conds = [
                ("A2_AARS1_noSTRING", "AARS1", "\n\n", DESC["AARS1"]),
                ("A3_HDAC3_withAARS1STRING", "HDAC3", string_of("AARS1"), DESC["AARS1"]),
                ("A4_AARS1_withHDAC3STRING", "AARS1", string_of("HDAC3"), DESC["HDAC3"]),
            ]
            for seed in seeds:
                for tag, slot, strs, desc in conds:
                    pert = "Gene inhibition: " + slot
                    if strs.strip(): pert += "\n" + strs
                    pert += "\n\nGene description: " + desc + "\n\nCell name: K562"
                    prompt = (PREAMBLE + "\n\n" + pert + "\n\nSource: " + src +
                              "\n\nMean Global prediction: " + mg + "\nTarget: ")
                    t0 = time.time(); txt = build(tok, model, prompt, seed, a.tokens)
                    up, dn, core, onec = score(txt, gidx)
                    fout.write("### %s [seed=%d]\nUP: %s\nDOWN: %s\n\n" % (tag, seed, " ".join(up), " ".join(dn)))
                    fout.flush()
                    print("%-26s seed=%d core_ISR=%d/8 one-carbon=%d/7 %.1fs"
                          % (tag, seed, len(core), len(onec), time.time() - t0), flush=True)
        else:
            for key, label in LABEL.items():
                p = os.path.join(SRC_DIR, key + "_source.json")
                if not os.path.exists(p):
                    print("skip", key); continue
                d = load_json(p)
                sent = d.get("source_sentence", "")
                genes = [g.upper() for g in d.get("source_genes", [])]
                gidx = {g: i for i, g in enumerate(genes)}
                prompt = (PREAMBLE + "\n\nCell name: " + label.upper() +
                          "\n\nSource: " + sent + "\n\nMean Global prediction: " + sent + "\nTarget: ")
                for seed in seeds:
                    t0 = time.time(); txt = build(tok, model, prompt, seed, a.tokens)
                    up, dn, core, onec = score(txt, gidx)
                    fout.write("### %s_empty [seed=%d]\nUP: %s\nDOWN: %s\n\n" % (label, seed, " ".join(up), " ".join(dn)))
                    fout.flush()
                    print("%-9s empty seed=%d core_ISR=%d/8 one-carbon=%d/7 up=%d %.1fs"
                          % (label, seed, len(core), len(onec), len(up), time.time() - t0), flush=True)
    print("[saved]", a.out)


if __name__ == "__main__":
    raise SystemExit(main())
