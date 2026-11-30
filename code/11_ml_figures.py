"""11_ml_figures.py: figures 5-7 for the ML branch (dyad model, event study, loan ML check)."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "output", "figures"); os.makedirs(FIG, exist_ok=True)
TAB = os.path.join(ROOT, "output", "tables")
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "font.family": "DejaVu Sans", "figure.dpi": 120})
C_SIS, C_OUT, C_GREY, C_HI = "#1f5fa8", "#9aa5b1", "#555555", "#c8501e"

def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, name + ".png"), dpi=300); fig.savefig(os.path.join(FIG, name + ".pdf")); plt.close(fig)

# ---- Fig 5: dyad model ----
perm = pd.read_csv(os.path.join(TAB, "dyad_permutation.csv")).perm_irr
ppml = pd.read_csv(os.path.join(TAB, "dyad_ppml.csv"))
desc = pd.read_csv(os.path.join(TAB, "dyad_descriptives.csv"))
fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.5), gridspec_kw={"width_ratios": [1.15, 1]})
a = ax[0]
y = np.arange(len(ppml))[::-1]
a.errorbar(ppml.IRR, y, xerr=[ppml.IRR - ppml.ci_low, ppml.ci_high - ppml.IRR], fmt="o", color=C_SIS, capsize=3)
a.axvline(1, color=C_GREY, lw=0.8, ls="--"); a.set_xscale("log")
a.set_yticks(y); a.set_yticklabels(ppml.spec, fontsize=8)
a.set_xlabel("Incidence-rate ratio, same-owner pair (log scale)")
a.set_title("A. Same-owner pairs trade far more often", fontsize=9.5, loc="left")
b = ax[1]
b.hist(np.log10(perm), bins=30, color=C_OUT)
obs = ppml.IRR.iloc[0]
b.axvline(np.log10(obs), color=C_HI, lw=2); b.text(np.log10(obs), b.get_ylim()[1] * 0.9, f" observed {obs:.0f}x", color=C_HI, ha="right", fontsize=8)
b.set_xlabel("log10 IRR when group labels are shuffled"); b.set_ylabel("Draws")
b.set_title("B. Shuffled-label null", fontsize=9.5, loc="left")
save(fig, "fig5_dyad_model")

# ---- Fig 6: event study ----
es = pd.read_csv(os.path.join(TAB, "event_study_coefs.csv"))
order = ["m4plus", "m3", "m2", "p0", "p1", "p2", "p3", "p4plus"]
xs = {"m4plus": -4, "m3": -3, "m2": -2, "p0": 0, "p1": 1, "p2": 2, "p3": 3, "p4plus": 4}
es["x"] = es.event_time.map(xs)
fig, ax = plt.subplots(figsize=(6.2, 3.5))
ax.errorbar(es.x, es.IRR, yerr=[es.IRR - es.ci_low, es.ci_high - es.IRR], fmt="o", color=C_SIS, capsize=3)
ax.plot([-1], [1], "o", color=C_GREY, mfc="white"); ax.axhline(1, color=C_GREY, lw=0.8, ls="--")
ax.axvspan(-0.5, 5, color=C_OUT, alpha=0.12)
ax.set_yscale("log"); ax.set_xticks(range(-4, 5)); ax.set_xticklabels(["<=-4", "-3", "-2", "-1", "0", "1", "2", "3", ">=4"])
ax.set_xlabel("Seasons since both clubs came under one owner (-1 = reference)"); ax.set_ylabel("Moves between the pair, IRR (log)")
ax.set_title("Trade between two clubs rises when they share an owner", fontsize=10, loc="left")
save(fig, "fig6_event_study")

# ---- Fig 7: loan ML ----
gain = pd.read_csv(os.path.join(TAB, "loanml_flag_gain.csv"))
perf = pd.read_csv(os.path.join(TAB, "loanml_performance.csv"))
imp = pd.read_csv(os.path.join(TAB, "loanml_importance.csv")).set_index("Unnamed: 0")["importance"] if "Unnamed: 0" in pd.read_csv(os.path.join(TAB, "loanml_importance.csv")).columns else pd.read_csv(os.path.join(TAB, "loanml_importance.csv"), index_col=0).iloc[:, 0]
fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.4), gridspec_kw={"width_ratios": [1, 1.1]})
a = ax[0]
y = np.arange(len(gain))[::-1]
a.errorbar(gain.logloss_gain, y, xerr=[gain.logloss_gain - gain.gain_ci_low, gain.gain_ci_high - gain.logloss_gain], fmt="o", color=C_SIS, capsize=3)
a.axvline(0, color=C_GREY, lw=0.8, ls="--"); a.set_yticks(y); a.set_yticklabels(gain.model, fontsize=8)
a.set_xticks([-0.004, 0, 0.004]); a.set_xlabel("Held-out log-loss gain from adding the sister flag", fontsize=8.5); a.set_title("A. The flag adds almost nothing", fontsize=9.5, loc="left")
b = ax[1]
top = pd.concat([imp.sort_values().tail(7), imp[["sister"]]]).groupby(level=0).first().sort_values()
cols = [C_HI if i == "sister" else C_OUT for i in top.index]
b.barh(top.index, top.values, color=cols); b.set_xlabel("Permutation importance (log-loss increase)")
b.set_title("B. Gradient boosting: what predicts the outcome", fontsize=9.5, loc="left")
save(fig, "fig7_loan_ml")
print("figures done")
