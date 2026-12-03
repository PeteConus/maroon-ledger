"""2025-26: estimated actual (2026-27 Budget) against outcome (2025-26 Report on State Finances).

Run:  python3 compare_rsf_2025_26.py
Reads the RSF's own 'Est. Actual' and 'Outcome' columns (GGS and NFPS) and the 2026-27 Budget Paper 2
estimate, and checks the RSF's Est. Actual column against BP2 so the comparison is like-for-like.
Writes pipeline/out/rsf_2025-26_est_vs_outcome.csv. $ million.
"""
import csv
from pathlib import Path
import extract_rsf as R
import extract_bp2 as B
from parse_lib import page_text, rows, pick

Y = "2025-26"
OUT = Path(__file__).parent / "out" / "rsf_2025-26_est_vs_outcome.csv"
LINES = [  # (key, statement, RSF label, column index of Est. Actual, of Outcome)
    ("revenue", "Operating Statement", "Total Revenue from Transactions", 0, 1),
    ("expenses", "Operating Statement", "Total Expenses from Transactions", 0, 1),
    ("nob", "Operating Statement", "Net Operating Balance", 0, 1),
    ("pnfa", "Operating Statement", "Purchases of non-financial assets", 0, 1),
    ("fiscal_balance", "Operating Statement", "Fiscal Balance", 0, 1),
    ("ggs_borrowing", "Balance Sheet", "Borrowing", 0, 1),
    ("ggs_net_debt", "Balance Sheet", "Net Debt", 0, 1),
    ("ggs_net_worth", "Balance Sheet", "Net Worth", 0, 1),
    ("nfps_borrowing", "Balance Sheet", "Borrowing", 4, 5),
    ("nfps_net_debt", "Balance Sheet", "Net Debt", 4, 5),
    ("cash_surplus", "Cash Flow Statement", "Cash Surplus/(Deficit)", 0, 1),
]

B.FWD = B.ALL_FWD  # BP2 still carries the 2025-26 estimated actual column; read it for the comparison only
bp2 = {**B.operating(), **B.balance(), **B.cashflow()}
pages = {}
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["measure", "rsf_page", "rsf_est_actual", "rsf_outcome", "outcome_minus_est", "bp2_est_actual", "rsf_est_minus_bp2"])
    for k, st, lab, ie, io in LINES:
        p = pages.setdefault(st, R.sector_page(Y, st))
        r = rows(page_text(R.pdf(Y), p))
        e, o = pick(r, lab, ie), pick(r, lab, io)
        b = bp2[k][Y] if k in bp2 else ""
        w.writerow([k, p, e, o, o - e, b, (e - b) if b != "" else ""])
        print(f"{k:16} est {e:>10,.0f}  outcome {o:>10,.0f}  diff {o - e:>+9,.0f}  bp2 {b if b == '' else f'{b:,.0f}'}")
print("wrote", OUT)
