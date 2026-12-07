"""Empty-prompt control replicated across seeds.

The panel's objection: section 3.5 runs the empty-prompt control once per
source under greedy decoding, so the null has no variance, yet 4.7 subtracts
it from stochastic measurements. This script gives the null a distribution:
the same empty prompt is generated under sampled decoding, several seeds per
source, so the control's own variability can be reported.

The perturbation block is deleted in full; instruction, cell name, source
sentence and mean-global field are retained (same skeleton as the real runs).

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
PREAMBLE = (
    "Infer the transcriptional shifts in the single-cell sample, using Source: as a reference, "
    "upon perturbation of the given target gene under the defined conditions. You are given the "
    "mean global prediction in Mean Global prediction: and you need to predict the residual "
    "from that mean to the true final expression."
)
CORE8 = ["ATF3", "ATF4", "ATF5", "DDIT3", "DDIT4", "EIF4EBP1", "TRIB3", "XBP1"]
ONEC = ["MTHFD2", "PHGDH", "PSAT1", "PSPH", "SHMT2", "SLC7A11", "CTH"]


def load_json(p):
    return json.load(open(p, encoding="utf-8"))


def uniq(seq):
    seen, out = set(), []
    for x in seq:
        if x not in seen:
            seen.add(x); out.append(x)
    return out


def top_genes(v, genes, k=1000):
    return " ".join([genes[i] for i in np.argsort(v)[::-1] if v[i] > 0][:k])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", default="K562,A549")
    ap.add_argument("--seeds", default="0,1,2,3,4")
    ap.add_argument("--tokens", type=int, default=512)
    ap.add_argument("--out", default="panel_empty_multiseed.txt")
    args = ap.parse_args()
    seeds = [int(s) for s in args.seeds.split(",") if s.strip()]

    controls_all = load_json(os.path.join(MODEL_DIR, "controls_sample.json"))
    keymap = {"K562": "k562", "A549": "tahoe"}
    kg = load_json(os.path.join(MODEL_DIR, "kg_sentences.json"))

    tok = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_DIR, device_map="auto", dtype=torch.bfloat16,
        trust_remote_code=True, use_kernels=False, attn_implementation="sdpa").eval()
    eot = tok.convert_tokens_to_ids("<turn|>")

    with open(args.out, "w", encoding="utf-8") as fout:
        for cell in [c.strip() for c in args.cells.split(",") if c.strip()]:
            ds = keymap.get(cell, cell.lower())
            payload = controls_all[ds]
            genes = [g.upper() for g in payload["genes"]]
            ctrl = np.array(payload["cells"][0]["expression"], dtype=np.float32)
            dec_dir = os.path.join(MODEL_DIR, "decoders", ds)
            md = {k.upper(): float(v) for k, v in
                  load_json(os.path.join(dec_dir, "mean_delta_global.json")).items()}
            baseline = np.maximum(0.0, ctrl + np.array([md.get(g, 0.0) for g in genes], np.float32))
            gidx = {g: i for i, g in enumerate(genes)}
            src, mg = top_genes(ctrl, genes), top_genes(baseline, genes)
            # 空提示词：保留骨架，删除扰动块
            prompt = (PREAMBLE + "\n\nCell name: " + cell.upper() +
                      "\n\nSource: " + src + "\n\nMean Global prediction: " + mg + "\nTarget: ")
            for seed in seeds:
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
                onec = [g for g in ONEC if g in up]
                fout.write("### %s_empty [seed=%d]\nUP: %s\nDOWN: %s\n\n"
                           % (cell, seed, " ".join(up), " ".join(dn)))
                fout.flush()
                print("%-5s seed=%d  core_ISR=%d/8  one-carbon=%d/7  up=%d  %.1fs"
                      % (cell, seed, len(core), len(onec), len(up), time.time() - t0), flush=True)
    print("[saved]", args.out)


if __name__ == "__main__":
    raise SystemExit(main())
