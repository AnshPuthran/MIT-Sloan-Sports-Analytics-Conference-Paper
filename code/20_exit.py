"""20_exit.py: what happens to a club's results and spending after it leaves an MCO?  (descriptive; small sample)

Design (fixed in advance): clubs whose last MCO owner spell ends in or before 2025 (exit season X = first season without an MCO owner).
Per club: mean of k in -3..-1 vs k in 0..2 (k = season - X).  The comparison group is the club's own never-MCO controls matched at entry
(data/tm/control_map.csv), measured over the same calendar seasons, so league-wide drift is netted out.  Clubs with fewer than 2 seasons on a
side are dropped.  Only a handful of clubs qualify, so the result is a case table and a rough average, not an estimate with strong claims.
Outputs: output/tables/exit_*.csv, output/exit_summary.txt
"""
import os
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(ROOT, "output", "tables")
rng = np.random.default_rng(2041)
Pl = pd.read_csv(os.path.join(ROOT, "data", "tm", "tm_placings.csv")); Sp = pd.read_csv(os.path.join(ROOT, "data", "tm", "tm_spend.csv"))
A = Pl.merge(Sp, on=["club_id", "start"], how="outer"); A = A[(A.start >= 1995) & (A.start <= 2025)]
cm = pd.read_csv(os.path.join(ROOT, "data", "tm", "control_map.csv"))
ctrl = {t: g.control_id.tolist() for t, g in cm.groupby("treated_id")}
P = pd.read_csv(os.path.join(ROOT, "data", "tm", "club_season_panel.csv"))
ex = P[P.exit.notna()].groupby("club_id").agg(club=("club", "first"), owner=("owner", "first"), entry=("entry", "first"), exit=("exit", "first")).reset_index()
ex = ex[ex.exit <= 2025]
OUT = {"ppg": "points per game", "rank_pct": "league finish percentile", "spend_m": "spend (EUR m)", "net_spend_m": "net spend (EUR m)"}
def s(cid, var): return A[A.club_id == cid].set_index("start")[var]
rows = []
for _, r in ex.iterrows():
    X = int(r.exit); tid = int(r.club_id); cs = [c for c in ctrl.get(tid, []) if (A.club_id == c).any()]
    rec = {"club": r.club, "owner": r.owner, "entry": int(r.entry), "exit": X, "n_controls": len(cs)}
    for v in OUT:
        t = s(tid, v); pre = t.reindex(range(X - 3, X)); post = t.reindex(range(X, X + 3))
        rec[v + "_pre"], rec[v + "_post"] = pre.mean(), post.mean()
        rec[v + "_n"] = f"{pre.notna().sum()}/{post.notna().sum()}"
        if pre.notna().sum() >= 2 and post.notna().sum() >= 2 and cs:
            cc = pd.concat([s(c, v) for c in cs], axis=1).mean(axis=1)
            rec[v + "_did"] = (post.mean() - pre.mean()) - (cc.reindex(range(X, X + 3)).mean() - cc.reindex(range(X - 3, X)).mean())
        else: rec[v + "_did"] = np.nan
    rows.append(rec)
R = pd.DataFrame(rows).sort_values("exit"); R.to_csv(os.path.join(TAB, "exit_cases.csv"), index=False)
lines = ["== Clubs that left an MCO (k = season - exit season; 3 seasons before vs 3 after) =="]
lines.append(R[["club", "owner", "entry", "exit", "ppg_pre", "ppg_post", "ppg_did", "rank_pct_did", "spend_m_pre", "spend_m_post", "spend_m_did"]].round(2).to_string(index=False))
sm = []
for v, lab in OUT.items():
    d = R[v + "_did"].dropna().to_numpy()
    if len(d) >= 3:
        b = rng.choice(d, (10000, len(d))).mean(1); fl = (rng.choice([-1, 1], (10000, len(d))) * d).mean(1)
        sm.append({"outcome": lab, "clubs": len(d), "mean_did": d.mean(), "median_did": np.median(d), "ci_low": np.quantile(b, .025), "ci_high": np.quantile(b, .975),
                   "p_signflip": float((np.abs(fl) >= abs(d.mean())).mean()), "share_negative": float((d < 0).mean())})
S = pd.DataFrame(sm); S.to_csv(os.path.join(TAB, "exit_summary.csv"), index=False)
lines += ["", "== Average change after leaving, relative to matched never-MCO clubs ==", S.round(3).to_string(index=False)]
open(os.path.join(ROOT, "output", "exit_summary.txt"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
