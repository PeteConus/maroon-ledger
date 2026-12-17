"""Population refresh, 17 December 2026: old site dataset (March 2026 ERP release, 2025-26 derived)
against the rebuilt one (June 2026 ERP release). Writes out/erp_2026_update.csv.

Usage: python3 compare_erp_2026.py OLD_DATA_JS  (e.g. `git show 4407233:site/assets/data.js > old.js`)
"""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(p):
    t = Path(p).read_text(encoding="utf-8")
    return json.loads(t[t.index("{"):t.rstrip().rstrip(";").rindex("}") + 1])


old, new = load(sys.argv[1]), load(HERE.parent / "site" / "assets" / "data.js")
rows = []
for y in new["context"]:
    o, n = old["context"][y]["pop"], new["context"][y]["pop"]
    rows.append([y, o, n, n - o, round((n / o - 1) * 100, 3), round((o / n - 1) * 100, 3),
                 old["context"][y]["pop_basis"], new["context"][y]["pop_basis"]])
with open(HERE / "out" / "erp_2026_update.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["fy", "pop_old", "pop_new", "change", "change_pct", "per_person_effect_pct", "basis_old", "basis_new"])
    w.writerows(rows)
for r in rows:
    print(*r[:6])
