"""15_phases.py: club-season panel with ownership phase (pre / during / post) and descriptive phase tables.

Inputs : data/tm/mco_clubs_final.csv (spells: tm_id, club, owner, nation, acquired, status),
         data/tm/tm_placings.csv, data/tm/tm_spend.csv
Rules  : spell 'Acquired Y' => treated from the season starting in Y; 'Until Y' or 'Inactive as of Y' => first post season is Y.
         A club is treated in season s if any of its owner spells covers s (overlapping or successive owners count as continuous).
         pre = seasons before the first spell; during = covered seasons; post = after the last spell has ended.
         Seasons used: 1995-2025 (2026 is incomplete).
Outputs: data/tm/club_season_panel.csv, output/tables/phase_*.csv, output/phase_summary.txt
"""
import os, re
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(ROOT, "output", "tables"); os.makedirs(TAB, exist_ok=True)
lines = []
def say(x=""):
    print(x); lines.append(str(x))
sp = pd.read_csv(os.path.join(ROOT, "data", "tm", "mco_clubs_final.csv"))
sp = sp[sp.tm_id.notna() & (sp.include == 1)].copy(); sp["tm_id"] = sp.tm_id.astype(int)
def until(s):
    m = re.search(r"(\d{4})", str(s))
    return int(m.group(1)) if m and ("Until" in str(s) or "Inactive" in str(s)) else 9999
sp["until"] = sp.status.map(until)
S = pd.read_csv(os.path.join(ROOT, "data", "tm", "tm_spend.csv")); Pl = pd.read_csv(os.path.join(ROOT, "data", "tm", "tm_placings.csv"))
panel = Pl.merge(S, on=["club_id", "start"], how="outer")
panel = panel[(panel.start >= 1995) & (panel.start <= 2025)]
def treated_seasons(g):
    covered = set()
    for _, r in g.iterrows():
        covered |= set(range(int(r.acquired), min(int(r.until), 2027)))
    return covered
rows = []
for cid, g in sp.groupby("tm_id"):
    cov = treated_seasons(g); entry = int(g.acquired.min()); last_end = int(g.until.max())
    owners = "; ".join(sorted(set(g.owner)))
    for s in range(1995, 2026):
        ph = "during" if s in cov else ("pre" if s < entry else "post")
        rows.append({"club_id": cid, "start": s, "phase": ph, "entry": entry, "exit": (last_end if last_end < 9999 else np.nan),
                     "club": g.club.iloc[0], "owner": owners, "nation": g.nation.iloc[0]})
ph = pd.DataFrame(rows)
M = ph.merge(panel, on=["club_id", "start"], how="left")
M["event_time"] = M.start - M.entry
M["has_data"] = M.ppg.notna() | M.spend_m.notna()
M.to_csv(os.path.join(ROOT, "data", "tm", "club_season_panel.csv"), index=False)
say(f"MCO clubs in panel: {M.club_id.nunique()}  club-seasons with data: {int(M.has_data.sum())}")
say(M[M.has_data].groupby("phase").agg(clubs=("club_id", "nunique"), club_seasons=("start", "size")).to_string())
agg = M[M.has_data].groupby("phase").agg(tier=("tier_n", "mean"), ppg=("ppg", "mean"), rank_pct=("rank_pct", "mean"),
                                        spend_m=("spend_m", "mean"), income_m=("income_m", "mean"), net_spend_m=("net_spend_m", "mean"),
                                        n_arr=("n_arr", "mean"), n_dep=("n_dep", "mean"))
say("\nMeans by phase (pooled club-seasons):"); say(agg.round(2).to_string()); agg.to_csv(os.path.join(TAB, "phase_means_pooled.csv"))
# within-club: average over clubs of club-phase means, for clubs observed in both phases
cm = M[M.has_data].groupby(["club_id", "club", "phase"]).agg(tier=("tier_n", "mean"), ppg=("ppg", "mean"), rank_pct=("rank_pct", "mean"),
                                                             spend_m=("spend_m", "mean"), net_spend_m=("net_spend_m", "mean")).reset_index()
cm.to_csv(os.path.join(TAB, "phase_club_means.csv"), index=False)
wide = cm.pivot(index=["club_id", "club"], columns="phase")
out = []
for a, b in (("pre", "during"), ("during", "post"), ("pre", "post")):
    for v in ("tier", "ppg", "rank_pct", "spend_m", "net_spend_m"):
        d = (wide[(v, b)] - wide[(v, a)]).dropna()
        if len(d): out.append({"change": f"{a} -> {b}", "variable": v, "clubs": len(d), "mean_change": d.mean(), "median_change": d.median(),
                               "share_increase": (d > 0).mean()})
W = pd.DataFrame(out); say("\nWithin-club changes between phases:"); say(W.round(3).to_string(index=False)); W.to_csv(os.path.join(TAB, "phase_within_club_changes.csv"), index=False)
open(os.path.join(ROOT, "output", "phase_summary.txt"), "w").write("\n".join(lines) + "\n")
