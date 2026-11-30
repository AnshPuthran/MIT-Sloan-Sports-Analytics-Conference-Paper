"""09_event_study.py: what happens to trade between two clubs when they come under one owner?

Design (fixed in advance): pair-level event study on the dyad panel from 08_dyads.py.
  * Treated pairs: two tracked clubs that end up in the same group.  Event time 0 = first
    season both are owned by that group (later of the two entry seasons, from the source 'period' flag).
  * Comparison: never-same-owner pairs of tracked clubs (they pin down season effects).
  * Model: Poisson with pair and season fixed effects, event-time dummies (reference = -1),
    log activity controls, SEs clustered by pair.  Bins: <= -4, -3, -2, 0, 1, 2, 3, >= 4.
  * Summary effect: one post-entry dummy.  Placebo: draw a fake event season for each
    treated pair (from its own observed seasons) 500 times and re-estimate.
Limit: only pairs observed on both sides of event time identify the effect, and the number of
pairs is small, so the result is descriptive.
Outputs: output/tables/event_*.csv, output/event_summary.txt
"""
import os
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("MCO_DATA", "clean"); OUT = "output" if DATA == "clean" else "output_" + DATA
os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
TAB = os.path.join(ROOT, OUT, "tables"); os.makedirs(TAB, exist_ok=True)
lines = []
def say(x=""):
    print(x); lines.append(str(x))

P = pd.read_csv(os.path.join(ROOT, "data", DATA, "dyad_panel.csv"))
CT = pd.read_csv(os.path.join(TAB, "dyad_club_table.csv")).set_index("club_id")
first = P[P.same_owner == 1].groupby("pair").start.min()
P["eventual_sister"] = P.pair.isin(first.index)
P["t_star"] = P.pair.map(first)
T = P[P.eventual_sister & ~P.farm_pair].copy()           # academy/farm pairs excluded (mechanical)
N = P[~P.eventual_sister].copy()
T["e"] = T.start - T.t_star
say("== Event study sample ==")
say(f"treated pairs (excl. academy/farm): {T.pair.nunique()}   never-treated comparison pairs: {N.pair.nunique()}")
obs_pre = T[T.e < 0].groupby("pair").size()
say(f"treated pairs with at least one pre-entry season in the panel: {len(obs_pre)}")
say(f"moves in treated pairs: pre {int(T[T.e<0].moves.sum())}  post {int(T[T.e>=0].moves.sum())}")

def binned(e):
    if e <= -4: return "m4plus"
    if e >= 4: return "p4plus"
    return ("m" if e < 0 else "p") + str(abs(int(e)))
T["ebin"] = T.e.map(binned)
levels = ["m4plus", "m3", "m2", "p0", "p1", "p2", "p3", "p4plus"]
for lv in levels:
    T[lv] = (T.ebin == lv).astype(int)
N_ = N.copy()
for lv in levels: N_[lv] = 0
D = pd.concat([T, N_], ignore_index=True)
D["post"] = (D.e >= 0).astype(int) if "e" in D else 0
D["post"] = D["post"].fillna(0).astype(int)
# keep only pairs with at least one move (pair FE Poisson drops all-zero pairs anyway)
pm = D.groupby("pair").moves.sum(); D = D[D.pair.isin(pm[pm > 0].index)].copy()
say(f"pairs with at least one move (identify the pair-FE model): treated {D[D.eventual_sister].pair.nunique()}, comparison {D[~D.eventual_sister].pair.nunique()}")

def fit(df, rhs):
    return smf.glm(f"moves ~ {rhs} + log_lo + log_hi + C(start) + C(pair)", data=df, family=sm.families.Poisson()).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(df["pair"])[0]})

m = fit(D, " + ".join(levels))
rows = []
for lv in levels:
    ci = m.conf_int().loc[lv]
    rows.append({"event_time": lv, "IRR": float(np.exp(m.params[lv])), "ci_low": float(np.exp(ci[0])), "ci_high": float(np.exp(ci[1])), "p": float(m.pvalues[lv])})
ES = pd.DataFrame(rows); say("\n== Event-time coefficients (IRR vs season -1) =="); say(ES.round(3).to_string(index=False))
ES.to_csv(os.path.join(TAB, "event_study_coefs.csv"), index=False)

m2 = fit(D, "post")
ci = m2.conf_int().loc["post"]
obs = float(np.exp(m2.params["post"]))
say(f"\nPost-entry IRR (single dummy): {obs:.2f}  95% CI [{np.exp(ci[0]):.2f}, {np.exp(ci[1]):.2f}]  p = {m2.pvalues['post']:.3f}")

# placebo: fake event seasons
rng = np.random.default_rng(2032)
tp = D[D.eventual_sister]
pl = []
for _ in range(int(os.environ.get("MCO_NPERM", 500))):
    d = D.copy()
    fake = {p: rng.choice(g.start.to_numpy()) for p, g in tp.groupby("pair")}
    d["post"] = [int(s >= fake[p]) if p in fake else 0 for p, s in zip(d.pair, d.start)]
    try:
        pl.append(float(np.exp(fit(d, "post").params["post"])))
    except Exception:
        pass
pl = np.array(pl)
p_pl = float((np.abs(np.log(pl)) >= abs(np.log(obs))).mean())
say(f"Placebo (random fake entry season per treated pair, {len(pl)} draws): median {np.median(pl):.2f}, 2.5-97.5% [{np.quantile(pl,.025):.2f}, {np.quantile(pl,.975):.2f}]; placebo p = {p_pl:.3f}")
pd.DataFrame([{"post_irr": obs, "ci_low": float(np.exp(ci[0])), "ci_high": float(np.exp(ci[1])), "p": float(m2.pvalues["post"]),
               "placebo_median": float(np.median(pl)), "placebo_p": p_pl, "draws": len(pl),
               "treated_pairs": int(D[D.eventual_sister].pair.nunique())}]).to_csv(os.path.join(TAB, "event_study_summary.csv"), index=False)

# raw descriptives: mean moves per pair-season by event time
raw = T.groupby("ebin").agg(pair_seasons=("moves", "size"), moves=("moves", "sum"), pairs=("pair", "nunique"))
raw["moves_per_pair_season"] = raw.moves / raw.pair_seasons
raw = raw.reindex(levels).dropna(); say("\nRaw moves in treated pairs by event time:"); say(raw.round(3).to_string())
raw.to_csv(os.path.join(TAB, "event_study_raw.csv"))
open(os.path.join(ROOT, OUT, "event_summary.txt"), "w").write("\n".join(lines) + "\n")
