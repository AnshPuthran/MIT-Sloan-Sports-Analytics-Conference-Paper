"""18_build_ext.py: build the extended transfer data set (all MCO clubs with a Transfermarkt page) in the same layout as data/clean.
Input : data/tm/tm_transfers.csv (club-side rows parsed from Transfermarkt all-transfers pages), data/tm/mco_clubs_final.csv
Output: data/ext/moves_rows.csv, data/ext/moves_unique.csv, data/ext/owner_spells.csv, output_ext/ext_build_log.txt
Definitions (computed here because the Transfermarkt pages carry no ownership flag):
  owner spell      'Acquired Y' -> seasons starting Y or later; 'Until Y' / 'Inactive as of Y' -> first post-exit season is Y.
  sister (internal) both clubs are in the MCO list, share an owner spell covering the season, and the counterparty is not a youth/reserve side;
                   Salzburg-Liefering and Bragantino-Bragantino II links are treated as farm links (excluded), as in the 3-group analysis.
  period           Pre-MCO / MCO / Post-MCO for the club-season (union of its owner spells).
  mirrored arrival an arrival whose counterparty (also in the list) shows the matching departure; dropped to count each move once.
"""
import os, re
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTD = os.path.join(ROOT, "data", "ext"); os.makedirs(OUTD, exist_ok=True); os.makedirs(os.path.join(ROOT, "output_ext"), exist_ok=True)
lst = pd.read_csv(os.path.join(ROOT, "data", "tm", "mco_clubs_final.csv")); lst = lst[(lst.include == 1) & lst.tm_id.notna()].copy(); lst["tm_id"] = lst.tm_id.astype(int)
def until(s):
    m = re.search(r"(\d{4})", str(s)); return int(m.group(1)) if m and ("Until" in str(s) or "Inactive" in str(s)) else 9999
lst["until"] = lst.status.map(until); lst["acquired"] = lst.acquired.astype(int)
SHORT = {"City Football Group": "CFG", "Red Bull GmbH": "RedBull", "Qatar Sports Investments": "QSI"}
lst["owner_short"] = lst.owner.map(lambda o: SHORT.get(o, re.sub(r"\s*\(.*\)", "", o)))
lst[["tm_id", "club", "owner", "owner_short", "nation", "acquired", "until"]].rename(columns={"tm_id": "club_id", "acquired": "spell_start", "until": "spell_end"}).to_csv(os.path.join(OUTD, "owner_spells.csv"), index=False)
ids = set(lst.tm_id); name = lst.groupby("tm_id").club.first().to_dict(); nation = lst.groupby("tm_id").nation.first().to_dict()
spells = {c: g[["owner_short", "acquired", "until"]].values.tolist() for c, g in lst.groupby("tm_id")}
primary = {c: g.sort_values("acquired").owner_short.iloc[0] for c, g in lst.groupby("tm_id")}
def owners_at(c, s): return {o for o, a, u in spells.get(c, []) if a <= s < u}
def period(c, s):
    sp = spells[c]; first = min(a for _, a, _ in sp)
    return "MCO" if owners_at(c, s) else ("Pre-MCO" if s < first else "Post-MCO")
T = pd.read_csv(os.path.join(ROOT, "data", "tm", "tm_transfers.csv")); T = T[T.club_id.isin(ids)].copy()
T = T[(T.start >= 1995) & (T.start <= 2026)]
T["club"] = T.club_id.map(name); T["nation"] = T.club_id.map(nation)
T["dir"] = T["dir"].map({"Arrivals": "Arrival", "Departures": "Departure"})
T["season"] = T.start.map(lambda y: f"{y % 100:02d}/{(y + 1) % 100:02d}")
T["mco"] = T.club_id.map(primary)
T["period"] = [period(c, s) for c, s in zip(T.club_id, T.start)]
youth = T.youth_side.fillna(False)
T["kind"] = np.where(youth & (T.kind == "Other") & (T["dir"] == "Arrival"), "Youth promotion", T.kind)
FARM = {frozenset({"Red Bull Salzburg", "FC Liefering"}), frozenset({"Red Bull Bragantino", "Red Bull Bragantino II"})}
T["other_in_list"] = T.other_id.isin(ids)
other_name = T.other_id.map(name)
T["farm_link"] = [frozenset({a, b}) in FARM for a, b in zip(T.club, other_name)]
T["farm_or_academy"] = youth | T.farm_link
share = [bool(c in ids and o in ids and (owners_at(c, s) & owners_at(int(o), s))) if pd.notna(o) else False for c, o, s in zip(T.club_id, T.other_id, T.start)]
T["same_mco_raw"] = share
T["internal"] = T.same_mco_raw & ~T.farm_or_academy
T["intra"] = T.same_mco_raw
T["fee_known"] = T.fee_m.notna() & ~T.kind.isin(["Permanent (undisclosed)"])
T["fee_m"] = T.fee_m.astype(float)
# mirrored duplicates: an arrival whose counterparty (in list) shows the matching departure
dep_keys = set(zip(T[T["dir"] == "Departure"].club_id, T[T["dir"] == "Departure"].other_id, T[T["dir"] == "Departure"].pid, T[T["dir"] == "Departure"].start))
T["is_mirror_dup"] = [(d == "Arrival") and ((int(o), c, p, s) in dep_keys) if pd.notna(o) else False
                      for d, c, o, p, s in zip(T["dir"], T.club_id, T.other_id, T.pid, T.start)]
T["other_id"] = T.other_id.astype("Int64")
T = T.reset_index(drop=True)
T.to_csv(os.path.join(OUTD, "moves_rows.csv"), index=False)
U = T[~T.is_mirror_dup]; U.to_csv(os.path.join(OUTD, "moves_unique.csv"), index=False)
log = [f"clubs: {T.club_id.nunique()}  rows: {len(T)}  unique moves: {len(U)}  mirrored dropped: {int(T.is_mirror_dup.sum())}",
       f"sister moves (unique, loans+permanent+free): {int((U.internal & U.kind.isin(['Loan','Permanent','Permanent (undisclosed)','Free'])).sum())}",
       "rows by owner:\n" + T.groupby("mco").club_id.nunique().sort_values(ascending=False).to_string()]
open(os.path.join(ROOT, "output_ext", "ext_build_log.txt"), "w").write("\n".join(log) + "\n"); print("\n".join(log))
