"""03a_spells.py: build club spells (acquisition -> sale) per player.

Input : data/clean/moves_rows.csv  (club-side rows, so every club sees its own
        purchases and sales even where the counterparty sheet is missing)
Output: data/clean/spells.csv, output/spells_log.txt

A spell = one arrival of a player at a tracked club that the club OWNS
(Permanent / Free / Youth promotion) matched to the next departure of that
player from the same club that ends ownership (Permanent / Free).
Loans out in between are ignored. Unmatched arrivals are kept with no sale.

Assumptions (stated in the paper):
- Years held = sale season start - acquisition season start, floored at 1.
- Straight-line amortization over 5 years (UEFA FFP cap), also reported at 3.
- Fee unknown ("undisclosed") is NOT treated as zero: it is excluded from
  markup and profit and counted in the disclosure analysis instead.
"""
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("MCO_DATA", "clean"); OUT = "output" if DATA == "clean" else "output_" + DATA
os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
rows = pd.read_csv(os.path.join(ROOT, "data", DATA, "moves_rows.csv"))
log = []

OWN_ACQ = {"Permanent", "Permanent (undisclosed)", "Free", "Youth promotion"}
OWN_EXIT = {"Permanent", "Permanent (undisclosed)", "Free"}

rows = rows.sort_values(["pid", "club_id", "start"], kind="stable")
out = []
for (pid, cid), g in rows.groupby(["pid", "club_id"], sort=False):
    arr = g[(g["dir"] == "Arrival") & g["kind"].isin(OWN_ACQ)]
    dep = g[(g["dir"] == "Departure") & g["kind"].isin(OWN_EXIT)]
    used = set()
    for _, a in arr.iterrows():
        cand = dep[(dep["start"] >= a["start"]) & (~dep.index.isin(used))]
        d = cand.iloc[0] if len(cand) else None
        if d is not None:
            used.add(d.name)
        out.append({
            "pid": pid, "player": a["player"], "club": a["club"], "club_id": cid, "mco": a["mco"],
            "acq_season": a["season"], "acq_start": a["start"], "acq_kind": a["kind"],
            "acq_fee_m": a["fee_m"], "acq_from": a["other"],
            "acq_internal": bool(a["internal"]), "acq_farm_or_acad": bool(a["farm_or_academy"]),
            "sale_season": d["season"] if d is not None else None,
            "sale_start": d["start"] if d is not None else None,
            "sale_kind": d["kind"] if d is not None else None,
            "sale_fee_m": d["fee_m"] if d is not None else None,
            "sale_to": d["other"] if d is not None else None,
            "sale_internal": bool(d["internal"]) if d is not None else None,
            "sale_farm_or_acad": bool(d["farm_or_academy"]) if d is not None else None,
        })
s = pd.DataFrame(out)
s["sold"] = s["sale_start"].notna()
s["hold_years"] = (s["sale_start"] - s["acq_start"]).clip(lower=1)

pos_both = s["sold"] & (s["acq_fee_m"] > 0) & (s["sale_fee_m"] > 0)
s["markup"] = s["sale_fee_m"] / s["acq_fee_m"]
s.loc[~pos_both, "markup"] = float("nan")
for n in (5, 3):
    book = s["acq_fee_m"] * (1 - (s["hold_years"] / n).clip(upper=1))
    s[f"book_profit_{n}y_m"] = s["sale_fee_m"] - book
    s.loc[~(s["sold"] & s["acq_fee_m"].notna() & s["sale_fee_m"].notna()), f"book_profit_{n}y_m"] = float("nan")

log.append(f"spells: {len(s)}; sold: {int(s['sold'].sum())}; markup-eligible (both fees > 0): {int(pos_both.sum())}")
log.append("markup-eligible by sale type:\n" + pos_both.groupby([s["mco"], s["sale_internal"]]).sum().to_string())
s.to_csv(os.path.join(ROOT, "data", DATA, "spells.csv"), index=False)
open(os.path.join(ROOT, OUT, "spells_log.txt"), "w").write("\n".join(log) + "\n")
print("\n".join(log))
