"""06_figures.py: all paper figures, built from the cleaned data and output tables.
Writes PNG (300 dpi) and PDF to output/figures/.
"""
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
    fig.savefig(os.path.join(FIG, name + ".png"), dpi=300)
    fig.savefig(os.path.join(FIG, name + ".pdf"))
    plt.close(fig)

U = pd.read_csv(os.path.join(ROOT, "data", "clean", "moves_unique.csv"))
RAWN = 12182

# ---- Fig 1: share of moves that are sister-club moves, by group and kind ----
core = U[U["kind"].isin(["Loan", "Permanent", "Permanent (undisclosed)", "Free"])].copy()
core["k"] = core["kind"].replace({"Permanent (undisclosed)": "Permanent", "Permanent": "Permanent"})
groups = {"City Football Group": "CFG", "Red Bull GmbH": "Red Bull", "BlueCo": "BlueCo"}
fig, ax = plt.subplots(figsize=(6.2, 3.4))
w = 0.26
for i, (k, col) in enumerate([("Loan", C_SIS), ("Permanent", C_HI), ("Free", C_GREY)]):
    vals = [100 * core[(core.mco == g) & (core.k == k)]["internal"].mean() for g in groups]
    bars = ax.bar(np.arange(3) + (i - 1) * w, vals, w, label=k, color=col)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.2, f"{v:.1f}", ha="center", fontsize=8)
ax.set_xticks(range(3)); ax.set_xticklabels(groups.values())
ax.set_ylabel("% of moves that are sister-club moves"); ax.legend(frameon=False)
ax.set_title("Sister-club moves are a small share of transfer activity", fontsize=10, loc="left")
save(fig, "fig1_internal_share")

# ---- Fig 2: markup strip plot ----
S = pd.read_csv(os.path.join(ROOT, "data", "clean", "spells.csv"))
S = S[S["sold"] & S["markup"].notna() & ~S["sale_farm_or_acad"].astype(bool)].copy()
S["type"] = np.where(S["sale_internal"].astype(bool), "Sister club", "Outside club")
S["lei"] = (S["club"] == "Red Bull Salzburg") & S["sale_to"].str.contains("Leipzig", na=False) & (S["type"] == "Sister club")
fig, ax = plt.subplots(figsize=(6.2, 3.6))
rng = np.random.default_rng(7)
for y, t in enumerate(["Outside club", "Sister club"]):
    d = S[S.type == t]
    jit = rng.uniform(-0.18, 0.18, len(d))
    colors = np.where(d["lei"], C_HI, C_OUT if t == "Outside club" else C_SIS)
    ax.scatter(d["markup"], y + jit, s=14, c=colors, alpha=0.75, linewidths=0)
    ax.plot([d["markup"].median()] * 2, [y - 0.3, y + 0.3], color="black", lw=2)
    ax.text(d["markup"].median(), y + 0.36, f"median {d['markup'].median():.2f}x (n={len(d)})", ha="center", fontsize=8)
ax.axvline(1, color=C_GREY, ls=":", lw=1)
ax.set_xscale("log"); ax.set_yticks([0, 1]); ax.set_yticklabels(["Outside club", "Sister club"]); ax.set_ylim(-0.5, 1.7)
ax.set_xlabel("Markup: sale fee / acquisition fee (log scale)")
ax.scatter([], [], c=C_HI, s=14, label="Salzburg to Leipzig"); ax.legend(frameon=False, loc="lower right", fontsize=8)
ax.set_title("Sister-club markup is driven by four Salzburg to Leipzig sales", fontsize=10, loc="left")
save(fig, "fig2_markup")

# ---- Fig 3: loan outcomes with Wilson intervals ----
sh = pd.read_csv(os.path.join(TAB, "loans_outcome_counts.csv"), index_col=0)
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h
order = ["stay", "loan_again", "sold", "released"]
labels = ["Stay (no exit\nin return season)", "Loaned\nagain", "Sold", "Released"]
fig, ax = plt.subplots(figsize=(6.4, 3.5))
for j, (t, col, off) in enumerate([("outside", C_OUT, -0.18), ("sister", C_SIS, 0.18)]):
    n = sh.loc[t].sum()
    for i, o in enumerate(order):
        p, lo, hi = wilson(sh.loc[t, o], n)
        ax.errorbar(i + off, 100 * p, yerr=[[100 * (p - lo)], [100 * (hi - p)]], fmt="o", color=col, capsize=3,
                    label=f"{'Sister-club' if t=='sister' else 'Outside'} loans (n={int(n)})" if i == 0 else None)
ax.set_xticks(range(4)); ax.set_xticklabels(labels); ax.set_ylabel("% of completed loans")
ax.legend(frameon=False, fontsize=8)
ax.set_title("What happens after a completed loan (95% Wilson intervals)", fontsize=10, loc="left")
save(fig, "fig3_loan_outcomes")

# ---- Fig 4: net flows ----
net = pd.read_csv(os.path.join(TAB, "flows_net_by_club.csv"), index_col=0)
net = net[net["paid_m"] + net["received_m"] >= 5].sort_values("net_paid_m")
fig, ax = plt.subplots(figsize=(6.2, 3.6))
ax.barh(net.index, net["net_paid_m"], color=[C_HI if v > 0 else C_SIS for v in net["net_paid_m"]])
ax.axvline(0, color="black", lw=0.8); ax.set_xlabel("Net fees paid to sister clubs, EUR m (positive = net payer)")
ax.set_title("Flagships pay; feeder clubs receive", fontsize=10, loc="left")
save(fig, "fig4_net_flows")

# ---- Fig 5: sample funnel ----
rows = pd.read_csv(os.path.join(ROOT, "data", "clean", "moves_rows.csv"))
L = pd.read_csv(os.path.join(ROOT, "data", "clean", "loans.csv"))
sp = pd.read_csv(os.path.join(ROOT, "data", "clean", "spells.csv"))
steps = [("Club-side rows in raw export", RAWN), ("After dropping future-season rows", len(rows)),
         ("Unique moves (mirrors removed)", len(U)),
         ("Sister-club moves (strict)", int(U["internal"].sum())),
         ("Sales with both fees known (markup sample)", int(sp["markup"].notna().sum())),
         ("Completed loans, sister vs outside", int(L["loan_type"].isin(["sister", "outside"]).sum()))]
fig, ax = plt.subplots(figsize=(6.4, 3.3))
ax.barh([s[0] for s in steps][::-1], [s[1] for s in steps][::-1], color=C_SIS)
for i, s in enumerate(steps[::-1]):
    ax.text(s[1] + 150, i, f"{s[1]:,}", va="center", fontsize=8)
ax.set_xlim(0, RAWN * 1.15); ax.set_xlabel("Records")
ax.set_title("From raw export to analysis samples", fontsize=10, loc="left")
save(fig, "fig8_sample_funnel")
print("figures written to", FIG)
