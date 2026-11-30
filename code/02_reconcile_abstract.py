"""02_reconcile_abstract.py: compare the abstract's internal-move shares with the data.

Abstract: CFG 2.9%, Red Bull 2.8%, BlueCo 5.4% of "all moves".
Writes output/abstract_reconciliation.csv.  Run after 01_clean.py.
"""
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = pd.read_csv(os.path.join(ROOT, "data", "clean", "moves_rows.csv"))
uniq = pd.read_csv(os.path.join(ROOT, "data", "clean", "moves_unique.csv"))
ABSTRACT = {"City Football Group": 2.9, "Red Bull GmbH": 2.8, "BlueCo": 5.4}

# The abstract's denominator of 12,182 includes the placeholder future rows.
raw = pd.read_excel(os.path.join(ROOT, "data", "raw", "MCO_Transfers_All.xlsx"), sheet_name="Transfers")

def share(df, mask=None, excl=()):
    out = {}
    for g, s in df.groupby("mco"):
        s = s[~s["kind"].isin(excl)]
        out[g] = round(100 * s["internal"].mean(), 1)
    return out

variants = {
    "A. club-side rows, all kinds (double counts each internal move)": share(rows),
    "B. unique moves, all kinds": share(uniq),
    "C. unique moves, excl. loan returns": share(uniq, excl=("Loan return",)),
    "D. unique moves, excl. loan returns + youth promotions": share(uniq, excl=("Loan return", "Youth promotion")),
    "E. unique moves, only Loan/Permanent/Free": share(uniq[uniq["kind"].isin(["Loan", "Permanent", "Permanent (undisclosed)", "Free"])]),
}
tab = pd.DataFrame(variants).T
tab.loc["ABSTRACT (as submitted)"] = pd.Series(ABSTRACT)
print(tab.to_string())
os.makedirs(os.path.join(ROOT, "output"), exist_ok=True)
tab.to_csv(os.path.join(ROOT, "output", "abstract_reconciliation.csv"))

print("\nUnique internal moves by group and kind:")
print(uniq[uniq["internal"]].groupby(["mco", "kind"]).size().unstack(fill_value=0).to_string())
