"""Rebuild DUMPS_MANIFEST.json from the headers the dumps now carry.

The manifest is derived from the files themselves rather than from a table in this script, so a
reader can verify it independently: hash the bytes after the header and compare with the
`body_sha256` the header states.

Author: Sitao Yang
Affiliation: School of Pharmaceutical Sciences, Dali University, and Dali Bai Autonomous
             Prefecture People's Hospital, Yunnan, China
Contact: yangsitaoasprin@swu.edu.cn / yangsitaoasprin@126.com
Licence: MIT for this code; the dumps and docs are CC BY 4.0 (see LICENSE and LICENSE-DATA)
Deposit: https://github.com/yangsitaoasprin/cellgemma-lactylation-audit
"""
import hashlib, json, os, re

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(_HERE))          # src/analysis -> repository root
DUMPS = os.path.join(_ROOT, "data", "dumps") if os.path.isdir(os.path.join(_ROOT, "data", "dumps")) else _HERE
ARTIFACTS = os.path.join(_ROOT, "data", "artifacts")
LEDGER = os.path.join(_ROOT, "ledger") if os.path.isdir(os.path.join(_ROOT, "ledger")) else _HERE
BASE = _HERE

out = {}
for fn in sorted(os.listdir(DUMPS)):
    if not fn.endswith(".txt") or fn.startswith("_dump"):
        continue
    p = os.path.join(DUMPS, fn)
    raw = open(p, "rb").read()
    m = re.match(rb"((?:#[^\n]*\n)+)\n", raw)
    if not m:
        continue
    header = m.group(1).decode("utf-8")
    body = raw[m.end():]
    fields = dict(re.findall(r"^# ([a-z0-9_]+): (.+)$", header, flags=re.M))
    heads = [h.strip() for h in re.findall(r"^### (.+)$", body.decode("utf-8", "replace"), flags=re.M)]
    genes = set()
    for mm in re.finditer(r"^(?:UP|DOWN):\s*(.+)$", body.decode("utf-8", "replace"), flags=re.M):
        genes |= set(mm.group(1).split())
    out[fn] = dict(
        claim=fields.get("claim", ""), section=fields.get("section", ""),
        decoder=fields.get("decoder", ""), seeds=fields.get("seeds", ""),
        prior=fields.get("prior", ""), harness=fields.get("harness", ""),
        file_sha256=hashlib.sha256(raw).hexdigest(),
        body_sha256_in_header=fields.get("body_sha256", ""),
        body_sha256_actual=hashlib.sha256(body).hexdigest(),
        body_matches_header=(hashlib.sha256(body).hexdigest() == fields.get("body_sha256", "")),
        bytes=len(raw), blocks=len(heads), conditions=heads[:4], distinct_genes=len(genes))

json.dump(out, open(os.path.join(LEDGER, "DUMPS_MANIFEST.json"), "w", encoding="utf-8", newline=chr(10)),
          indent=1, ensure_ascii=False)
ok = sum(1 for v in out.values() if v["body_matches_header"])
print("dumps described: %d | body hash matches header: %d" % (len(out), ok))
print("%-32s %-8s %-8s %s" % ("file", "blocks", "body_ok", "claim"))
for fn, m in out.items():
    print("%-32s %-8d %-8s %s" % (fn, m["blocks"], "yes" if m["body_matches_header"] else "NO",
                                  m["claim"][:44]))
