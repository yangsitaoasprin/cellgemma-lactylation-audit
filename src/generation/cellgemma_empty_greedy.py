"""Empty-prompt control, one greedy run per data source — the runs that produced the
"5 to 19 of 50" pathway figure in Section 4.8 and were never dumped.

Prompt skeleton, sentence construction and gene parsing are copied from
cellgemma_slot_and_empty_all.py and cellgemma_empty_multiseed.py; the only change is the decoder
(do_sample=False, num_beams=1) as Section 3.6 of the manuscript states.

    python cellgemma_empty_greedy.py --tokens 512 --out _empty_greedy_8sources.txt

Author: Sitao Yang
Affiliation: School of Pharmaceutical Sciences, Dali University, and Dali Bai Autonomous
             Prefecture People's Hospital, Yunnan, China
Contact: yangsitaoasprin@swu.edu.cn / yangsitaoasprin@126.com
Licence: MIT for this code; the dumps and docs are CC BY 4.0 (see LICENSE and LICENSE-DATA)
Deposit: https://github.com/yangsitaoasprin/cellgemma-lactylation-audit
"""
import argparse, json, os, time

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_DIR = os.environ.get("CELLGEMMA_DIR", "/home/yang/models/cellgemma-e4b")
_LOCAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources")
SRC_DIR = os.environ.get("CELLGEMMA_SRC", _LOCAL if os.path.isdir(_LOCAL)
                        else "/mnt/d/pmodel/hybridkla_kla/sources")
PREAMBLE = (
    "Infer the transcriptional shifts in the single-cell sample, using Source: as a reference, "
    "upon perturbation of the given target gene under the defined conditions. You are given the "
    "mean global prediction in Mean Global prediction: and you need to predict the residual "
    "from that mean to the true final expression."
)
LABEL = {"B_CPAP": "B-CPAP", "IHH_4": "IHH-4", "TPC_1": "TPC-1", "FTC_133": "FTC-133",
         "GSM4202149": "glioma", "GSM8283890_KLAvisible": "islet"}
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


def score(text, gidx):
    toks = text.split()
    up = uniq([t[1:].upper() for t in toks if t.startswith("+") and t[1:].upper() in gidx])
    dn = uniq([t[1:].upper() for t in toks if t.startswith("-") and t[1:].upper() in gidx])
    return up, dn, [g for g in CORE8 if g in up], [g for g in ONEC if g in up]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tokens", type=int, default=512)
    ap.add_argument("--out", default="_empty_greedy_8sources.txt")
    a = ap.parse_args()

    tok = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_DIR, device_map="auto", dtype=torch.bfloat16, trust_remote_code=True,
        use_kernels=False, attn_implementation="sdpa").eval()

    controls = load_json(os.path.join(MODEL_DIR, "controls_sample.json"))
    keymap = {"K562": "k562", "A549": "tahoe"}

    prompts = []
    for cell in ("K562", "A549"):
        ds = keymap[cell]
        pay = controls[ds]
        genes = [g.upper() for g in pay["genes"]]
        ctrl = np.array(pay["cells"][0]["expression"], dtype=np.float32)
        md = {k.upper(): float(v) for k, v in
              load_json(os.path.join(MODEL_DIR, "decoders", ds, "mean_delta_global.json")).items()}
        base = np.maximum(0.0, ctrl + np.array([md.get(g, 0.0) for g in genes], np.float32))
        src, mg = top_genes(ctrl, genes), top_genes(base, genes)
        gidx = {g: i for i, g in enumerate(genes)}
        prompts.append((cell, PREAMBLE + "\n\nCell name: " + cell.upper() +
                        "\n\nSource: " + src + "\n\nMean Global prediction: " + mg + "\nTarget: ",
                        gidx))

    for key, label in LABEL.items():
        p = os.path.join(SRC_DIR, key + "_source.json")
        if not os.path.exists(p):
            print("skip", key, flush=True); continue
        d = load_json(p)
        sent = d.get("source_sentence", "")
        genes = [g.upper() for g in d.get("source_genes", [])]
        gidx = {g: i for i, g in enumerate(genes)}
        prompts.append((label, PREAMBLE + "\n\nCell name: " + label.upper() +
                        "\n\nSource: " + sent + "\n\nMean Global prediction: " + sent + "\nTarget: ",
                        gidx))

    with open(a.out, "w", encoding="utf-8") as fout:
        for label, prompt, gidx in prompts:
            t0 = time.time()
            inputs = tok("<bos><|turn>user\n" + prompt + "<turn|>\n<|turn>model\n",
                         return_tensors="pt", add_special_tokens=False).to(model.device)
            with torch.no_grad():
                gen = model.generate(**inputs, max_new_tokens=a.tokens, do_sample=False,
                                     num_beams=1, pad_token_id=tok.pad_token_id,
                                     eos_token_id=[tok.eos_token_id,
                                                   tok.convert_tokens_to_ids("<turn|>")])
            txt = tok.decode(gen[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
            up, dn, core, onec = score(txt, gidx)
            fout.write("### %s_empty_greedy\nUP: %s\nDOWN: %s\n\n" % (label, " ".join(up), " ".join(dn)))
            fout.flush()
            print("%-9s core_ISR=%d/8 one-carbon=%d/7 up=%3d down=%3d %.1fs"
                  % (label, len(core), len(onec), len(up), len(dn), time.time() - t0), flush=True)
    print("[saved]", a.out, flush=True)


if __name__ == "__main__":
    main()
