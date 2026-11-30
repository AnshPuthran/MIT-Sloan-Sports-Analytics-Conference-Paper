"""01_clean.py: build the analysis-ready move table from the raw Transfermarkt export.

Run from the repo root:  python3 code/01_clean.py
Input : data/raw/MCO_Transfers_All.xlsx   (one row per move per club side)
Output: data/clean/moves_rows.csv     every club-side row with derived flags
        data/clean/moves_unique.csv   one row per real-world move (mirrors dropped)
        output/cleaning_log.txt       counts at every step

DEFINITIONS (single source of truth; the paper must cite these)
- Season cutoff: rows with season start year > 2026 are dropped (placeholder
  rows for seasons that have not happened; current season is 26/27).
- Row vs unique move: a move between two tracked clubs appears twice (once in
  each club's sheet). We keep the Departure copy and drop the mirrored Arrival.
- Sister-club move ("internal"): the source flag Intra-MCO == Yes, EXCLUDING
  * any counterparty that is a youth/academy/reserve side (other_level), and
  * farm-club links: FC Liefering<->Salzburg, Bragantino II<->Bragantino.
  Liefering <-> Leipzig / NYRB / Bragantino etc. stay internal (cross-club).
- Move kind: Loan | Loan return | Permanent (fee) | Permanent (undisclosed) |
  Free | Youth promotion | Other (retired, released, career break, draft...).
"""
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "MCO_Transfers_All.xlsx")
OUT = os.path.join(ROOT, "data", "clean")
LOG = os.path.join(ROOT, "output", "cleaning_log.txt")
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.dirname(LOG), exist_ok=True)

COLS = ["mco", "club", "nation", "club_id", "season", "start", "period", "dir",
        "player", "pid", "type", "fee", "fee_raw", "other", "other_id",
        "other_level", "youth", "other_parent", "same_mco", "intra", "mirrored"]

log = []
def note(msg):
    print(msg)
    log.append(msg)

d = pd.read_excel(RAW, sheet_name="Transfers")
assert len(d.columns) == len(COLS), "unexpected column layout"
d.columns = COLS
note(f"raw rows: {len(d)}")

# 1. drop placeholder future seasons
future = d["start"] > 2026
note(f"dropped future-season rows (start > 2026): {int(future.sum())}")
d = d[~future].copy()

# 2. move kind
KIND = {
    "Loan": "Loan",
    "End of loan": "Loan return",
    "Permanent": "Permanent",
    "Permanent (undisclosed fee)": "Permanent (undisclosed)",
    "Permanent (no fee listed)": "Permanent (undisclosed)",
    "Permanent (fee unclear)": "Permanent (undisclosed)",
    "Free transfer": "Free",
    "Signed as free agent": "Free",
    "Youth promotion": "Youth promotion",
}
d["kind"] = d["type"].map(KIND).fillna("Other")

# 3. sister-club flag, strict (farm / academy excluded)
flag = d["intra"].eq("Yes")
academy_side = d["other_level"].isin(["Youth / academy", "Reserve / B team"])
lief = d["club"].eq("FC Liefering") | d["other"].eq("FC Liefering")
b2 = d["club"].eq("Red Bull Bragantino II") | d["other"].isin(["RB Bragantino II"])
farm_link = (
    (d["club"].eq("FC Liefering") & d["other"].eq("Salzburg"))
    | (d["club"].eq("Red Bull Salzburg") & d["other"].eq("FC Liefering"))
    | (d["club"].eq("Red Bull Bragantino II") & d["other"].isin(["RB Bragantino", "Bragantino U20"]))
    | (d["club"].eq("Red Bull Bragantino") & d["other"].eq("Bragantino B"))
)
d["internal_flag_raw"] = flag
d["farm_or_academy"] = flag & (academy_side | farm_link)
d["internal"] = flag & ~academy_side & ~farm_link
note(f"source Intra-MCO flag = Yes: {int(flag.sum())}; "
     f"of which farm/academy side: {int(d['farm_or_academy'].sum())}; "
     f"strict internal rows: {int(d['internal'].sum())}")
# flagged here only so the Liefering and Bragantino-II rules above can be audited
d["liefering_row"] = lief
d["bragantino2_row"] = b2

# 4. fee
d["fee_m"] = d["fee"] / 1e6
d["fee_known"] = d["fee_m"].notna()
note(f"fee missing (all rows): {d['fee_m'].isna().mean():.1%}")

# 5. unique moves: drop the mirrored Arrival copy
d["is_mirror_dup"] = d["mirrored"].eq("Yes") & d["dir"].eq("Arrival")
u = d[~d["is_mirror_dup"]].copy()
note(f"club-side rows: {len(d)}; unique moves: {len(u)} "
     f"(dropped {int(d['is_mirror_dup'].sum())} mirrored arrivals)")

# 6. sanity: mirrored arrivals and departures should pair up
mir = d[d["mirrored"].eq("Yes")]
note(f"mirrored rows: arrivals {int((mir['dir']=='Arrival').sum())}, "
     f"departures {int((mir['dir']=='Departure').sum())} (should be equal)")

d.to_csv(os.path.join(OUT, "moves_rows.csv"), index=False)
u.to_csv(os.path.join(OUT, "moves_unique.csv"), index=False)
with open(LOG, "w") as f:
    f.write("\n".join(log) + "\n")
