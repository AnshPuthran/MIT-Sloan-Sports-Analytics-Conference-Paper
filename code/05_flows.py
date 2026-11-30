"""05_flows.py: money flowing between sister clubs, and what happens afterwards.

Part A: net fees paid on internal permanent transfers (fee > 0), per club and pair.
Part B: resale of players a club BOUGHT from a sister club: later outside sale
        fee minus the internal purchase fee ('resale margin').
Input: data/clean/moves_unique.csv, data/clean/spells.csv
Output: output/tables/flows_*.csv, output/flows_summary.txt
"""
import os
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("MCO_DATA", "clean"); OUT = "output" if DATA == "clean" else "output_" + DATA
os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
TAB = os.path.join(ROOT, OUT, "tables"); os.makedirs(TAB, exist_ok=True)
lines = []
def say(x=""):
    print(x); lines.append(str(x))

U = pd.read_csv(os.path.join(ROOT, "data", DATA, "moves_unique.csv"))
idname = U.drop_duplicates("club_id").set_index("club_id")["club"].to_dict()
U["other_name"] = U["other_id"].map(idname).fillna(U["other"])
U["seller"] = np.where(U["dir"] == "Departure", U["club"], U["other_name"])
U["buyer"] = np.where(U["dir"] == "Departure", U["other_name"], U["club"])
P = U[U["internal"] & U["kind"].eq("Permanent") & (U["fee_m"] > 0)].copy()
say(f"internal permanent transfers with a positive fee: {len(P)}; total EUR {P.fee_m.sum():.1f}m")
say(f"internal permanent transfers, all (incl. undisclosed/free): "
    f"{int((U.internal & U.kind.isin(['Permanent','Permanent (undisclosed)','Free'])).sum())}")

paid = P.groupby("buyer")["fee_m"].sum(); recv = P.groupby("seller")["fee_m"].sum()
net = pd.DataFrame({"paid_m": paid, "received_m": recv}).fillna(0)
net["net_paid_m"] = net["paid_m"] - net["received_m"]
net = net.sort_values("net_paid_m", ascending=False)
say("\nA. Net fees paid to sister clubs (positive = net payer), EUR m:"); say(net.round(1).to_string())
net.to_csv(os.path.join(TAB, "flows_net_by_club.csv"))
pair = P.groupby(["seller", "buyer"])["fee_m"].agg(["count", "sum"]).sort_values("sum", ascending=False)
say("\nTop club pairs by value:"); say(pair.head(12).round(1).to_string())
pair.to_csv(os.path.join(TAB, "flows_pairs.csv"))
by_year = P.groupby("start")["fee_m"].agg(["count", "sum"])
by_year.to_csv(os.path.join(TAB, "flows_by_year.csv"))
say("\nInternal fee volume by group (EUR m) vs all disclosed permanent fees paid by that group's clubs:")
allp = U[U["kind"].eq("Permanent") & (U["fee_m"] > 0) & (U["dir"] == "Arrival")]
vol = pd.DataFrame({"internal_m": P.groupby("mco")["fee_m"].sum(), "all_buys_m": allp.groupby("mco")["fee_m"].sum()})
vol["internal_share_pct"] = 100 * vol["internal_m"] / vol["all_buys_m"]
say(vol.round(1).to_string()); vol.to_csv(os.path.join(TAB, "flows_volume_share.csv"))

# Part B: resale
S = pd.read_csv(os.path.join(ROOT, "data", DATA, "spells.csv"))
B = S[S["acq_internal"] & ~S["acq_farm_or_acad"] & (S["acq_fee_m"] > 0) & S["sold"]].copy()
B["resale_margin_m"] = B["sale_fee_m"] - B["acq_fee_m"]
say(f"\nB. Players bought from a sister club (fee>0): {len(B)}; later sold: "
    f"{int(B.sale_fee_m.notna().sum())} with a known fee")
O = B[(B["sale_internal"] == False) & B["sale_fee_m"].notna()]
res = O.groupby("club").agg(n=("player", "size"), paid_internal_m=("acq_fee_m", "sum"),
                            resold_outside_m=("sale_fee_m", "sum"))
res["resale_margin_m"] = res["resold_outside_m"] - res["paid_internal_m"]
res = res.sort_values("resale_margin_m", ascending=False)
say("Resold to OUTSIDE clubs, by the club that bought from the sister club:")
say(res.round(1).to_string()); res.to_csv(os.path.join(TAB, "flows_resale_by_club.csv"))
say("\nLargest individual resales:")
top = O.sort_values("resale_margin_m", ascending=False)[["player", "club", "acq_from", "acq_fee_m", "sale_to", "sale_fee_m", "resale_margin_m"]].head(12)
say(top.round(1).to_string(index=False)); top.to_csv(os.path.join(TAB, "flows_top_resales.csv"), index=False)
say(f"\nTotal: paid internally {O.acq_fee_m.sum():.1f}m, resold outside {O.sale_fee_m.sum():.1f}m, margin {O.resale_margin_m.sum():.1f}m")
say(f"Share of these resales with positive margin: {(O.resale_margin_m > 0).mean():.2f}; median margin {O.resale_margin_m.median():.2f}m")
open(os.path.join(ROOT, OUT, "flows_summary.txt"), "w").write("\n".join(lines) + "\n")
