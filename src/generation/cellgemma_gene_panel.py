"""CellGemma genetic-perturbation panel (CRISPRi / CRISPRa), official Table M.3 format.

Runs one gene-perturbation panel on one cell line and writes the Table M.3 layout: a row
per target with its up- and down-regulated gene counts and the full lists when asked.

Author: Sitao Yang
Affiliation: School of Pharmaceutical Sciences, Dali University, and Dali Bai Autonomous
             Prefecture People's Hospital, Yunnan, China
Contact: yangsitaoasprin@swu.edu.cn / yangsitaoasprin@126.com
Licence: MIT for this code; the dumps and docs are CC BY 4.0 (see LICENSE and LICENSE-DATA)
Deposit: https://github.com/yangsitaoasprin/cellgemma-lactylation-audit
"""
from __future__ import annotations
import argparse, csv, json, os, sys, time
from datetime import datetime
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
 "EP300": "The EP300 gene encodes p300, a lysine acetyltransferase that also catalyzes histone and "
          "non-histone lysine lactylation using lactyl-CoA, regulating transcription, chromatin "
          "remodeling and cell proliferation.",
 "KAT2A": "The KAT2A gene encodes GCN5, a lysine acetyltransferase that in complex with ACSS2 "
          "catalyzes histone H3 lysine lactylation, linking nuclear lactyl-CoA supply to gene expression.",
 "HDAC3": "The HDAC3 gene encodes histone deacetylase 3, a class I deacetylase that removes acetyl "
          "and lactyl groups from lysine residues and serves as a delactylase in the nucleus.",
 "CREBBP": "The CREBBP gene encodes CBP, a lysine acetyltransferase with lactyltransferase activity "
           "that modifies histone and non-histone proteins.",
 "SIRT1": "The SIRT1 gene encodes sirtuin 1, an NAD-dependent deacetylase that also removes lactyl "
          "groups from lysine residues.",
 "KAT5": "The KAT5 gene encodes TIP60, a lysine acetyltransferase that lactylates NBS1 and "
         "participates in DNA damage response.",
}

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
    ap = argparse.ArgumentParser(description="CellGemma CRISPRi/a gene-perturbation panel")
    ap.add_argument("--cell", required=True)
    ap.add_argument("--genes", required=True, help="comma list, e.g. AARS1,EP300")
    ap.add_argument("--mode", choices=["inhibition", "activation"], default="inhibition",
                    help="CRISPRi=inhibition, CRISPRa=activation (default inhibition)")
    ap.add_argument("--tokens", type=int, default=512)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--cell-index", type=int, default=0)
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
    kg = load_json(os.path.join(MODEL_DIR, "kg_sentences.json"))
    genes_req = [g.strip().upper() for g in args.genes.split(",") if g.strip()]

    tok = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_DIR, device_map="auto", dtype=torch.bfloat16,
        trust_remote_code=True, use_kernels=False, attn_implementation="sdpa").eval()
    torch.manual_seed(args.seed)
    print("[init] ds=%s cell=%s genes=%s mode=%s vram=%.1fGB" %
          (ds, args.cell.upper(), ",".join(genes_req), args.mode,
           torch.cuda.memory_allocated() / 1e9), flush=True)

    payload = controls_all[ds]
    genes = [g.upper() for g in payload["genes"]]
    cell = payload["cells"][args.cell_index]
    ctrl = np.array(cell["expression"], dtype=np.float32)
    md = {k.upper(): float(v) for k, v in load_json(os.path.join(dec_dir, "mean_delta_global.json")).items()}
    baseline = np.maximum(0.0, ctrl + np.array([md.get(g, 0.0) for g in genes], dtype=np.float32))
    gidx = {g: i for i, g in enumerate(genes)}
    src, mg = top_genes(ctrl, genes), top_genes(baseline, genes)
    eot = tok.convert_tokens_to_ids("<turn|>")
    out = args.out or "./gene_panel_%s_%s.csv" % (args.cell.upper(), datetime.now().strftime("%Y%m%d_%H%M%S"))
    rows = []
    for g in genes_req:
        if g not in kg:
            print("WARN gene %s not in kg, skipped" % g, file=sys.stderr)
            continue
        ppi = kg[g]
        lines = [l for l in ppi.splitlines() if l.strip()][:24]
        if not lines:
            print("WARN gene %s has empty PPI, skipped" % g, file=sys.stderr)
            continue
        label = "Gene inhibition" if args.mode == "inhibition" else "Gene activation"
        desc = GENE_DESC.get(g, "The %s gene encodes a protein target of genetic perturbation." % g)
        pert = (label + ": " + g + "\n" + "\n".join(lines) + "\n\nGene description: " + desc +
                "\n\nCell name: " + args.cell.upper())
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
        up_raw = [t[1:].upper() for t in toks if t.startswith("+") and t[1:].upper() in gidx]
        dn_raw = [t[1:].upper() for t in toks if t.startswith("-") and t[1:].upper() in gidx]
        up, dn = uniq(up_raw), uniq(dn_raw)
        row = {"gene": g, "mode": args.mode, "n_up": len(up), "n_down": len(dn),
               "sec": round(time.time() - t0, 1), "prompt_tokens": inputs["input_ids"].shape[1],
               "ppi_lines": len(lines), "top_up": ",".join(up[:8]), "top_down": ",".join(dn[:8])}
        rows.append(row)
        if args.dump_genes:
            dp = out.rsplit(".", 1)[0] + "_genes.txt"
            with open(dp, "a", encoding="utf-8") as f:
                f.write("### %s %s\nUP: %s\nDOWN: %s\n\n" % (g, args.mode, " ".join(up), " ".join(dn)))
        print("%-8s up=%-3d down=%-3d sec=%.1f" % (g, len(up), len(dn), row["sec"]), flush=True)
    cols = ["gene", "mode", "n_up", "n_down", "sec", "prompt_tokens", "ppi_lines", "top_up", "top_down"]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print("[done] %d genes -> %s" % (len(rows), os.path.abspath(out)), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
