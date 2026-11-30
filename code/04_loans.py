"""04_loans.py: what happens to a player after a completed loan, by loan type?

A loan = Departure row of kind 'Loan' at a tracked club. It is COMPLETED if the
same player has a later 'Loan return' arrival row at that club.
Loan type: 'sister' (strict internal flag), 'outside', or 'farm' (academy/farm,
dropped from the main sample).
Next move = first row at that club for that player after the return row:
  stay      : no departure in the return season (or ever)
  sold      : Permanent / Permanent (undisclosed) departure in the return season
  released  : Free / Released departure in the return season
  loan_again: Loan departure in the return season
Returns in the current season (2026) are dropped: the winter window is unplayed.

Association, not causation: internal loans may go to better-fitting players.
Output: data/clean/loans.csv, output/tables/loans_*.csv, output/loans_summary.txt
"""
import os
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("MCO_DATA", "clean"); OUT = "output" if DATA == "clean" else "output_" + DATA
os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
TAB = os.path.join(ROOT, OUT, "tables"); os.makedirs(TAB, exist_ok=True)
lines = []
def say(x=""):
    print(x); lines.append(str(x))

R = pd.read_csv(os.path.join(ROOT, "data", DATA, "moves_rows.csv"))
R = R.sort_values(["pid", "club_id", "start"], kind="stable")
ACQ_ROUTE = {"Youth promotion": "academy", "Permanent": "bought_fee", "Permanent (undisclosed)": "bought_undisclosed",
             "Free": "free", "Loan": "loan_in", "Loan return": "loan_return_in"}
EXIT_SOLD = {"Permanent", "Permanent (undisclosed)"}
EXIT_REL = {"Free", "Other"}

recs = []
for (pid, cid), g in R.groupby(["pid", "club_id"], sort=False):
    loans = g[(g["dir"] == "Departure") & (g["kind"] == "Loan")]
    if loans.empty:
        continue
    rets = g[(g["dir"] == "Arrival") & (g["kind"] == "Loan return")]
    used = set()
    for li, l in loans.iterrows():
        same_dest = (rets["other_id"] == l["other_id"]) if pd.notna(l["other_id"]) else (rets["other"] == l["other"])
        cand = rets[(rets["start"] >= l["start"]) & (~rets.index.isin(used)) & same_dest]
        if cand.empty:
            continue
        r = cand.iloc[0]; used.add(r.name)
        # acquisition route: latest arrival at this club before the loan
        pre = g[(g["dir"] == "Arrival") & (g["start"] <= l["start"]) & (g.index != r.name) & (g["kind"] != "Loan return")]
        route = ACQ_ROUTE.get(pre.iloc[-1]["kind"], "other") if len(pre) else "unknown"
        acq_fee = pre.iloc[-1]["fee_m"] if len(pre) else np.nan
        after = g[(g["dir"] == "Departure") & (g["start"] >= r["start"]) & (g.index != l.name)]
        nxt = after.iloc[0] if len(after) else None
        out = "stay"
        if nxt is not None and nxt["start"] == r["start"]:
            out = ("sold" if nxt["kind"] in EXIT_SOLD else "released" if nxt["kind"] in EXIT_REL
                   else "loan_again" if nxt["kind"] == "Loan" else "stay")
        recs.append({"pid": pid, "player": l["player"], "club": l["club"], "mco": l["mco"],
                     "loan_start": l["start"], "return_start": r["start"], "dest": l["other"],
                     "loan_type": "farm" if l["farm_or_academy"] else ("sister" if l["internal"] else "outside"),
                     "loan_fee_m": l["fee_m"], "acq_route": route, "acq_fee_m": acq_fee, "outcome": out})
L = pd.DataFrame(recs)
L["group"] = L["mco"].map({"City Football Group": "CFG", "Red Bull GmbH": "RedBull", "BlueCo": "BlueCo"}).fillna(L["mco"])
say(f"completed loans found: {len(L)}")
L = L[L["return_start"] <= 2025].copy()
say(f"after dropping returns in 2026 (censored): {len(L)}")
say(L["loan_type"].value_counts().to_string())
M = L[L["loan_type"].isin(["sister", "outside"])].copy()
M["sister"] = (M["loan_type"] == "sister").astype(int)
M["log_acq_fee"] = np.log1p(M["acq_fee_m"].fillna(0))
M["fee_unknown"] = M["acq_fee_m"].isna().astype(int)
M["log_loan_fee"] = np.log1p(M["loan_fee_m"].fillna(0))
M["era"] = pd.cut(M["loan_start"], [1990, 2009, 2015, 2020, 2030], labels=["pre2010", "2010-15", "2016-20", "2021+"]).astype(str)
M["acq_route"] = M["acq_route"].replace({"loan_return_in": "other", "loan_in": "other", "unknown": "other"})
L.to_csv(os.path.join(ROOT, "data", DATA, "loans.csv"), index=False)
say(f"\nmain sample (sister vs outside): {len(M)}  sister={int(M.sister.sum())}")

# ---- unadjusted shares ----
sh = M.groupby(["loan_type", "outcome"]).size().unstack(fill_value=0)
shp = (sh.T / sh.sum(axis=1)).T.round(3)
say("\nCounts:"); say(sh.to_string()); say("\nShares:"); say(shp.to_string())
sh.to_csv(os.path.join(TAB, "loans_outcome_counts.csv")); shp.to_csv(os.path.join(TAB, "loans_outcome_shares.csv"))
rows = []
for oc in ["stay", "sold", "released", "loan_again"]:
    t = pd.crosstab(M["sister"], M["outcome"] == oc).reindex(index=[1, 0], columns=[True, False], fill_value=0)
    odds, p = stats.fisher_exact(t.to_numpy())
    rows.append({"outcome": oc, "share_sister": t.loc[1, True] / t.loc[1].sum(), "share_outside": t.loc[0, True] / t.loc[0].sum(),
                 "fisher_OR": odds, "fisher_p": p})
fi = pd.DataFrame(rows); say("\nUnadjusted:"); say(fi.round(3).to_string(index=False))
fi.to_csv(os.path.join(TAB, "loans_unadjusted.csv"), index=False)

# ---- adjusted logits ----
def fit(df, outcome, extra="", label="main"):
    d = df.copy(); d["y"] = (d["outcome"] == outcome).astype(int)
    f = f"y ~ sister + log_acq_fee + fee_unknown + log_loan_fee + C(acq_route) + C(era) + C(group){extra}"
    try:
        m = smf.logit(f, data=d).fit(disp=0, cov_type="cluster", cov_kwds={"groups": d["pid"]})
    except Exception as e:
        return {"spec": label, "outcome": outcome, "error": str(e)[:60]}
    ci = m.conf_int().loc["sister"]
    return {"spec": label, "outcome": outcome, "n": int(m.nobs), "n_sister": int(d.sister.sum()),
            "OR": float(np.exp(m.params["sister"])), "ci_low": float(np.exp(ci[0])), "ci_high": float(np.exp(ci[1])),
            "p": float(m.pvalues["sister"])}

specs = {"main": M,
         "first loan per player-club": M.sort_values("loan_start").drop_duplicates(["pid", "club"]),
         "excl. academy-route players": M[M.acq_route != "academy"],
         "excl. Red Bull": M[M.group != "RedBull"],
         "excl. CFG": M[M.group != "CFG"],
         "excl. BlueCo": M[M.group != "BlueCo"],
         "excl. loan_again (condition on a resolved outcome)": M[M.outcome != "loan_again"]}
res = []
for lab, df in specs.items():
    for oc in ["stay", "sold", "released"]:
        res.append(fit(df, oc, label=lab))
# club fixed effects instead of group
for oc in ["stay", "sold", "released"]:
    res.append(fit(M, oc, extra=" + C(club)", label="club FE"))
res = pd.DataFrame(res)
say("\nAdjusted odds ratios, sister vs outside loan (SE clustered by player):"); say(res.round(3).to_string(index=False))
res.to_csv(os.path.join(TAB, "loans_adjusted_logit.csv"), index=False)

# ---- multinomial ----
try:
    M["y4"] = M["outcome"].map({"stay": 0, "sold": 1, "released": 2, "loan_again": 3})
    mn = smf.mnlogit("y4 ~ sister + log_acq_fee + fee_unknown + log_loan_fee + C(acq_route) + C(era) + C(group)", data=M).fit(disp=0)
    rr = pd.DataFrame({"RRR_vs_stay": np.exp(mn.params.loc["sister"]), "p": mn.pvalues.loc["sister"]})
    rr.index = ["sold", "released", "loan_again"]
    say("\nMultinomial (reference = stay), sister coefficient:"); say(rr.round(3).to_string())
    rr.to_csv(os.path.join(TAB, "loans_multinomial.csv"))
except Exception as e:
    say(f"multinomial failed: {e}")

# ---- selection diagnostics ----
say("\nSelection diagnostics (who gets sister loans?):")
diag = pd.DataFrame({
    "share_academy_route": M.groupby("loan_type")["acq_route"].apply(lambda x: (x == "academy").mean()),
    "share_bought_fee": M.groupby("loan_type")["acq_route"].apply(lambda x: (x == "bought_fee").mean()),
    "median_acq_fee_m": M.groupby("loan_type")["acq_fee_m"].median(),
    "share_loan_fee_paid": M.groupby("loan_type")["loan_fee_m"].apply(lambda x: (x > 0).mean())})
say(diag.round(3).to_string()); diag.to_csv(os.path.join(TAB, "loans_selection_diagnostics.csv"))
open(os.path.join(ROOT, OUT, "loans_summary.txt"), "w").write("\n".join(lines) + "\n")
