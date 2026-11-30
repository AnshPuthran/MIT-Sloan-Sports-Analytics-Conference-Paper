"""17_did.py: what happens to a club's league results and transfer spending when it joins (and leaves) an MCO?

Design (fixed in advance): stacked difference-in-differences.  For each club with an entry season E (the first season under an MCO owner),
compare its outcomes with the average of up to K=6 never-MCO clubs from the same league and similar table position the season before
(data/tm/control_map.csv).  Event time k = season - E.  For each club: change = mean(k in 0..4) - mean(k in -4..-1), minus the same change for its
controls (needs >= 2 seasons on each side).  The headline effect is the mean of these club-level DiDs; 95% interval and p from a club-level
bootstrap (10,000 draws) and a sign-flip randomisation test.  The event-study profile uses k = -5..+6 relative to k = -1.
Outcomes: points per game, finishing percentile in the league (1 = champion), league tier, spend (EUR m), net spend (EUR m), arrivals.
Placebo: pretend entry happened 3 seasons earlier and use only pre-entry data.
Outputs: output/tables/did_*.csv, output/did_summary.txt, data/tm/did_club_level.csv
"""
import os
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(ROOT, "output", "tables"); os.makedirs(TAB, exist_ok=True)
rng = np.random.default_rng(2040)
lines = []
def say(x=""):
    print(x); lines.append(str(x))
Pl = pd.read_csv(os.path.join(ROOT, "data", "tm", "tm_placings.csv")); Sp = pd.read_csv(os.path.join(ROOT, "data", "tm", "tm_spend.csv"))
A = Pl.merge(Sp, on=["club_id", "start"], how="outer")
A = A[(A.start >= 1995) & (A.start <= 2025)]
OUT = {"ppg": "points per game", "rank_pct": "league finish percentile", "tier_n": "league tier (1 = top)", "spend_m": "spend (EUR m)",
       "net_spend_m": "net spend (EUR m)", "n_arr": "arrivals"}
cm = pd.read_csv(os.path.join(ROOT, "data", "tm", "control_map.csv"))
panel = pd.read_csv(os.path.join(ROOT, "data", "tm", "club_season_panel.csv"))
entry = panel.groupby("club_id").agg(entry=("entry", "first"), club=("club", "first"), owner=("owner", "first"), exit=("exit", "first")).reset_index()
ctrl = {t: g.control_id.tolist() for t, g in cm.groupby("treated_id")}
Ai = A.set_index(["club_id", "start"])
def series(cid, var):
    s = A[A.club_id == cid].set_index("start")[var]; return s
def club_did(tid, E, var, lo=(-4, -1), hi=(0, 4), shift=0):
    E = E + shift
    cs = [c for c in ctrl.get(tid, []) if (A.club_id == c).any()]
    if not cs: return None
    def win(cid, a, b):
        s = series(cid, var); return s.reindex(range(E + a, E + b + 1))
    pre_t, post_t = win(tid, *lo), win(tid, *hi)
    if shift: post_t = post_t.iloc[:0]
    if pre_t.notna().sum() < 2: return None
    pre_c = pd.concat([win(c, *lo) for c in cs], axis=1).mean(axis=1); post_c = pd.concat([win(c, *hi) for c in cs], axis=1).mean(axis=1)
    out = {"club_id": tid, "n_controls": len(cs), "pre_t": pre_t.mean(), "pre_c": pre_c.mean()}
    if post_t.notna().sum() >= 2 and post_c.notna().sum() >= 1:
        out.update({"post_t": post_t.mean(), "post_c": post_c.mean(), "did": (post_t.mean() - pre_t.mean()) - (post_c.mean() - pre_c.mean())})
    return out
def boot(d, n=10000):
    d = np.asarray(d, float); d = d[~np.isnan(d)]
    if len(d) < 3: return (np.nan, np.nan, np.nan, np.nan)
    b = rng.choice(d, (n, len(d))).mean(1)
    flips = (rng.choice([-1, 1], (n, len(d))) * d).mean(1)
    return d.mean(), np.quantile(b, .025), np.quantile(b, .975), float((np.abs(flips) >= abs(d.mean())).mean())
res, club_rows = [], []
for var, lab in OUT.items():
    rows = []
    for _, r in entry.iterrows():
        if r.entry < 1999 or r.entry > 2021: continue
        x = club_did(int(r.club_id), int(r.entry), var)
        if x: x.update({"var": var, "club": r.club, "entry": r.entry, "owner": r.owner}); rows.append(x)
    D = pd.DataFrame(rows); club_rows.append(D)
    if D.empty or "did" not in D: continue
    m, lo, hi, p = boot(D.did)
    bal = (D.pre_t - D.pre_c).mean()
    res.append({"outcome": lab, "clubs": int(D.did.notna().sum()), "mean_did": m, "ci_low": lo, "ci_high": hi, "p_signflip": p,
                "pre_gap_treated_minus_control": bal, "mean_treated_pre": D.pre_t.mean(), "mean_treated_post": D.post_t.mean()})
R = pd.DataFrame(res); say("== Stacked DiD: change after entry, relative to matched never-MCO clubs =="); say(R.round(3).to_string(index=False))
R.to_csv(os.path.join(TAB, "did_main.csv"), index=False)
CR = pd.concat(club_rows); CR.to_csv(os.path.join(ROOT, "data", "tm", "did_club_level.csv"), index=False); CR.to_csv(os.path.join(TAB, "did_club_level.csv"), index=False)
# placebo in time
pl = []
for var, lab in OUT.items():
    d = []
    for _, r in entry.iterrows():
        if r.entry < 1999 or r.entry > 2021: continue
        x = club_did(int(r.club_id), int(r.entry), var, lo=(-4, -1), hi=(0, 2), shift=-4)
        # placebo: treat k=-4..-1 as 'post' by redefining windows on pre-entry data only
        if x is None: continue
        d.append(x)
    # direct placebo: compare k in -3..-1 vs -6..-4
    dd = []
    for _, r in entry.iterrows():
        if r.entry < 1999 or r.entry > 2021: continue
        tid, E = int(r.club_id), int(r.entry); cs = [c for c in ctrl.get(tid, []) if (A.club_id == c).any()]
        if not cs: continue
        w = lambda cid, a, b: series(cid, var).reindex(range(E + a, E + b + 1))
        a_t, b_t = w(tid, -6, -4), w(tid, -3, -1)
        if a_t.notna().sum() < 2 or b_t.notna().sum() < 2: continue
        a_c = pd.concat([w(c, -6, -4) for c in cs], axis=1).mean(axis=1); b_c = pd.concat([w(c, -3, -1) for c in cs], axis=1).mean(axis=1)
        dd.append((b_t.mean() - a_t.mean()) - (b_c.mean() - a_c.mean()))
    m, lo, hi, p = boot(dd); pl.append({"outcome": lab, "clubs": len(dd), "placebo_did": m, "ci_low": lo, "ci_high": hi, "p_signflip": p})
PL = pd.DataFrame(pl); say("\n== Placebo: fake 'entry' three seasons early (k -3..-1 vs -6..-4) =="); say(PL.round(3).to_string(index=False)); PL.to_csv(os.path.join(TAB, "did_placebo.csv"), index=False)
# event-study profile
prof = []
for var, lab in OUT.items():
    per = {}
    for _, r in entry.iterrows():
        if r.entry < 1999 or r.entry > 2021: continue
        tid, E = int(r.club_id), int(r.entry); cs = [c for c in ctrl.get(tid, []) if (A.club_id == c).any()]
        if not cs: continue
        tt = series(tid, var); cc = pd.concat([series(c, var) for c in cs], axis=1).mean(axis=1)
        gap = lambda k: tt.get(E + k, np.nan) - cc.get(E + k, np.nan)
        base = np.nanmean([gap(-1), gap(-2)])
        if np.isnan(base): continue
        for k in range(-5, 7): per.setdefault(k, []).append(gap(k) - base)
    for k, v in per.items():
        m, lo, hi, p = boot(v, 3000); prof.append({"outcome": lab, "var": var, "k": k, "n": int(np.sum(~np.isnan(v))), "gap_vs_base": m, "ci_low": lo, "ci_high": hi})
PF = pd.DataFrame(prof); PF.to_csv(os.path.join(TAB, "did_event_profile.csv"), index=False)
# heterogeneity
H = []
for var, lab in OUT.items():
    D = CR[(CR["var"] == var) & CR.did.notna()].copy()
    pre_rank = A.set_index(["club_id", "start"])["tier_n"]
    D["top_tier_at_entry"] = [pre_rank.get((int(c), int(e) - 1), np.nan) == 1 for c, e in zip(D.club_id, D.entry)]
    D["era"] = np.where(D.entry < 2015, "entered before 2015", "entered 2015 or later")
    for col in ("top_tier_at_entry", "era"):
        for val, g in D.groupby(col):
            m, lo, hi, p = boot(g.did); H.append({"outcome": lab, "split": col, "group": str(val), "clubs": len(g), "mean_did": m, "ci_low": lo, "ci_high": hi})
HT = pd.DataFrame(H); say("\n== Heterogeneity (mean DiD) =="); say(HT.round(3).to_string(index=False)); HT.to_csv(os.path.join(TAB, "did_heterogeneity.csv"), index=False)
open(os.path.join(ROOT, "output", "did_summary.txt"), "w").write("\n".join(lines) + "\n")
