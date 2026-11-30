"""03_pricing.py: are sister-club sales priced differently from outside sales?

Input : data/clean/spells.csv   Output: output/tables/pricing_*.csv, output/pricing_summary.txt
Sales to farm/academy sides are excluded from the main comparison (category
'farm') and shown separately.  Everything is seeded, so results are exact on rerun.
"""
import os
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("MCO_DATA", "clean"); OUT = "output" if DATA == "clean" else "output_" + DATA
os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
TAB = os.path.join(ROOT, OUT, "tables")
os.makedirs(TAB, exist_ok=True)
rng = np.random.default_rng(2027)
lines = []
def say(x=""):
    print(x); lines.append(str(x))

s = pd.read_csv(os.path.join(ROOT, "data", DATA, "spells.csv"))
s = s[s["sold"]].copy()
s["sale_type"] = np.where(s["sale_farm_or_acad"], "farm", np.where(s["sale_internal"], "sister", "outside"))
s["group"] = s["mco"].map({"City Football Group": "CFG", "Red Bull GmbH": "RedBull", "BlueCo": "BlueCo"}).fillna(s["mco"])
s["sister"] = (s["sale_type"] == "sister").astype(int)

# ---------- A. Markup ----------
m = s[s["markup"].notna()].copy()
m["log_markup"] = np.log(m["markup"])
main = m[m["sale_type"].isin(["sister", "outside"])].copy()

def summarize(df, label):
    g = df.groupby("sale_type")["markup"]
    t = pd.DataFrame({"n": g.size(), "mean": g.mean(), "median": g.median(),
                      "geo_mean": g.apply(lambda x: float(np.exp(np.log(x).mean())))})
    t.insert(0, "sample", label)
    return t

def ratio_tests(df, label):
    a, b = df[df.sale_type == "sister"]["markup"], df[df.sale_type == "outside"]["markup"]
    if len(a) < 2 or len(b) < 2:
        return {"sample": label, "n_sister": len(a), "n_outside": len(b)}
    ratio = a.mean() / b.mean()
    pooled = df["markup"].to_numpy(); lab = (df.sale_type == "sister").to_numpy()
    perm = []
    for _ in range(10000):
        p = rng.permutation(lab)
        perm.append(pooled[p].mean() / pooled[~p].mean())
    perm = np.array(perm)
    p_perm = float((np.abs(np.log(perm)) >= abs(np.log(ratio))).mean())
    mw = stats.mannwhitneyu(a, b, alternative="two-sided")
    # log-markup OLS with group FE, SE clustered by player
    fe = smf.ols("log_markup ~ sister + C(group)", data=df).fit(
        cov_type="cluster", cov_kwds={"groups": df["pid"]})
    return {"sample": label, "n_sister": len(a), "n_outside": len(b),
            "mean_sister": a.mean(), "mean_outside": b.mean(), "ratio_of_means": ratio,
            "p_permutation": p_perm, "p_mannwhitney": mw.pvalue,
            "geo_ratio_FE": float(np.exp(fe.params["sister"])),
            "geo_ratio_p": float(fe.pvalues["sister"])}

say("== A. Markup (sale fee / acquisition fee), sales with both fees > 0 ==")
sales_sister = main[main.sale_type == "sister"][["player", "club", "sale_season", "sale_to", "acq_fee_m", "sale_fee_m", "markup"]]
say("Sister-club sales in the markup sample:"); say(sales_sister.sort_values("markup", ascending=False).to_string(index=False))
sales_sister.to_csv(os.path.join(TAB, "pricing_sister_sales_listing.csv"), index=False)

res = [ratio_tests(main, "All sister vs outside")]
sal_lei = (main["club"] == "Red Bull Salzburg") & (main["sale_to"].str.contains("Leipzig", na=False)) & (main.sale_type == "sister")
say(f"\nSalzburg -> Leipzig sales in sample: {int(sal_lei.sum())}")
res.append(ratio_tests(main[~sal_lei], "Excluding Salzburg->Leipzig"))
res.append(ratio_tests(main[main.group != "RedBull"], "CFG + BlueCo only"))
res.append(ratio_tests(m, "Including farm-side as sister (sensitivity)".replace("Including", "Farm-side as separate category;")) if False else ratio_tests(
    m.assign(sale_type=np.where(m.sale_type == "farm", "sister", m.sale_type)), "Farm-side counted as sister (sensitivity)"))
# winsorised at the 95th percentile of outside markup
cap = main[main.sale_type == "outside"]["markup"].quantile(0.95)
res.append(ratio_tests(main.assign(markup=main["markup"].clip(upper=cap)), f"Winsorised at outside p95 ({cap:.1f}x)"))
# leave-one-sister-sale-out
loo = []
for idx in main[main.sale_type == "sister"].index:
    r = ratio_tests(main.drop(idx), f"drop {main.loc[idx,'player']}")
    loo.append({"dropped": main.loc[idx, "player"], "ratio_of_means": r["ratio_of_means"], "p_permutation": r["p_permutation"]})
loo = pd.DataFrame(loo)
res = pd.DataFrame(res)
say("\n" + res.round(3).to_string(index=False))
say("\nLeave-one-sister-sale-out (ratio of means):"); say(loo.round(3).to_string(index=False))
res.to_csv(os.path.join(TAB, "pricing_markup_tests.csv"), index=False)
loo.to_csv(os.path.join(TAB, "pricing_markup_leave_one_out.csv"), index=False)
pd.concat([summarize(main, "main"), summarize(main[~sal_lei], "excl Salzburg->Leipzig")]).to_csv(
    os.path.join(TAB, "pricing_markup_summary.csv"))
say("\n" + pd.concat([summarize(main, "main"), summarize(main[~sal_lei], "excl Salzburg->Leipzig")]).round(2).to_string())

# ---------- B. Book profit ----------
say("\n== B. Book profit under straight-line amortization (EUR m) ==")
rows = []
for n in (5, 3):
    col = f"book_profit_{n}y_m"
    b = s[s[col].notna() & s.sale_type.isin(["sister", "outside"])].copy()
    a_, o_ = b[b.sale_type == "sister"][col], b[b.sale_type == "outside"][col]
    w = stats.ttest_ind(a_, o_, equal_var=False)
    mw = stats.mannwhitneyu(a_, o_, alternative="two-sided")
    fe = smf.ols(f"{col} ~ sister + C(group)", data=b).fit(cov_type="cluster", cov_kwds={"groups": b["pid"]})
    rows.append({"amort_years": n, "n_sister": len(a_), "n_outside": len(o_), "mean_sister": a_.mean(),
                 "mean_outside": o_.mean(), "median_sister": a_.median(), "median_outside": o_.median(),
                 "p_welch": w.pvalue, "p_mannwhitney": mw.pvalue,
                 "FE_diff": fe.params["sister"], "FE_p": fe.pvalues["sister"]})

# robustness: excluding Salzburg->Leipzig; and fee-bearing sales only (sale fee > 0)
s["sal_lei"] = (s["club"] == "Red Bull Salzburg") & s["sale_to"].str.contains("Leipzig", na=False) & (s["sale_type"] == "sister")
for lab, mask in (("excl. Salzburg->Leipzig", ~s["sal_lei"]), ("fee-bearing sales only (sale fee > 0)", s["sale_fee_m"] > 0),
                  ("fee-bearing, excl. Salzburg->Leipzig", (s["sale_fee_m"] > 0) & ~s["sal_lei"])):
    col = "book_profit_5y_m"
    b = s[mask & s[col].notna() & s.sale_type.isin(["sister", "outside"])].copy()
    a_, o_ = b[b.sale_type == "sister"][col], b[b.sale_type == "outside"][col]
    fe = smf.ols(f"{col} ~ sister + C(group)", data=b).fit(cov_type="cluster", cov_kwds={"groups": b["pid"]})
    rows.append({"amort_years": f"5 ({lab})", "n_sister": len(a_), "n_outside": len(o_), "mean_sister": a_.mean(),
                 "mean_outside": o_.mean(), "median_sister": a_.median(), "median_outside": o_.median(),
                 "p_welch": stats.ttest_ind(a_, o_, equal_var=False).pvalue,
                 "p_mannwhitney": stats.mannwhitneyu(a_, o_, alternative="two-sided").pvalue,
                 "FE_diff": fe.params["sister"], "FE_p": fe.pvalues["sister"]})
bp = pd.DataFrame(rows); say(bp.round(3).to_string(index=False))
bp.to_csv(os.path.join(TAB, "pricing_book_profit.csv"), index=False)

# ---------- C. Fee disclosure ----------
say("\n== C. Fee disclosure on sales (permanent exits only) ==")
d = s[s["sale_kind"].isin(["Permanent", "Permanent (undisclosed)", "Free"]) & s.sale_type.isin(["sister", "outside"])].copy()
d["undisclosed"] = (d["sale_kind"] == "Permanent (undisclosed)").astype(int)
d["free"] = (d["sale_kind"] == "Free").astype(int)
rows = []
for var in ("undisclosed", "free"):
    tab = pd.crosstab(d["sale_type"], d[var]).reindex(index=["sister", "outside"], columns=[0, 1], fill_value=0)
    odds, p = stats.fisher_exact(tab.to_numpy())
    rows.append({"outcome": var, "share_sister": d[d.sale_type == "sister"][var].mean(),
                 "share_outside": d[d.sale_type == "outside"][var].mean(),
                 "n_sister": int((d.sale_type == "sister").sum()), "n_outside": int((d.sale_type == "outside").sum()),
                 "fisher_odds": odds, "fisher_p": p})
dis = pd.DataFrame(rows); say(dis.round(3).to_string(index=False))
dis.to_csv(os.path.join(TAB, "pricing_disclosure.csv"), index=False)

# adjusted: group and era fixed effects, SEs clustered by selling club
d["era"] = pd.cut(d["sale_start"], [1990, 2009, 2015, 2020, 2030], labels=["pre2010", "2010-15", "2016-20", "2021+"]).astype(str)
rows = []
for var in ("undisclosed", "free"):
    lg = smf.logit(f"{var} ~ sister + C(group) + C(era)", data=d).fit(disp=0, cov_type="cluster", cov_kwds={"groups": d["club"].astype("category").cat.codes})
    rows.append({"outcome": var, "OR_sister": float(np.exp(lg.params["sister"])), "p": float(lg.pvalues["sister"]),
                 "ci_low": float(np.exp(lg.conf_int().loc["sister", 0])), "ci_high": float(np.exp(lg.conf_int().loc["sister", 1]))})
dis_adj = pd.DataFrame(rows)
say("\nAdjusted (group + era FE, clustered by selling club):"); say(dis_adj.round(3).to_string(index=False))
dis_adj.to_csv(os.path.join(TAB, "pricing_disclosure_adjusted.csv"), index=False)

# ---------- D. Prevalence of fee info ----------
say("\n== D. How much of the sample has usable fees? ==")
cov = pd.DataFrame({
    "spells_sold": s.groupby("group").size(),
    "both_fees_positive": s[s.markup.notna()].groupby("group").size(),
    "acq_fee_missing": s[s.acq_fee_m.isna()].groupby("group").size(),
    "sale_fee_missing": s[s.sale_fee_m.isna()].groupby("group").size()}).fillna(0).astype(int)
say(cov.to_string()); cov.to_csv(os.path.join(TAB, "pricing_fee_coverage.csv"))

open(os.path.join(ROOT, OUT, "pricing_summary.txt"), "w").write("\n".join(lines) + "\n")
