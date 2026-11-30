"""10_loan_ml.py: does knowing that a loan is to a sister club help predict what happens next?

Design (fixed in advance): predict the four outcomes of a completed loan (stay, sold,
released, loan_again) from loan and player-contract features, with and without the
sister-club flag.  Splits are grouped by player (no player in both train and test), 40
repeated random splits.  If the flag carries information, held-out log loss falls and AUC
rises when it is added.  Models: regularised multinomial logit, random forest, gradient boosting.
Outputs: output/tables/loanml_*.csv, output/loanml_summary.txt
"""
import os
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("MCO_DATA", "clean"); OUT = "output" if DATA == "clean" else "output_" + DATA
os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
TAB = os.path.join(ROOT, OUT, "tables"); os.makedirs(TAB, exist_ok=True)
lines = []
def say(x=""):
    print(x); lines.append(str(x))

L = pd.read_csv(os.path.join(ROOT, "data", DATA, "loans.csv"))
M = L[L.loan_type.isin(["sister", "outside"])].copy()
M["sister"] = (M.loan_type == "sister").astype(int)
M["log_acq_fee"] = np.log1p(M.acq_fee_m.fillna(0)); M["fee_unknown"] = M.acq_fee_m.isna().astype(int)
M["log_loan_fee"] = np.log1p(M.loan_fee_m.fillna(0))
M["acq_route"] = M.acq_route.replace({"loan_return_in": "other", "loan_in": "other", "unknown": "other"})
M["duration"] = M.return_start - M.loan_start
X = pd.get_dummies(M[["log_acq_fee", "fee_unknown", "log_loan_fee", "loan_start", "duration", "acq_route", "group", "sister"]],
                   columns=["acq_route", "group"], dtype=float)
classes = ["stay", "sold", "released", "loan_again"]
y = M.outcome.map({c: i for i, c in enumerate(classes)}).to_numpy()
g = M.pid.to_numpy()
say(f"loans: {len(M)}  sister: {int(M.sister.sum())}  outcomes: {dict(zip(classes, np.bincount(y)))}")

def models(seed):
    return {
        "multinomial logit (L2)": make_pipeline(StandardScaler(), LogisticRegression(C=0.3, max_iter=2000)),
        "random forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=seed, n_jobs=1),
        "gradient boosting": HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=120, l2_regularization=1.0, random_state=seed),
    }

def mc_auc(yt, pr):
    return float(np.mean([roc_auc_score((yt == k).astype(int), pr[:, k]) for k in range(4) if 0 < (yt == k).sum() < len(yt)]))

gss = GroupShuffleSplit(n_splits=40, test_size=0.25, random_state=2030)
rec = []; imp = []
for k, (tr, te) in enumerate(gss.split(X, y, g)):
    ytr, yte = y[tr], y[te]
    base = np.bincount(ytr, minlength=4) / len(ytr)
    rec.append({"split": k, "model": "prior (no features)", "variant": "-", "logloss": log_loss(yte, np.tile(base, (len(yte), 1)), labels=range(4)), "auc": 0.5,
                "acc": float((yte == base.argmax()).mean())})
    for name in models(k):
        for variant, cols in (("with sister flag", list(X.columns)), ("without", [c for c in X.columns if c != "sister"])):
            mdl = models(k)[name].fit(X.iloc[tr][cols], ytr)
            pr = mdl.predict_proba(X.iloc[te][cols])
            full = np.zeros((len(te), 4)); full[:, mdl.classes_ if hasattr(mdl, "classes_") else mdl[-1].classes_] = pr
            full = np.clip(full, 1e-6, 1); full /= full.sum(1, keepdims=True)
            rec.append({"split": k, "model": name, "variant": variant, "logloss": log_loss(yte, full, labels=range(4)),
                        "auc": mc_auc(yte, full), "acc": float((full.argmax(1) == yte).mean())})
            if name == "gradient boosting" and variant == "with sister flag":
                pi = permutation_importance(mdl, X.iloc[te][cols], yte, scoring="neg_log_loss", n_repeats=3, random_state=k)
                imp.append(dict(zip(cols, pi.importances_mean)))
R = pd.DataFrame(rec)
R.to_csv(os.path.join(TAB, "loanml_splits.csv"), index=False)
summ = R.groupby(["model", "variant"])[["logloss", "auc", "acc"]].mean().round(4)
say("\n== Held-out performance (mean over 40 player-grouped splits) =="); say(summ.to_string())

# paired gain from adding the sister flag
rows = []
rng = np.random.default_rng(2031)
for name in ["multinomial logit (L2)", "random forest", "gradient boosting"]:
    a = R[(R.model == name) & (R.variant == "with sister flag")].set_index("split")
    b = R[(R.model == name) & (R.variant == "without")].set_index("split")
    dl = (b.logloss - a.logloss).to_numpy()      # positive = flag helps
    da = (a.auc - b.auc).to_numpy()
    bs = [rng.choice(dl, len(dl)).mean() for _ in range(5000)]
    rows.append({"model": name, "logloss_gain": dl.mean(), "gain_ci_low": np.quantile(bs, .025), "gain_ci_high": np.quantile(bs, .975),
                 "share_splits_flag_helps": float((dl > 0).mean()), "auc_gain": da.mean()})
G = pd.DataFrame(rows)
say("\n== Gain from adding the sister flag (log loss; positive = better with flag) =="); say(G.round(4).to_string(index=False))
G.to_csv(os.path.join(TAB, "loanml_flag_gain.csv"), index=False)
summ.to_csv(os.path.join(TAB, "loanml_performance.csv"))

I = pd.DataFrame(imp).mean().sort_values(ascending=False)
say("\nGradient boosting permutation importance (held-out log-loss increase):"); say(I.round(4).to_string())
I.rename("importance").to_csv(os.path.join(TAB, "loanml_importance.csv"))

# power note: could any model learn about sister loans with 28 cases?
say(f"\nSister loans available to learn from: {int(M.sister.sum())}  ({M.sister.mean():.1%} of the sample)")
open(os.path.join(ROOT, OUT, "loanml_summary.txt"), "w").write("\n".join(lines) + "\n")
