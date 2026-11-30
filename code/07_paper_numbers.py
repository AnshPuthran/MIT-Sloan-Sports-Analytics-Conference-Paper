"""07_paper_numbers.py: Table 1 (prevalence) and a key_numbers.json used by the paper text."""
import json
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(ROOT, "output", "tables")
U = pd.read_csv(os.path.join(ROOT, "data", "clean", "moves_unique.csv"))
R = pd.read_csv(os.path.join(ROOT, "data", "clean", "moves_rows.csv"))
raw = pd.read_excel(os.path.join(ROOT, "data", "raw", "MCO_Transfers_All.xlsx"), sheet_name="Transfers")
G = {"City Football Group": "CFG", "Red Bull GmbH": "Red Bull", "BlueCo": "BlueCo"}

core_kinds = ["Loan", "Permanent", "Permanent (undisclosed)", "Free"]
C = U[U["kind"].isin(core_kinds)].copy()
C["k"] = C["kind"].replace({"Permanent (undisclosed)": "Permanent"})
t = []
for g, name in G.items():
    s = C[C.mco == g]
    row = {"group": name, "clubs": int(R[R.mco == g].club.nunique()), "club_side_rows": int((raw.MCO == g).sum()),
           "unique_moves": int((U.mco == g).sum()), "core_moves (loan/perm/free)": len(s)}
    for k in ["Loan", "Permanent", "Free"]:
        row[f"{k}_sister"] = int(s[(s.k == k)].internal.sum()); row[f"{k}_all"] = int((s.k == k).sum())
        row[f"{k}_sister_pct"] = round(100 * s[(s.k == k)].internal.mean(), 1)
    row["all_core_sister"] = int(s.internal.sum()); row["all_core_sister_pct"] = round(100 * s.internal.mean(), 1)
    t.append(row)
T = pd.DataFrame(t)
tot = {"group": "All", "clubs": int(R.club.nunique()), "club_side_rows": len(raw), "unique_moves": len(U), "core_moves (loan/perm/free)": len(C)}
for k in ["Loan", "Permanent", "Free"]:
    tot[f"{k}_sister"] = int(C[C.k == k].internal.sum()); tot[f"{k}_all"] = int((C.k == k).sum())
    tot[f"{k}_sister_pct"] = round(100 * C[C.k == k].internal.mean(), 1)
tot["all_core_sister"] = int(C.internal.sum()); tot["all_core_sister_pct"] = round(100 * C.internal.mean(), 1)
T = pd.concat([T, pd.DataFrame([tot])], ignore_index=True)
T.to_csv(os.path.join(TAB, "table1_prevalence.csv"), index=False)
print(T.T.to_string())

kn = {"raw_rows": len(raw), "future_rows_dropped": int((raw["Season Start Year"] > 2026).sum()),
      "rows_after_drop": len(R), "unique_moves": len(U),
      "fee_missing_share_rows": round(float(R.fee_m.isna().mean()), 3),
      "seasons_covered": [int(R.start.min()), int(R.start.max())],
      "clubs": int(R.club.nunique()),
      "sister_unique_moves_strict": int(U.internal.sum()),
      "farm_or_academy_flagged_rows": int(R.farm_or_academy.sum())}
json.dump(kn, open(os.path.join(ROOT, "output", "key_numbers.json"), "w"), indent=2)
print(kn)
