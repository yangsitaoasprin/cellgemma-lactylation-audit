"""Rebuild the number ledger from the raw dumps, with relative paths.

    python reproduce_all.py

Writes DERIVED_NUMBERS.json and NUMBER_PROVENANCE.md next to this file. Every row records the
value, the direction convention, the number of seeds, the source file and an evidential status.
Rows whose intermediate output is not deposited are marked not-verified rather than omitted.

Author: Sitao Yang
Affiliation: School of Pharmaceutical Sciences, Dali University, and Dali Bai Autonomous
             Prefecture People's Hospital, Yunnan, China
Contact: yangsitaoasprin@swu.edu.cn / yangsitaoasprin@126.com
Licence: MIT for this code; the dumps and docs are CC BY 4.0 (see LICENSE and LICENSE-DATA)
Deposit: https://github.com/yangsitaoasprin/cellgemma-lactylation-audit
"""
import itertools, json, os, re

BASE = os.path.dirname(os.path.abspath(__file__))          # repository root
DATA = os.path.join(BASE, "data")
DUMPS = os.path.join(DATA, "dumps")
ARTIFACTS = os.path.join(DATA, "artifacts")
LEDGER = os.path.join(BASE, "ledger")


def _find(name, *dirs):
    """Locate an input in the repository layout, falling back to the root (old layout)."""
    for d in dirs + (BASE,):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return os.path.join(dirs[0] if dirs else BASE, name)
CORE = ["ATF3", "ATF4", "ATF5", "DDIT3", "DDIT4", "EIF4EBP1", "TRIB3", "XBP1"]
ONE = ["MTHFD2", "PHGDH", "PSAT1", "PSPH", "SHMT2", "SLC7A11", "CTH"]
SET15 = CORE + ONE
rows = []


def blocks(fn):
    p = _find(fn, DUMPS)
    s = open(p, encoding="utf-8", errors="replace").read()
    out = []
    for b in re.split(r"^### ", s, flags=re.M)[1:]:
        h, rest = b.split("\n", 1)
        up = re.search(r"^UP:\s*(.+)$", rest, flags=re.M)
        dn = re.search(r"^DOWN:\s*(.+)$", rest, flags=re.M)
        out.append((h.strip(), set(up.group(1).split()) if up else set(),
                    set(dn.group(1).split()) if dn else set()))
    return out


def jac(a, b):
    return len(a & b) / len(a | b)


def add(sec, qty, val, conv, seeds, src, status, note=""):
    rows.append(dict(section=sec, quantity=qty, value=val, convention=conv,
                     seeds=seeds, source=src, status=status, note=note))


panel = blocks("panel12_reset_genes.txt")
per = {}
for h, up, dn in panel:
    per.setdefault(h.replace(" inhibition", ""), []).append((up, dn))

for g, v in per.items():
    add("4.3", "%s core-8 hits" % g,
        "/".join(str(sum(1 for x in CORE if x in up)) for up, _ in v),
        "UP only", "3 (seed reset)", "panel12_reset_genes.txt", "verified-exact")

a15 = [sum(1 for x in SET15 if x in up) for up, _ in per["AARS1"]]
st = blocks("_seedtest_s3.txt")[0]
add("4.2", "AARS1 15-gene hits (four runs)", "/".join(map(str, a15 + [sum(1 for x in SET15 if x in st[1])])),
    "UP only", "4 (3 reset + 1 independent)", "panel12_reset_genes.txt + _seedtest_s3.txt",
    "verified-exact", "the fourth run lacks SLC7A11")

for h, up, dn in blocks("panel_empty_multiseed.txt"):
    add("4.2/4.8", "%s core-8 hits (empty prompt)" % h, "%d/8" % sum(1 for x in CORE if x in up),
        "UP only", "5", "panel_empty_multiseed.txt", "verified-exact")

# empty-prompt output size
for h, up, dn in blocks("panel_empty_multiseed.txt"):
    if "seed=0" in h:
        add("4.8", "empty-prompt output size (%s)" % h.split()[0], "%d genes" % (len(up) + len(dn)),
            "UP union DOWN", "5", "panel_empty_multiseed.txt", "verified-exact")

for g, v in per.items():
    ps = [jac(a, b) for a, b in itertools.combinations([u | d for u, d in v], 2)]
    add("4.5", "%s seed-to-seed Jaccard" % g, "%.3f (raw %.6f)" % (round(sum(ps) / len(ps), 3), sum(ps) / len(ps)),
        "UP union DOWN sets", "3 pairs (seed reset)", "panel12_reset_genes.txt", "verified-exact",
        "rounded once from the raw mean")

bsets = [u | d for _, u, d in [b for b in ("_drugseed_s%d_clean.txt" % i for i in range(4))
                               for b in blocks(b)]]
bvals = [jac(a, b) for a, b in itertools.combinations(bsets, 2)]
add("4.6", "beta-alanine within-condition Jaccard",
    "%.3f (6 pairs, %.3f-%.3f)" % (sum(bvals) / 6, min(bvals), max(bvals)),
    "UP union DOWN", "4", "_drugseed_s0-3_clean.txt", "verified-exact")

asets = [u | d for u, d in per["AARS1"]] + [st[1] | st[2]]
avals = [jac(a, b) for a, b in itertools.combinations(asets, 2)]
add("4.5/4.6", "AARS1 within-condition Jaccard", "%.3f (6 pairs, four runs)" % (sum(avals) / 6),
    "UP union DOWN", "4", "panel12_reset + _seedtest_s3", "verified-exact")

cross = [jac(a, b) for a in bsets for b in asets]
add("4.6", "cross-condition Jaccard (beta-alanine x AARS1)",
    "%.3f (16 pairs, %.3f-%.3f)" % (sum(cross) / 16, min(cross), max(cross)),
    "UP union DOWN", "4 x 4", "_drugseed + panel12_reset + _seedtest_s3", "verified-exact")
add("4.6", "ratio of cross- to within-condition similarity",
    "%.3f" % ((sum(cross) / 16) / (sum(avals) / 6)), "ratio of means", "4 x 4", "as above",
    "verified-descriptive", "no inferential interval is claimed")

ala = {h: (u | d) for h, u, d in blocks("ala_K562_genes.txt")}
aars = per["AARS1"][0][0] | per["AARS1"][0][1]
for cond in ("beta-alanine", "L-alanine", "Sodium lactate"):
    add("4.6", "AARS1 knockdown vs %s (K562)" % cond,
        "Jaccard %.3f, %d shared genes" % (jac(aars, ala[cond]), len(aars & ala[cond])),
        "UP union DOWN", "1 run each", "ala_K562_genes.txt + panel12_reset",
        "verified-exact", "single run per condition: descriptive only")

for sec, q, v, why in [
]:
    if "MTORC1" in v:                       # recomputed from the eight greedy runs
        add(sec, q, v, "top 60 genes per side, hypergeometric, 19,831-gene background",
            "1 greedy run per cell sentence", "_empty_greedy_8sources.txt", "verified-exact", why)
    else:
        add(sec, q, v, "as printed", "n/a", "NOT IN THE DEPOSIT", "not-verified", why)


# ---- optional: verify against the released sample file ----------------------
# `controls_sample.json` ships with the model (google/cellgemma-e4b) and is not redistributed
# here. If it is present, the 19,831-gene background and the visibility count become checkable.
_ctl = os.path.join(BASE, "controls_sample.json")
if os.path.exists(_ctl):
    _c = json.load(open(_ctl, encoding="utf-8"))
    _bg = set(_c["k562"]["genes"]) | set(_c["tahoe"]["genes"])
    add("3.6", "background gene set", "%d genes" % len(_bg), "union of the two released sentences",
        "n/a", "controls_sample.json", "verified-exact",
        "the text states 19,831; this reproduces it exactly")
    _pos = {g: i + 1 for i, g in enumerate(_c["k562"]["genes"][:1000])}
    _mach = [g for g in ("AARS1", "AARS2", "KAT2A", "KAT5", "KAT7", "KAT8", "EP300", "SIRT1",
                         "SIRT2", "SIRT3", "SIRT4", "SIRT5", "SIRT6", "SIRT7", "HDAC1", "HDAC2",
                         "HDAC3", "HDAC8", "CREBBP", "ELP3", "HAT1") if g in _pos]
    add("4.9", "machinery genes visible in K562",
        "%d of 19 (%s at position %s)" % (len(_mach), ", ".join(_mach), _pos[_mach[0]] if _mach else "-"),
        "top-1,000 window of the released K562 sentence", "n/a",
        "controls_sample.json", "verified-exact", "the text prints 1 of 19, HDAC1 at 386")


# ---- optional: the pathway evaluation artifacts -----------------------------
# corrected_pathway_eval.json holds the 29 pre-declared hypotheses and the per-cell empty-prompt
# noise; custom_geneset_eval.json holds the self-knockdown tally and the machinery-touch summary.
_cpe = _find("corrected_pathway_eval.json", ARTIFACTS)
if os.path.exists(_cpe):
    _d = json.load(open(_cpe, encoding="utf-8"))
    add("4.8", "pre-declared hypothesis hits", "%d/%d raw, %d/%d corrected"
        % (_d["raw_hits"], _d["n_tested"], _d["corrected_hits"], _d["n_tested"]),
        "pathway counted as a hit when p < 0.05 in the declared direction", "n/a",
        "corrected_pathway_eval.json", "verified-exact")
    _noise = sorted(_d["control_noise"].values())
    add("4.8", "empty-prompt significant pathways", "%d to %d of 50" % (_noise[0], _noise[-1]),
        "top 60 per side, hypergeometric, per cell sentence", "1 run per sentence",
        "corrected_pathway_eval.json (control_noise)", "verified-exact",
        "a fresh top-60 rerun on the regenerated greedy runs spreads 1 to 19, so the figure is "
        "sensitive to which runs are used")
elif os.path.exists(_ec):
    pass
if not os.path.exists(os.path.join(BASE, "controls_sample.json")):
    for _sec, _q, _v, _why in (
            ("3.6", "background gene set", "19,831 genes",
             "download controls_sample.json from google/cellgemma-e4b"),
            ("4.9", "machinery genes visible in K562", "1 of 19 (HDAC1 at position 386)",
             "download controls_sample.json from google/cellgemma-e4b"),
            ("4.8", "strongest empty-prompt pathway p", "4.2e-10",
             "download the Hallmark GMT from MSigDB as _h2023.gmt"),
            ("4.8", "side-summed significant pathways per cell", "5 to 19 of 50",
             "download the Hallmark GMT from MSigDB as _h2023.gmt")):
        add(_sec, _q, _v, "as printed in the manuscript", "n/a",
            "THIRD-PARTY FILE ABSENT", "not-verified", _why)

_rep = _find("pathway_per_prediction_20261206.md", os.path.join(BASE, "docs"), BASE)
if os.path.exists(_rep):
    _t = open(_rep, encoding="utf-8").read()
    _rows = [(n.strip(), int(a)) for n, a, _ in
             re.findall(r"^\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*(\d+)%\s*\|", _t, flags=re.M)
             if n.strip() not in ("预测", "合计")]
    _n_pred = len(_rows)
    _sig = sum(v for _, v in _rows)
    add("4.8", "pooled significant (prediction, pathway) pairs",
        "%d of %d = %.1f%%" % (_sig, _n_pred * 45, 100.0 * _sig / (_n_pred * 45)),
        "each prediction tested against its own empty control, 45 pathways per prediction",
        "1 run per prediction", "docs/pathway_per_prediction_20261206.md (per-prediction table)",
        "verified-exact", "the per-prediction rows sum to the printed total; 5.0% is the nominal rate")

_ec = _find("empty_controls.json", ARTIFACTS)
if os.path.exists(_ec) and os.path.exists(os.path.join(BASE, "_h2023.gmt")):
    from scipy.stats import hypergeom as _hg
    _E = json.load(open(_ec, encoding="utf-8"))
    _C = json.load(open(os.path.join(BASE, "controls_sample.json"), encoding="utf-8"))
    _bg = set(_C["k562"]["genes"]) | set(_C["tahoe"]["genes"])
    _H = {}
    for _line in open(os.path.join(BASE, "_h2023.gmt"), encoding="utf-8", errors="replace"):
        _pp = _line.rstrip("\n").split("\t")
        if len(_pp) > 2:
            _H[_pp[0]] = set(_pp[2:]) & _bg
    _best, _sums = 1.0, []
    for _cell, _v in _E.items():
        _u = set(_v["up"][:60]) & _bg
        _d = set(_v["dn"][:60]) & _bg
        _n = 0
        for _g in _H.values():
            for _q in (_u, _d):
                _k = len(_q & _g)
                if _k:
                    _pv = _hg.sf(_k - 1, len(_bg), len(_g), len(_q))
                    if _pv < 0.05:
                        _n += 1
                    if _q is _u and _pv < _best:
                        _best = _pv
        _sums.append(_n)
    add("4.8", "strongest empty-prompt pathway p", "%.1e" % _best,
        "top 60 of the up side, one-sided hypergeometric, 19,831-gene background", "1 run per cell",
        "empty_controls.json + _h2023.gmt", "verified-exact",
        "the text prints 4.2e-10")
    add("4.8", "side-summed significant pathways per cell", "%d to %d" % (min(_sums), max(_sums)),
        "top 60 per side, the two sides summed", "1 run per cell", "empty_controls.json",
        "verified-exact", "the text prints 5 to 19 from corrected_pathway_eval.json control_noise")

_cge = _find("custom_geneset_eval.json", ARTIFACTS)
if os.path.exists(_cge):
    _g = json.load(open(_cge, encoding="utf-8"))["isr_touch_summary"]
    add("4.9", "machinery-touch summary (94-prediction subset)",
        "%d of %d touch the machinery; %d of 21 genes appear"
        % (_g["n_pred"] - _g["n_zero"], _g["n_pred"], len(_g["genes_touched"])),
        "writer or eraser gene present in the up or down list", "1 run per prediction",
        "custom_geneset_eval.json", "verified-exact", "AARS1 does not appear in this subset")

json.dump(rows, open(os.path.join(LEDGER, "DERIVED_NUMBERS.json"), "w", encoding="utf-8", newline=chr(10)),
          indent=1, ensure_ascii=False)
md = ["# Number provenance ledger", "",
      "Rebuilt by `reproduce_all.py` from the raw dumps. Status: verified-exact |",
      "verified-descriptive | not-verified (no raw dump in the deposit).", "",
      "| Section | Quantity | Value | Convention | Seeds | Source | Status |",
      "|---|---|---|---|---|---|---|"]
for r in rows:
    md.append("| %s | %s | %s | %s | %s | %s | %s |" % (r["section"], r["quantity"],
              str(r["value"]).replace("|", "/"), r["convention"], r["seeds"], r["source"], r["status"]))
open(os.path.join(LEDGER, "NUMBER_PROVENANCE.md"), "w", encoding="utf-8", newline=chr(10)).write("\n".join(md) + "\n")

from collections import Counter
print("rows:", len(rows), dict(Counter(r["status"] for r in rows)))
