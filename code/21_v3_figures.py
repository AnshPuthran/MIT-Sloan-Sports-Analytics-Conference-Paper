"""21_v3_figures.py: figures for the v3 paper (club outcomes around MCO membership, then the extended network results)."""
import os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "output", "figures"); os.makedirs(FIG, exist_ok=True)
TAB = os.path.join(ROOT, "output", "tables"); EXT = os.path.join(ROOT, "output_ext", "tables")
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans", "figure.dpi": 120})
BLUE, GREY, ORANGE, DARK = "#1f5fa8", "#9aa5b1", "#c8501e", "#555555"
def save(fig, name):
    fig.tight_layout(); fig.savefig(os.path.join(FIG, name + ".png"), dpi=300); fig.savefig(os.path.join(FIG, name + ".pdf")); plt.close(fig)
# remove superseded ML-branch figures so numbering stays clean
for f in os.listdir(FIG):
    if f.startswith(("fig1_", "fig2_", "fig3_", "fig4_", "fig5_", "fig6_", "fig7_", "fig8_")): os.remove(os.path.join(FIG, f))

# ---- Fig 1: the three phases ----
P = pd.read_csv(os.path.join(ROOT, "data", "tm", "club_season_panel.csv"))
P = P[P.phase.isin(["pre", "during", "post"])]
order = ["pre", "during", "post"]; lab = ["Before", "During", "After"]
fig, ax = plt.subplots(1, 3, figsize=(10, 3.4))
for a, (v, t, fmt) in zip(ax, [("rank_pct", "A. League finish percentile (1 = champion)", "{:.2f}"), ("ppg", "B. Points per game", "{:.2f}"), ("spend_m", "C. Transfer spending per season (EUR m)", "{:.1f}")]):
    g = P.groupby("phase")[v]; m = g.mean().reindex(order); n = g.count().reindex(order); se = (g.std() / np.sqrt(g.count())).reindex(order)
    a.bar(lab, m, yerr=1.96 * se, color=[GREY, BLUE, ORANGE], capsize=3)
    if v == "spend_m": a.plot(lab, g.median().reindex(order), "k_", ms=18, label="median"); a.legend(frameon=False, fontsize=8)
    for i, p in enumerate(order): a.text(i, 0, f"n={int(n[p])}", ha="center", va="bottom", fontsize=7.5, color="white" if v != "spend_m" else "black")
    a.set_title(t, fontsize=9, loc="left")
save(fig, "fig1_phases")

# ---- Fig 2: event-study profile ----
EP = pd.read_csv(os.path.join(TAB, "did_event_profile.csv"))
fig, ax = plt.subplots(2, 2, figsize=(9, 6))
for a, (v, t) in zip(ax.ravel(), [("ppg", "A. Points per game"), ("rank_pct", "B. League finish percentile"), ("tier_n", "C. League tier (lower = higher division)"), ("spend_m", "D. Transfer spending (EUR m)")]):
    d = EP[EP["var"] == v]
    a.axvspan(-0.5, 6.5, color=GREY, alpha=0.12); a.axhline(0, color=DARK, lw=0.8, ls="--")
    a.errorbar(d.k, d.gap_vs_base, yerr=[d.gap_vs_base - d.ci_low, d.ci_high - d.gap_vs_base], fmt="o-", color=BLUE, capsize=2, ms=4)
    a.set_title(t, fontsize=9.5, loc="left"); a.set_xlabel("Seasons since the club joined an MCO (0 = first season)", fontsize=8.5)
    a.set_ylabel("Gap to matched clubs vs. seasons -1 and -2", fontsize=8)
save(fig, "fig2_event_profile")

# ---- Fig 3: DiD and heterogeneity ----
M = pd.read_csv(os.path.join(TAB, "did_main.csv")); H = pd.read_csv(os.path.join(TAB, "did_heterogeneity.csv"))
fig, ax = plt.subplots(1, 3, figsize=(11, 3.6))
for a, (lbl, t, un) in zip(ax, [("points per game", "A. Points per game", ""), ("league finish percentile", "B. League finish percentile", ""), ("spend (EUR m)", "C. Spending (EUR m)", "")]):
    rows = [("All clubs (n=%d)" % int(M[M.outcome == lbl].clubs.iloc[0]), *M[M.outcome == lbl][["mean_did", "ci_low", "ci_high"]].iloc[0])]
    h = H[H.outcome == lbl]
    for _, r in h.iterrows():
        nm = {"True": "Top tier at entry", "False": "Lower tier at entry"}.get(r.group, r.group) if r.split == "top_tier_at_entry" else r.group.capitalize()
        rows.append((f"{nm} ({int(r.clubs)})", r.mean_did, r.ci_low, r.ci_high))
    y = np.arange(len(rows))[::-1]
    a.errorbar([r[1] for r in rows], y, xerr=[[r[1] - r[2] for r in rows], [r[3] - r[1] for r in rows]], fmt="o", color=BLUE, capsize=3)
    a.axvline(0, color=DARK, lw=0.8, ls="--"); a.set_yticks(y); a.set_yticklabels([r[0] for r in rows], fontsize=7.5); a.set_title(t, fontsize=9.5, loc="left")
    a.set_xlabel("Change vs matched clubs", fontsize=8.5)
save(fig, "fig3_did_forest")

# ---- Fig 4: leaving ----
X = pd.read_csv(os.path.join(TAB, "exit_cases.csv")).dropna(subset=["ppg_did"]).sort_values("ppg_did")
fig, ax = plt.subplots(figsize=(6.2, 3.2))
ax.barh(X.club + " (" + X.exit.astype(int).astype(str) + ")", X.ppg_did, color=[ORANGE if v < 0 else BLUE for v in X.ppg_did])
ax.axvline(0, color=DARK, lw=0.8); ax.set_xlabel("Change in points per game after leaving, vs matched clubs (3 seasons before and after)", fontsize=8)
ax.set_title("Clubs that left an MCO", fontsize=10, loc="left")
save(fig, "fig4_exit")

# ---- Fig 5: dyad model (extended) ----
perm = pd.read_csv(os.path.join(EXT, "dyad_permutation.csv")).perm_irr; ppml = pd.read_csv(os.path.join(EXT, "dyad_ppml.csv"))
fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.5), gridspec_kw={"width_ratios": [1.15, 1]})
a = ax[0]; y = np.arange(len(ppml))[::-1]
a.errorbar(ppml.IRR, y, xerr=[ppml.IRR - ppml.ci_low, ppml.ci_high - ppml.IRR], fmt="o", color=BLUE, capsize=3)
a.axvline(1, color=DARK, lw=0.8, ls="--"); a.set_xscale("log"); a.set_yticks(y); a.set_yticklabels(ppml.spec, fontsize=8)
a.set_xlabel("Incidence-rate ratio, same-owner pair (log scale)"); a.set_title("A. Same-owner pairs trade far more often", fontsize=9.5, loc="left")
b = ax[1]; b.hist(np.log10(perm), bins=25, color=GREY); obs = ppml.IRR.iloc[0]
b.axvline(np.log10(obs), color=ORANGE, lw=2); b.text(np.log10(obs) - 0.03, b.get_ylim()[1] * 0.9, f"observed {obs:.0f}x", color=ORANGE, ha="right", fontsize=8)
b.set_xlabel("log10 IRR when owner labels are shuffled"); b.set_ylabel("Draws"); b.set_title("B. Shuffled-label null", fontsize=9.5, loc="left")
save(fig, "fig5_dyad_model")

# ---- Fig 6: network event study (extended) ----
es = pd.read_csv(os.path.join(EXT, "event_study_coefs.csv")); xs = {"m4plus": -4, "m3": -3, "m2": -2, "p0": 0, "p1": 1, "p2": 2, "p3": 3, "p4plus": 4}
es["x"] = es.event_time.map(xs)
fig, ax = plt.subplots(figsize=(6.2, 3.5))
ax.errorbar(es.x, es.IRR, yerr=[es.IRR - es.ci_low, es.ci_high - es.IRR], fmt="o", color=BLUE, capsize=3)
ax.plot([-1], [1], "o", color=DARK, mfc="white"); ax.axhline(1, color=DARK, lw=0.8, ls="--"); ax.axvspan(-0.5, 5, color=GREY, alpha=0.12)
ax.set_yscale("log"); ax.set_xticks(range(-4, 5)); ax.set_xticklabels(["<=-4", "-3", "-2", "-1", "0", "1", "2", "3", ">=4"])
ax.set_xlabel("Seasons since both clubs came under one owner (-1 = reference)"); ax.set_ylabel("Moves between the pair, IRR (log)")
ax.set_title("Trade between two clubs rises when they share an owner", fontsize=10, loc="left")
save(fig, "fig6_network_event_study")

# ---- Fig 7: loans (extended) ----
U = pd.read_csv(os.path.join(EXT, "loans_unadjusted.csv")); G = pd.read_csv(os.path.join(EXT, "loanml_flag_gain.csv"))
fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.4), gridspec_kw={"width_ratios": [1.1, 1]})
a = ax[0]; x = np.arange(len(U)); w = 0.38
a.bar(x - w / 2, U.share_sister * 100, w, color=BLUE, label="Sister-club loans (n=80)"); a.bar(x + w / 2, U.share_outside * 100, w, color=GREY, label="Outside loans (n=6,683)")
a.set_xticks(x); a.set_xticklabels(["Stay", "Sold", "Released", "Loaned again"], fontsize=8.5); a.set_ylabel("% of completed loans"); a.legend(frameon=False, fontsize=8)
a.set_title("A. What happens after the loan", fontsize=9.5, loc="left")
b = ax[1]; y = np.arange(len(G))[::-1]
b.errorbar(G.logloss_gain, y, xerr=[G.logloss_gain - G.gain_ci_low, G.gain_ci_high - G.logloss_gain], fmt="o", color=BLUE, capsize=3)
b.axvline(0, color=DARK, lw=0.8, ls="--"); b.set_yticks(y); b.set_yticklabels(G.model, fontsize=8); b.set_xlabel("Held-out log-loss gain from adding the sister flag", fontsize=8.5)
b.set_title("B. The flag adds almost nothing", fontsize=9.5, loc="left")
save(fig, "fig7_loans")
print("figures done")
