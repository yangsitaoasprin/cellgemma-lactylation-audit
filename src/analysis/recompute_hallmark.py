"""Recompute the Hallmark enrichment counts for the empty-prompt controls.

The manuscript reports that an empty prompt yields 5 to 19 of 50 significant Hallmark pathways.
This script recomputes that quantity and shows how strongly it depends on the background used for
the hypergeometric test, which is the point of keeping it: the paper's background (19,831 genes,
the union across the released cell sentences) is not in this deposit, and the count falls anywhere
between 0 and 41 depending on which background is substituted.

    python recompute_hallmark.py [background_size]

Needs scipy and the Hallmark GMT (`h.all.v2024.1.Hs.symbols.gmt`, 50 sets). Obtain it from
MSigDB; it is not redistributed here.

Author: Sitao Yang
Affiliation: School of Pharmaceutical Sciences, Dali University, and Dali Bai Autonomous
             Prefecture People's Hospital, Yunnan, China
Contact: yangsitaoasprin@swu.edu.cn / yangsitaoasprin@126.com
Licence: MIT for this code; the dumps and docs are CC BY 4.0 (see LICENSE and LICENSE-DATA)
Deposit: https://github.com/yangsitaoasprin/cellgemma-lactylation-audit
"""
import os
import re
import sys

from scipy.stats import hypergeom

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(_HERE))          # src/analysis -> repository root
DUMPS = os.path.join(_ROOT, "data", "dumps") if os.path.isdir(os.path.join(_ROOT, "data", "dumps")) else _HERE
ARTIFACTS = os.path.join(_ROOT, "data", "artifacts")
LEDGER = os.path.join(_ROOT, "ledger") if os.path.isdir(os.path.join(_ROOT, "ledger")) else _HERE
BASE = _HERE

GMT = os.path.join(_ROOT, "_h.all.gmt")
DUMP_FILES = ("panel_empty_multiseed.txt", "panel_empty_all_sources.txt")


def hallmark():
    sets = {}
    for line in open(GMT, encoding="utf-8", errors="replace"):
        p = line.rstrip("\n").split("\t")
        if len(p) > 2:
            sets[p[0]] = set(p[2:])
    return sets


def blocks(fn):
    s = open(os.path.join(DUMPS, fn), encoding="utf-8", errors="replace").read()
    out = []
    for b in re.split(r"^### ", s, flags=re.M)[1:]:
        h, rest = b.split("\n", 1)
        up = re.search(r"^UP:\s*(.+)$", rest, flags=re.M)
        dn = re.search(r"^DOWN:\s*(.+)$", rest, flags=re.M)
        out.append((h.strip(), set(up.group(1).split()) if up else set(),
                    set(dn.group(1).split()) if dn else set()))
    return out


if not os.path.exists(GMT):
    raise SystemExit('Hallmark GMT not found. Download '
                     'h.all.v2023.2.Hs.symbols.gmt from MSigDB and save it as %s '
                     '(see DATA_SOURCES.md). Only this comparison needs the gene sets.' % GMT)

H = hallmark()
ctx = [b for f in DUMP_FILES for b in blocks(f)]
universe = set()
for _, up, dn in ctx:
    universe |= up | dn

M = int(sys.argv[1]) if len(sys.argv) > 1 else len(universe)
print("Hallmark sets %d | contexts %d | background M = %d" % (len(H), len(ctx), M))

for label, pick in (("UP only", lambda u, d: u), ("UP union DOWN", lambda u, d: u | d)):
    counts = []
    for _, up, dn in ctx:
        q = pick(up, dn) & universe
        n = 0
        for genes in H.values():
            g = genes & universe
            k = len(q & g)
            if k and hypergeom.sf(k - 1, M, len(g), len(q)) < 0.05:
                n += 1
        counts.append(n)
    print("  %-14s %d to %d of 50  (per context: %s)"
          % (label, min(counts), max(counts), counts))

print("\nThe manuscript prints 5 to 19 of 50 with M = 19,831, the union of genes across the")
print("released cell sentences. That list is not in this deposit, so the figure cannot be")
print("reproduced here; it moves with the background because the query lists are short.")
