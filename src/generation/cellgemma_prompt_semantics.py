"""Prompt-semantics control for the AARS-family ISR signature.

Devil's Advocate challenge #6: in K562, AARS1 is invisible in the input
(top-1,000 window), so the knockdown is delivered purely as text. If the
ISR signature is produced by the *description text* rather than by the
model's representation of the gene, a 2x2 design separates the two:

    condition                     slot gene   description          expected if TEXT   expected if GENE
    1  AARS1 / real desc          AARS1       AARS1 (real)         8/8                 8/8   (already run: 8/8/8)
    2  AARS1 / shuffled desc      AARS1       AARS1 words shuffled 0/8                 8/8
    3  HDAC3 / AARS1 desc         HDAC3       AARS1 (real)         8/8                 0/8   (HDAC3 real: 0/0/0)
    4  HDAC3 / real desc          HDAC3       HDAC3 (real)         0/8                 0/8

Only conditions 2 and 3 are new. Three seeds each, random seed reset before
every generation (same protocol as the twelve-gene panel).

Author: Sitao Yang
Affiliation: School of Pharmaceutical Sciences, Dali University, and Dali Bai Autonomous
             Prefecture People's Hospital, Yunnan, China
Contact: yangsitaoasprin@swu.edu.cn / yangsitaoasprin@126.com
Licence: MIT for this code; the dumps and docs are CC BY 4.0 (see LICENSE and LICENSE-DATA)
Deposit: https://github.com/yangsitaoasprin/cellgemma-lactylation-audit
"""
from __future__ import annotations
import argparse, json, os, random, sys, time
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
GENE_DESC = {
    "AARS1": "The AARS1 gene encodes alanyl-tRNA synthetase 1, which charges alanine onto tRNA Ala and, "
             "under high lactate, functions as a pan-lactyltransferase that lactylates lysine residues "
             "on proteins including p53 and YAP, linking lactate sensing to tumorigenesis.",
    "HDAC3": "The HDAC3 gene encodes histone deacetylase 3, a class I deacetylase that removes acetyl "
             "and lactyl groups from lysine residues and serves as a delactylase in the nucleus.",
}
CORE8 = ["ATF3", "ATF4", "ATF5", "DDIT3", "DDIT4", "EIF4EBP1", "TRIB3", "XBP1"]


def load_json(p):
    return json.load(open(p, encoding="utf-8"))


def uniq(seq):
    seen, out = set(), []
    for x in seq:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def top_genes(v, genes, k=1000):
    return " ".join([genes[i] for i in np.argsort(v)[::-1] if v[i] > 0][:k])


def shuffled(desc, seed=7):
    """Deterministic word-order shuffle: same vocabulary, broken syntax."""
    rng = random.Random(seed)
    words = desc.split()
    rng.shuffle(words)
    return " ".join(words)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cell", default="K562")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--tokens", type=int, default=512)
    ap.add_argument("--out", default="panel_prompt_semantics.txt")
    args = ap.parse_args()
    seeds = [int(s) for s in args.seeds.split(",") if s.strip()]

    controls_all = load_json(os.path.join(MODEL_DIR, "controls_sample.json"))
    ds = next((k for k, v in controls_all.items()
               if str(v.get("cell_line", "")).upper() == args.cell.upper()), None)
    if ds is None:
        print("ERROR cell line", args.cell, file=sys.stderr)
        return 2

    dec_dir = os.path.join(MODEL_DIR, "decoders", ds)
    kg = load_json(os.path.join(MODEL_DIR, "kg_sentences.json"))
    payload = controls_all[ds]
    genes = [g.upper() for g in payload["genes"]]
    ctrl = np.array(payload["cells"][0]["expression"], dtype=np.float32)
    md = {k.upper(): float(v) for k, v in
          load_json(os.path.join(dec_dir, "mean_delta_global.json")).items()}
    baseline = np.maximum(0.0, ctrl + np.array([md.get(g, 0.0) for g in genes], dtype=np.float32))
    gidx = {g: i for i, g in enumerate(genes)}
    src, mg = top_genes(ctrl, genes), top_genes(baseline, genes)

    tok = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_DIR, device_map="auto", dtype=torch.bfloat16,
        trust_remote_code=True, use_kernels=False, attn_implementation="sdpa").eval()
    eot = tok.convert_tokens_to_ids("<turn|>")

    # 条件矩阵：只跑新增的两条
    conditions = [
        ("AARS1_real", "AARS1", GENE_DESC["AARS1"]),
        ("AARS1_shuffled", "AARS1", shuffled(GENE_DESC["AARS1"])),
        ("HDAC3_AARS1desc", "HDAC3", GENE_DESC["AARS1"]),
        ("HDAC3_real", "HDAC3", GENE_DESC["HDAC3"]),
    ]
    only = {"AARS1_shuffled", "HDAC3_AARS1desc", "HDAC3_real"}

    with open(args.out, "w", encoding="utf-8") as fout:
        for seed in seeds:
            for tag, slot, desc in conditions:
                if tag not in only:
                    continue
                lines = [l for l in kg.get(slot, "").splitlines() if l.strip()][:24]
                pert = ("Gene inhibition: " + slot + "\n" + "\n".join(lines) +
                        "\n\nGene description: " + desc + "\n\nCell name: " + args.cell.upper())
                prompt = (PREAMBLE + "\n\n" + pert + "\n\nSource: " + src +
                          "\n\nMean Global prediction: " + mg + "\nTarget: ")
                inputs = tok("<bos><|turn>user\n" + prompt + "<turn|>\n<|turn>model\n",
                             return_tensors="pt", add_special_tokens=False).to(model.device)
                torch.manual_seed(seed)
                t0 = time.time()
                with torch.no_grad():
                    gen = model.generate(**inputs, max_new_tokens=args.tokens, do_sample=True,
                                         temperature=0.7, pad_token_id=tok.pad_token_id,
                                         eos_token_id=[tok.eos_token_id, eot])
                text = tok.decode(gen[0, inputs["input_ids"].shape[1]:],
                                  skip_special_tokens=True).strip()
                toks = text.split()
                up = uniq([t[1:].upper() for t in toks if t.startswith("+") and t[1:].upper() in gidx])
                dn = uniq([t[1:].upper() for t in toks if t.startswith("-") and t[1:].upper() in gidx])
                core = [g for g in CORE8 if g in up]
                fout.write("### %s [seed=%d]\nUP: %s\nDOWN: %s\n\n"
                           % (tag, seed, " ".join(up), " ".join(dn)))
                fout.flush()
                print("[seed=%d] %-18s core_ISR=%d/8 (n=%d) %.1fs"
                      % (seed, tag, len(core), len(core), time.time() - t0), flush=True)
    print("[saved]", args.out)


if __name__ == "__main__":
    raise SystemExit(main())
