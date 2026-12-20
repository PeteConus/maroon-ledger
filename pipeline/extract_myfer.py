"""Extract the 2026-27 Mid-Year Fiscal and Economic Review (MYFER), released 15 December 2026.

The MYFER restates the 2026-27 Budget column beside the revised 2026-27 estimate and
projections to 2029-30, so every table here yields two things:
  * the MYFER forecast for 2026-27 to 2029-30, and
  * the Budget column, used only to cross-check against Budget Paper 2.
Uniform Presentation Framework table columns:
  0 2025-26 Outcome | 1 2026-27 Budget | 2 2026-27 MYFER | 3 2027-28 | 4 2028-29 | 5 2029-30
"""
from parse_lib import all_text, rows, pick, text_between

PDF = "MYFER-2026-27.pdf"
YEARS = ["2026-27", "2027-28", "2028-29", "2029-30"]
COL = {"outcome_2025_26": 0, "budget_2026_27": 1, **{y: 2 + i for i, y in enumerate(YEARS)}}
_T = None


def T():
    global _T
    if _T is None:
        _T = all_text(PDF)
    return _T


def table(start, end):
    return rows(text_between(T(), start, end))


def _series(r, label, neg=False, **kw):
    """{2026-27..2029-30: MYFER value, 'budget_2026_27': ..., 'outcome_2025_26': ...}"""
    sign = -1 if neg else 1
    return {k: sign * pick(r, label, i, **kw) for k, i in COL.items()}


def operating():
    r = table("Table 5.1 General Government Sector Operating Statement", "Table 5.2")
    lab = {
        "rev_tax": "Taxation revenue", "rev_grants": "Grants revenue",
        "rev_sales": "Sales of goods and services", "rev_interest": "Interest income",
        "rev_dividends": "Dividend and income tax equivalent income", "rev_other": "Other revenue",
        "revenue": "Total Revenue from Transactions",
        "exp_employee": "Employee expenses", "exp_super_int": "Superannuation interest cost",
        "exp_super_other": "Other superannuation expenses", "exp_other_op": "Other operating expenses",
        "exp_depreciation": "Depreciation and amortisation", "exp_interest": "Other interest expenses",
        "exp_grants": "Grants expenses", "expenses": "Total Expenses from Transactions",
        "nob": "Equals Net Operating Balance", "pnfa": "Purchases of non-financial assets",
        "fiscal_balance": "Equals Fiscal Balance",
    }
    d = {k: _series(r, v) for k, v in lab.items()}
    d["exp_other_property"] = {k: 0.0 for k in COL}
    return d


def balance():
    g = table("Table 5.4 General Government Sector Balance Sheet", "Table 5.5")
    n = table("Table 5.6 Non-financial Public Sector Balance Sheet", "Table 5.7")
    return {
        "ggs_borrowing": _series(g, "Borrowing"), "ggs_net_debt": _series(g, "Net Debt"),
        "nfps_borrowing": _series(n, "Borrowing"), "nfps_net_debt": _series(n, "Net Debt"),
        "ggs_net_worth": _series(g, "Net Worth"),
    }


def cashflow():
    r = table("Table 5.7 General Government Sector Cash Flow Statement", "Table 5.8")
    rec = ["Taxes received", "Grants and subsidies received", "Sales of goods and services",
           "Interest receipts", "Dividends and income tax equivalents", "Other receipts"]
    pay = ["Payments for employees", "Payments for goods and services", "Grants and subsidies",
           "Interest paid", "Other payments"]
    return {
        "cash_receipts_items": {k: _series(r, k) for k in rec},
        "cash_payments_items": {k: _series(r, k, neg=True, startswith=(k != "Grants and subsidies")) for k in pay},
        "cash_receipts": _series(r, "Total Operating Receipts"),
        "cash_payments": _series(r, "Total Operating Payments", neg=True),
        "cash_net_operating": _series(r, "Net Cash Inflows from Operating Activities"),
        "cash_surplus": _series(r, "Surplus/(Deficit)"),
    }


def tax_royalties():
    """Table 6.1. Same column layout as the UPF tables."""
    r = table("Table 6.1 Taxation and royalty revenue1", "Notes:")
    items = [("payroll", "Payroll tax and mental health levy"), ("transfer_duty", "Transfer duty"),
             ("other_duties", "Other duties"), ("gambling", "Gambling taxes and levies"), ("land", "Land tax"),
             ("motor", "Motor vehicle registration"), ("other_tax", "Other taxes"),
             ("tax_total", "Total taxation revenue"), ("coal", "Coal"), ("petroleum", "Petroleum"),
             ("other_roy", "Other royalties"), ("roy_total", "Total royalties"), ("land_rents", "Land rents"),
             ("roy_land_total", "Total royalties and land rents")]
    return {k: _series(r, v, startswith=(k != "roy_total")) for k, v in items}


def key_aggregates():
    """Table 2.1, same column layout. Used for cross-checks only."""
    r = table("Table 2.1 Key fiscal aggregates1", "Notes:")
    return {"revenue": _series(r, "Revenue"), "expenses": _series(r, "Expenses"),
            "nob": _series(r, "Net operating balance"), "pnfa": _series(r, "PNFA"),
            "fiscal_balance": _series(r, "Fiscal balance"),
            "ggs_borrowing": _series(r, "Borrowing", occurrence=1), "ggs_net_debt": _series(r, "Net debt"),
            "nfps_borrowing": _series(r, "Borrowing", occurrence=2)}


def reconciliation():
    r = table("Table 2.2 Reconciliation of net operating balance, 2026-27 Budget to 2026-27 MYFER1", "Notes:")
    labels = [
        ("start", "2026-27 Budget net operating balance"),
        ("Taxation revisions", "Taxation revisions"),
        ("Royalty and land rent revisions", "Royalty and land rent revisions"),
        ("GST revisions", "GST revisions"),
        ("Federal Government funding revision", "Federal Government funding revision"),
        ("Expense measures", "Expense measures"),
        ("Other parameter adjustments", "Other parameter adjustments"),
        ("end", "2026-27 MYFER net operating balance"),
    ]
    return YEARS, [(k, [pick(r, lab, i) for i in range(4)]) for k, lab in labels]


if __name__ == "__main__":
    import json
    print(json.dumps({"op": operating(), "bs": balance(), "cf": cashflow()}, indent=1)[:4000])
    print(json.dumps(tax_royalties(), indent=1)[:2000])
    print(key_aggregates())
    print(reconciliation())
