"""14_build_tm.py: parse cached Transfermarkt pages into analysis tables.
Reads  data/raw_html/{transfers,placings}/*.html
Writes data/tm/tm_transfers.csv   (one row per transfer, club-side)
       data/tm/tm_spend.csv       (club-season arrivals/departures totals from the page footers + counts)
       data/tm/tm_placings.csv    (club-season league tier, rank, points, record, derived ppg and rank percentile)
"""
import glob, os, re, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tmparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T, S, P = [], [], []
for f in sorted(glob.glob(os.path.join(ROOT, "data", "raw_html", "transfers", "*.html"))):
    cid = int(os.path.basename(f)[:-5]); html = open(f, errors="ignore").read()
    if len(html) < 6000: continue
    rows, tot = tmparse.parse_alltransfers(html, cid); T += rows; S += tot
for f in sorted(glob.glob(os.path.join(ROOT, "data", "raw_html", "placings", "*.html"))):
    cid = int(os.path.basename(f)[:-5]); html = open(f, errors="ignore").read()
    if len(html) < 6000: continue
    P += tmparse.parse_placings(html, cid)
T = pd.DataFrame(T); S = pd.DataFrame(S); P = pd.DataFrame(P)
T = T[(T.start >= 1990) & (T.start <= 2026)].copy()
T["fee_m"] = np.where(T.fee_m.isna() & T.kind.isin(["Free", "Loan", "Loan return", "Other"]), 0.0, T.fee_m)
T["youth_side"] = T.other.fillna("").str.contains(r"(?:\bU\d\d\b|\bII\b|\bB\b|Res\.|Reserve|Youth|Juniors|Academy|\bU-?\d\d\b)", regex=True)
T.to_csv(os.path.join(ROOT, "data", "tm", "tm_transfers.csv"), index=False)
# spend: footers are net of nothing; arrivals = spend, departures = income (EUR m)
sp = S.pivot_table(index=["club_id", "start"], columns="dir", values="total_m", aggfunc="first").rename(columns={"Arrivals": "spend_m", "Departures": "income_m"}).reset_index()
cnt = T.groupby(["club_id", "start", "dir"]).size().unstack(fill_value=0).rename(columns={"Arrivals": "n_arr", "Departures": "n_dep"}).reset_index()
fee = T[T.kind.isin(["Permanent", "Loan"])].groupby(["club_id", "start", "dir"]).fee_m.sum().unstack(fill_value=0).rename(columns={"Arrivals": "spend_rows_m", "Departures": "income_rows_m"}).reset_index()
sp = sp.merge(cnt, on=["club_id", "start"], how="outer").merge(fee, on=["club_id", "start"], how="outer")
sp[["spend_m", "income_m"]] = sp[["spend_m", "income_m"]].fillna(0.0)
sp["net_spend_m"] = sp.spend_m - sp.income_m
sp = sp[(sp.start >= 1990) & (sp.start <= 2026)]
sp.to_csv(os.path.join(ROOT, "data", "tm", "tm_spend.csv"), index=False)
# placings
tiers = {"First Tier": 1, "Second Tier": 2, "Third Tier": 3, "Fourth Tier": 4, "Fifth Tier": 5, "Sixth Tier": 6}
P["tier_n"] = P.tier.map(tiers)
P["games"] = P.w + P.d + P.l
P["ppg"] = (3 * P.w + P.d) / P.games
P["n_teams_est"] = np.round(P.games / 2 + 1)
P["rank_pct"] = np.where(P.n_teams_est > 2, 1 - (P["rank"] - 1) / (P.n_teams_est - 1), np.nan)   # 1 = champion, 0 = last
P.to_csv(os.path.join(ROOT, "data", "tm", "tm_placings.csv"), index=False)
print("transfers", len(T), "clubs", T.club_id.nunique(), "| spend rows", len(sp), "| placings", len(P), "clubs", P.club_id.nunique())
