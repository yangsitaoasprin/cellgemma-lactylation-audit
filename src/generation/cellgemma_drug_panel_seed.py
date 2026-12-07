"""CellGemma 分子扰动面板（可指定随机种子）——与原论文 2.2 节格式一致。

基线构造与 cellgemma_gene_panel.py 完全相同：
    ctrl     = controls_sample[dataset].cells[0].expression
    baseline = max(0, ctrl + mean_delta_global)
    Source:                 = top_genes(ctrl)        （1000 个）
    Mean Global prediction: = top_genes(baseline)    （1000 个）
即 Δ̄_global 条件。

用途：为 β-丙氨酸等分子建立「同一提示词换随机种子」的重复基线，
以判断跨扰动的 Jaccard（如 0.555）是否高于同条件重复水平。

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
    "Infer the transcriptional shifts in the single-cell sample, using 'Source:' as a reference, "
    "upon treatment with the given perturbation under the defined conditions. You are given the "
    "mean global prediction in 'Mean Global prediction:' and you need to predict the residual "
    "from that mean to the true final expression."
)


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cell", required=True)
    ap.add_argument("--drug", required=True)
    ap.add_argument("--smiles", required=True)
    ap.add_argument("--conc", default="1.0 uM")
    ap.add_argument("--tokens", type=int, default=512)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--cell-index", type=int, default=0)
    ap.add_argument("--prior", choices=["global", "zero"], default="global",
                    help="global=Δ̄_global 基线（官方）；zero=Δ̄=0，即 Mean Global 字段填 Source 本身")
    ap.add_argument("--dump-genes", action="store_true")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    controls_all = load_json(os.path.join(MODEL_DIR, "controls_sample.json"))
    ds = None
    for k, v in controls_all.items():
        if str(v.get("cell_line", "")).upper() == args.cell.strip().upper():
            ds = k
            break
    if ds is None:
        print("ERROR cell line", args.cell, file=sys.stderr)
        return 2

    dec_dir = os.path.join(MODEL_DIR, "decoders", ds)
    payload = controls_all[ds]
    genes = [g.upper() for g in payload["genes"]]
    cell = payload["cells"][args.cell_index]
    ctrl = np.array(cell["expression"], dtype=np.float32)
    md = {k.upper(): float(v) for k, v in
          load_json(os.path.join(dec_dir, "mean_delta_global.json")).items()}
    baseline = np.maximum(0.0, ctrl + np.array([md.get(g, 0.0) for g in genes], dtype=np.float32))
    gidx = {g: i for i, g in enumerate(genes)}
    src, mg = top_genes(ctrl, genes), top_genes(baseline, genes)
    if args.prior == "zero":
        mg = src          # Δ̄ = 0 变体：先验字段与 Source 相同

    tok = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_DIR, device_map="auto", dtype=torch.bfloat16,
        trust_remote_code=True, use_kernels=False, attn_implementation="sdpa").eval()
    torch.manual_seed(args.seed)
    eot = tok.convert_tokens_to_ids("<turn|>")

    pert = ("Drug name: %s\nDrug SMILES: %s\nConcentration: %s"
            % (args.drug, args.smiles, args.conc))
    prompt = (PREAMBLE + "\n\n" + pert + "\n\nSource: " + src +
              "\n\nMean Global prediction: " + mg + "\nTarget: ")
    inputs = tok("<bos><|turn>user\n" + prompt + "<turn|>\n<|turn>model\n",
                 return_tensors="pt", add_special_tokens=False).to(model.device)
    t0 = time.time()
    with torch.no_grad():
        gen = model.generate(**inputs, max_new_tokens=args.tokens, do_sample=True,
                             temperature=0.7, pad_token_id=tok.pad_token_id,
                             eos_token_id=[tok.eos_token_id, eot])
    text = tok.decode(gen[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    toks = text.split()
    up = uniq([t[1:].upper() for t in toks if t.startswith("+") and t[1:].upper() in gidx])
    dn = uniq([t[1:].upper() for t in toks if t.startswith("-") and t[1:].upper() in gidx])

    if args.dump_genes:
        print("### %s" % args.drug)
        print("UP: " + " ".join(up))
        print("DOWN: " + " ".join(dn))
        print("")
    print("[%s seed=%d] up=%d down=%d %.1fs"
          % (args.drug, args.seed, len(up), len(dn), time.time() - t0), file=sys.stderr)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump({"cell": args.cell, "dataset": ds, "drug": args.drug,
                       "smiles": args.smiles, "conc": args.conc, "seed": args.seed,
                       "tokens": args.tokens, "n_up": len(up), "n_down": len(dn),
                       "up": up, "down": dn}, f, ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
