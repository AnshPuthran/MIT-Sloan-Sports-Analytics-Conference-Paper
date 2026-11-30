"""08_dyads.py: do shared owners trade with each other more than other tracked clubs do?

Design (fixed before looking at results):
  * Risk set = all pairs of the 24 tracked clubs (276 pairs).  Every move between two
    tracked clubs is in the data, so zeros are real zeros.
  * Unit = pair x season, 2000-2025 (2026 is a partial season), from the later of the
    two clubs' first covered season.
  * Outcome = number of loans + permanent transfers + free moves between the pair.
  * Treatment = same_owner_t: both clubs are in the same ownership group in season t
    (entry/exit seasons come from the source 'period' flag).
  * Poisson pseudo-ML (PPML), SEs clustered by pair; controls: both clubs owned (any
    group), same country, log activity of each club, season effects.
  * Robustness: drop academy/farm pairs; pair fixed effects; leave one group out;
    permutation of group labels across clubs (keeps group sizes and entry dates);
    gradient boosting (grouped CV) with and without the same-owner flag.
Outputs: output/tables/dyad_*.csv, output/dyad_summary.txt, data/clean/dyad_panel.csv
"""
import itertools
import os
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score, log_loss
from sklearn.model_selection import GroupShuffleSplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("MCO_DATA", "clean"); OUT = "output" if DATA == "clean" else "output_" + DATA
os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
TAB = os.path.join(ROOT, OUT, "tables"); os.makedirs(TAB, exist_ok=True)
lines = []
def say(x=""):
    print(x); lines.append(str(x))

rows = pd.read_csv(os.path.join(ROOT, "data", DATA, "moves_rows.csv"))
uniq = pd.read_csv(os.path.join(ROOT, "data", DATA, "moves_unique.csv"))

# ---- club table ----
clubs = rows.groupby("club_id").agg(club=("club", "first"), mco=("mco", "first"), nation=("nation", "first"),
                                    cov0=("start", "min")).reset_index()
per = rows[rows.period == "MCO"].groupby("club_id")["start"].min().rename("entry")
post = rows[rows.period == "Post-MCO"].groupby("club_id")["start"].min().rename("exit_")
clubs = clubs.merge(per, on="club_id", how="left").merge(post, on="club_id", how="left")
clubs["exit_"] = clubs["exit_"].fillna(9999)
ids = clubs.club_id.tolist()
farm_pairs = {frozenset({"FC Liefering", "Red Bull Salzburg"}), frozenset({"Red Bull Bragantino II", "Red Bull Bragantino"})}
clubs.to_csv(os.path.join(TAB, "dyad_club_table.csv"), index=False)

# ---- moves among tracked clubs ----
KINDS = ["Loan", "Permanent", "Permanent (undisclosed)", "Free"]
mv = uniq[uniq.other_id.isin(ids) & uniq.kind.isin(KINDS) & (uniq.start <= 2025) & (uniq.start >= 2000)].copy()
mv["a"] = np.minimum(mv.club_id, mv.other_id); mv["b"] = np.maximum(mv.club_id, mv.other_id)
cnt = mv.groupby(["a", "b", "start"]).size().rename("moves").reset_index()

# club-season activity: all unique moves (any counterparty, excl. returns/youth/other)
act = uniq[uniq.kind.isin(KINDS)].groupby(["club_id", "start"]).size().rename("n").reset_index()
# moves where both sheets exist are mirrored-deduped, so count activity from row level for fairness
actr = rows[rows.kind.isin(KINDS)].groupby(["club_id", "start"]).size().rename("n").reset_index()
A = actr.set_index(["club_id", "start"])["n"]

# ownership spells: (owner label, first season, first season after the spell); from owner_spells.csv if present, else one spell per club
_sp = os.path.join(ROOT, "data", DATA, "owner_spells.csv")
if os.path.exists(_sp):
    _s = pd.read_csv(_sp); SPELLS = {c: [[o, int(a), int(u)] for o, a, u in g[["owner_short", "spell_start", "spell_end"]].values] for c, g in _s.groupby("club_id")}
else:
    SPELLS = {r.club_id: [[r.mco, int(r.entry), int(r.exit_)]] for r in clubs.itertuples() if pd.notna(r.entry)}
SEASONS = range(2000, 2026)
def owner_table(spells):
    """(club, season) -> frozenset of owners"""
    return {(c, t): frozenset(o for o, a, u in sp if a <= t < u) for c, sp in spells.items() for t in SEASONS}

def build_panel(spells):
    """spells: dict club_id -> [[owner, start, end], ...]; returns pair-season panel."""
    cl = clubs.set_index("club_id"); own = owner_table(spells); empty = frozenset()
    recs = []
    for i, j in itertools.combinations(sorted(ids), 2):
        t0 = max(2000, int(cl.loc[i, "cov0"]), int(cl.loc[j, "cov0"]))
        for t in range(t0, 2026):
            oi, oj = own.get((i, t), empty), own.get((j, t), empty)
            recs.append((i, j, t, bool(oi and oj), bool(oi & oj)))
    return pd.DataFrame(recs, columns=["a", "b", "start", "both_owned", "same_owner"])

base_groups = clubs.set_index("club_id")["mco"].to_dict()
panel = build_panel(SPELLS)
panel = panel.merge(cnt, on=["a", "b", "start"], how="left").fillna({"moves": 0})
cl = clubs.set_index("club_id")
panel["country_a"] = panel.a.map(cl.nation); panel["country_b"] = panel.b.map(cl.nation)
panel["same_country"] = (panel.country_a == panel.country_b).astype(int)
na = np.array([A.get((i, t), 0) for i, t in zip(panel.a, panel.start)])
nb = np.array([A.get((i, t), 0) for i, t in zip(panel.b, panel.start)])
panel["log_lo"] = np.log1p(np.minimum(na, nb)); panel["log_hi"] = np.log1p(np.maximum(na, nb))
panel["pair"] = panel.a.astype(str) + "_" + panel.b.astype(str)
panel["name_a"] = panel.a.map(cl.club); panel["name_b"] = panel.b.map(cl.club)
panel["farm_pair"] = [frozenset({x, y}) in farm_pairs for x, y in zip(panel.name_a, panel.name_b)]
panel["both_owned"] = panel.both_owned.astype(int); panel["same_owner"] = panel.same_owner.astype(int)
panel.to_csv(os.path.join(ROOT, "data", DATA, "dyad_panel.csv"), index=False)

say("== Dyad panel ==")
say(f"pairs={panel.pair.nunique()}  pair-seasons={len(panel)}  moves={int(panel.moves.sum())}")
d = panel.groupby("same_owner").agg(pair_seasons=("moves", "size"), moves=("moves", "sum"), pairs_with_move=("pair", lambda s: s[panel.loc[s.index, "moves"] > 0].nunique()))
d["moves_per_100_pair_seasons"] = 100 * d.moves / d.pair_seasons
say(d.round(2).to_string())
d2 = panel[panel.both_owned == 1].groupby("same_owner").agg(pair_seasons=("moves", "size"), moves=("moves", "sum"))
d2["moves_per_100_pair_seasons"] = 100 * d2.moves / d2.pair_seasons
say("\nBoth clubs owned (any group) in that season:"); say(d2.round(2).to_string())
d.to_csv(os.path.join(TAB, "dyad_descriptives.csv"))

# ---- PPML ----
def ppml(df, formula):
    m = smf.glm(formula, data=df, family=sm.families.Poisson()).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(df["pair"])[0]})
    return m

F = "moves ~ same_owner + both_owned + same_country + log_lo + log_hi + C(start)"
specs = {}
specs["M1 baseline"] = (panel, F)
specs["M2 drop academy/farm pairs"] = (panel[~panel.farm_pair], F)
specs["M3 only years both owned"] = (panel[panel.both_owned == 1], "moves ~ same_owner + same_country + log_lo + log_hi + C(start)")
specs["M4 drop Red Bull pairs"] = (panel[~(panel.a.map(base_groups).isin(["Red Bull GmbH", "RedBull"]) | panel.b.map(base_groups).isin(["Red Bull GmbH", "RedBull"]))], F)
specs["M5 drop CFG pairs"] = (panel[~(panel.a.map(base_groups).isin(["City Football Group", "CFG"]) | panel.b.map(base_groups).isin(["City Football Group", "CFG"]))], F)
specs["M6 2015 onward"] = (panel[panel.start >= 2015], F)
# pair FE: only pairs with at least one move
pm = panel.groupby("pair").moves.sum(); keep = pm[pm > 0].index
specs["M7 pair fixed effects"] = (panel[panel.pair.isin(keep)], "moves ~ same_owner + both_owned + log_lo + log_hi + C(start) + C(pair)")
res = []
for k, (df, f) in specs.items():
    try:
        m = ppml(df, f)
        ci = m.conf_int().loc["same_owner"]
        res.append({"spec": k, "n_obs": len(df), "moves": int(df.moves.sum()), "IRR": float(np.exp(m.params["same_owner"])),
                    "ci_low": float(np.exp(ci[0])), "ci_high": float(np.exp(ci[1])), "p": float(m.pvalues["same_owner"])})
    except Exception as e:
        res.append({"spec": k, "error": str(e)[:80]})
R = pd.DataFrame(res); say("\n== PPML: incidence-rate ratio for same-owner pairs =="); say(R.round(3).to_string(index=False))
R.to_csv(os.path.join(TAB, "dyad_ppml.csv"), index=False)

# ---- permutation null ----
rng = np.random.default_rng(2028)
obs = float(np.exp(ppml(panel, F).params["same_owner"]))
slots = [(c, k) for c in SPELLS for k in range(len(SPELLS[c]))]
labels = np.array([SPELLS[c][k][0] for c, k in slots])
perm = []
NPERM = int(os.environ.get("MCO_NPERM", 500))
Fq = "moves ~ same_owner + both_owned + same_country + log_lo + log_hi + C(start)"
_e = frozenset()
for _ in range(NPERM):
    sh = rng.permutation(labels)
    ns = {c: [list(x) for x in SPELLS[c]] for c in SPELLS}
    for (c, k), lab in zip(slots, sh): ns[c][k][0] = lab
    own = owner_table(ns)
    pp = panel.copy()
    pp["same_owner"] = [int(bo == 1 and bool(own.get((a, t), _e) & own.get((b, t), _e))) for a, b, t, bo in zip(pp.a, pp.b, pp.start, pp.both_owned)]
    try:
        perm.append(float(np.exp(smf.glm(Fq, data=pp, family=sm.families.Poisson()).fit().params["same_owner"])))
    except Exception:
        pass
perm = np.array(perm)
p_perm = float((np.abs(np.log(perm)) >= abs(np.log(obs))).mean())
say(f"\nPermutation of group labels across clubs ({len(perm)} draws): observed IRR {obs:.2f}; "
    f"null median {np.median(perm):.2f}, 95th pct {np.quantile(perm,.95):.2f}; two-sided p = {p_perm:.3f}")
pd.DataFrame({"perm_irr": perm}).to_csv(os.path.join(TAB, "dyad_permutation.csv"), index=False)
pd.DataFrame([{"observed_irr": obs, "null_median": np.median(perm), "null_p95": np.quantile(perm, .95), "p_perm": p_perm, "draws": len(perm)}]).to_csv(
    os.path.join(TAB, "dyad_permutation_summary.csv"), index=False)

# ---- gradient boosting check (any move in pair-season) ----
panel["y"] = (panel.moves > 0).astype(int)
feat_all = ["same_owner", "both_owned", "same_country", "log_lo", "log_hi", "start"]
feat_no = [c for c in feat_all if c != "same_owner"]
out = []; imps = []
gss = GroupShuffleSplit(n_splits=20, test_size=0.25, random_state=2029)
for k, (tr, te) in enumerate(gss.split(panel, groups=panel.pair)):
    Xtr, Xte = panel.iloc[tr], panel.iloc[te]
    if Xte.y.sum() == 0 or Xtr.y.sum() == 0: continue
    row = {"split": k}
    for lab, feats in (("with", feat_all), ("without", feat_no)):
        clf = HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=150, random_state=k).fit(Xtr[feats], Xtr.y)
        pr = clf.predict_proba(Xte[feats])[:, 1]
        row[f"auc_{lab}"] = roc_auc_score(Xte.y, pr); row[f"logloss_{lab}"] = log_loss(Xte.y, pr)
        if lab == "with":
            pi = permutation_importance(clf, Xte[feats], Xte.y, scoring="roc_auc", n_repeats=5, random_state=k)
            imps.append(dict(zip(feats, pi.importances_mean)))
    out.append(row)
G = pd.DataFrame(out); I = pd.DataFrame(imps)
gb = pd.DataFrame([{"splits": len(G), "auc_with": G.auc_with.mean(), "auc_without": G.auc_without.mean(),
                    "auc_gain": (G.auc_with - G.auc_without).mean(), "auc_gain_sd": (G.auc_with - G.auc_without).std(),
                    "logloss_with": G.logloss_with.mean(), "logloss_without": G.logloss_without.mean(),
                    **{f"perm_imp_{c}": I[c].mean() for c in I.columns}}])
say("\n== Gradient boosting, held-out pairs (20 grouped splits) =="); say(gb.round(4).T.to_string(header=False))
gb.to_csv(os.path.join(TAB, "dyad_gbm.csv"), index=False)
G.to_csv(os.path.join(TAB, "dyad_gbm_splits.csv"), index=False)

# ---- who trades: top sister pairs ----
top = panel.groupby(["name_a", "name_b"]).agg(moves=("moves", "sum"), same_owner_seasons=("same_owner", "sum")).reset_index()
top = top[top.moves > 0].sort_values("moves", ascending=False).head(15)
say("\nTop pairs by moves:"); say(top.to_string(index=False))
top.to_csv(os.path.join(TAB, "dyad_top_pairs.csv"), index=False)

open(os.path.join(ROOT, OUT, "dyad_summary.txt"), "w").write("\n".join(lines) + "\n")
