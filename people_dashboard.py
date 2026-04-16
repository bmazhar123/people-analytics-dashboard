"""
People Analytics Dashboard
==========================
Generates a multi-panel workforce analytics dashboard from synthetic
HR data, covering headcount trends, diversity metrics, compensation
equity, and performance distribution.

This replicates the kind of "single-pane-of-glass" reporting tool
People Analytics teams build to give HR leadership a real-time view
of workforce health.

Usage:
    python people_dashboard.py
    python people_dashboard.py --export pdf    # requires matplotlib PDF backend
"""

import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
import warnings
warnings.filterwarnings("ignore")
import os

np.random.seed(7)
OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Palette ──────────────────────────────────────────────────────────────────
RED    = "#E31937"
DARK   = "#1C1C1E"
MID    = "#3A3A3C"
LIGHT  = "#AEAEB2"
WHITE  = "#FFFFFF"
ACCENT = "#FF6B35"

# ── 1. Generate synthetic workforce data ──────────────────────────────────────

DEPARTMENTS = ["Engineering", "Sales", "Marketing", "People Ops", "Finance", "Design"]
LEVELS      = ["IC1", "IC2", "IC3", "IC4", "Manager", "Director", "VP"]
GENDERS     = ["Male", "Female", "Non-binary / Other"]
ETHNICITY   = ["White", "Asian", "Hispanic", "Black", "Other"]
PERF_BANDS  = ["Exceeds", "Meets", "Partially Meets", "Does Not Meet"]


def generate_workforce(n=600):
    dept_weights = [0.30, 0.20, 0.15, 0.10, 0.15, 0.10]
    dept   = np.random.choice(DEPARTMENTS, n, p=dept_weights)
    level  = np.random.choice(LEVELS, n, p=[0.15, 0.25, 0.25, 0.15, 0.10, 0.07, 0.03])
    gender = np.random.choice(GENDERS,   n, p=[0.52, 0.43, 0.05])
    eth    = np.random.choice(ETHNICITY, n, p=[0.45, 0.25, 0.12, 0.12, 0.06])
    perf   = np.random.choice(PERF_BANDS,n, p=[0.20, 0.55, 0.18, 0.07])

    # Base salary by level
    sal_map = {"IC1": 75e3, "IC2": 95e3, "IC3": 120e3, "IC4": 150e3,
               "Manager": 160e3, "Director": 200e3, "VP": 260e3}
    base = np.array([sal_map[l] for l in level])
    # slight gender gap to detect
    gap = np.where(gender == "Male", 1.0, np.where(gender == "Female", 0.93, 0.96))
    salary = (base * gap * np.random.uniform(0.9, 1.1, n)).astype(int)

    # Tenure 0–12 years
    tenure = np.round(np.random.exponential(3.5, n), 1)
    tenure = np.clip(tenure, 0.1, 12.0)

    # Hire dates spread over 5 years
    today  = pd.Timestamp("2024-12-31")
    deltas = (tenure * 365).astype(int)
    hire_dates = [today - pd.Timedelta(days=int(d)) for d in deltas]

    return pd.DataFrame({
        "employee_id": range(1, n + 1),
        "department":  dept,
        "level":       level,
        "gender":      gender,
        "ethnicity":   eth,
        "performance": perf,
        "salary":      salary,
        "tenure_yrs":  tenure,
        "hire_date":   hire_dates,
    })


# ── 2. Compute KPI cards ──────────────────────────────────────────────────────

def compute_kpis(df):
    return {
        "headcount":      len(df),
        "avg_tenure":     df["tenure_yrs"].mean(),
        "avg_salary":     df["salary"].mean(),
        "pct_exceeds":    100 * (df["performance"] == "Exceeds").mean(),
        "gender_parity":  100 * (df["gender"] == "Female").mean(),
        "new_hires_90d":  int((df["hire_date"] >= pd.Timestamp("2024-10-01")).sum()),
    }


# ── 3. Build dashboard ────────────────────────────────────────────────────────

def build_dashboard(df):
    kpis = compute_kpis(df)

    fig = plt.figure(figsize=(17, 13), facecolor="#F5F5F7")
    gs  = gridspec.GridSpec(4, 3, figure=fig,
                            hspace=0.55, wspace=0.40,
                            top=0.91, bottom=0.06, left=0.06, right=0.97)

    # Title
    fig.text(0.5, 0.96, "People Analytics · Workforce Dashboard",
             ha="center", va="top", fontsize=18, fontweight="bold", color=DARK)
    fig.text(0.5, 0.93, "Snapshot: December 2024",
             ha="center", va="top", fontsize=10, color=LIGHT)

    # ── Row 0: KPI cards ─────────────────────────────────────────────────────
    card_data = [
        ("👥 Headcount",    f"{kpis['headcount']:,}",          "employees"),
        ("📅 Avg Tenure",   f"{kpis['avg_tenure']:.1f} yrs",   "mean across org"),
        ("💰 Avg Salary",   f"${kpis['avg_salary']/1e3:.0f}K", "annualized base"),
    ]
    for col, (label, value, sub) in enumerate(card_data):
        ax = fig.add_subplot(gs[0, col])
        ax.set_facecolor(WHITE)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.axis("off")
        rect = FancyBboxPatch((0.05, 0.05), 0.90, 0.90,
                              boxstyle="round,pad=0.02", linewidth=1.5,
                              edgecolor=LIGHT, facecolor=WHITE)
        ax.add_patch(rect)
        ax.text(0.5, 0.78, label, ha="center", va="center", fontsize=9,
                color=MID, fontweight="bold")
        ax.text(0.5, 0.50, value, ha="center", va="center", fontsize=22,
                color=RED, fontweight="bold")
        ax.text(0.5, 0.22, sub,   ha="center", va="center", fontsize=8, color=LIGHT)

    # ── Row 1: Headcount by dept (bar) + Gender (pie) ─────────────────────────
    ax_dept = fig.add_subplot(gs[1, :2])
    dept_counts = df["department"].value_counts().sort_values(ascending=True)
    bars = ax_dept.barh(dept_counts.index, dept_counts.values, color=RED, alpha=0.85)
    ax_dept.bar_label(bars, padding=4, fontsize=9, color=DARK)
    ax_dept.set_title("Headcount by Department", fontweight="bold", fontsize=10)
    ax_dept.set_facecolor("#FAFAFA")
    ax_dept.tick_params(labelsize=9)
    ax_dept.spines[["top", "right"]].set_visible(False)

    ax_pie = fig.add_subplot(gs[1, 2])
    g_counts = df["gender"].value_counts()
    colors_pie = [RED, MID, LIGHT]
    wedges, _, autotexts = ax_pie.pie(
        g_counts.values, labels=g_counts.index, autopct="%1.0f%%",
        colors=colors_pie, startangle=90, pctdistance=0.75,
        textprops={"fontsize": 8}
    )
    for at in autotexts:
        at.set_color(WHITE); at.set_fontweight("bold")
    ax_pie.set_title("Gender Distribution", fontweight="bold", fontsize=10)

    # ── Row 2: Salary equity (box by gender) + Performance distribution ───────
    ax_sal = fig.add_subplot(gs[2, :2])
    order_dept = df.groupby("department")["salary"].median().sort_values().index
    dept_data  = [df[df["department"] == d]["salary"].values / 1e3 for d in order_dept]
    bp = ax_sal.boxplot(dept_data, vert=False, patch_artist=True,
                        medianprops={"color": RED, "linewidth": 2})
    for patch in bp["boxes"]:
        patch.set_facecolor("#FFE5E9"); patch.set_alpha(0.8)
    ax_sal.set_yticklabels(order_dept, fontsize=9)
    ax_sal.set_xlabel("Salary (K USD)", fontsize=9)
    ax_sal.set_title("Salary Distribution by Department", fontweight="bold", fontsize=10)
    ax_sal.set_facecolor("#FAFAFA")
    ax_sal.spines[["top", "right"]].set_visible(False)

    ax_perf = fig.add_subplot(gs[2, 2])
    perf_order = ["Exceeds", "Meets", "Partially Meets", "Does Not Meet"]
    perf_vals  = df["performance"].value_counts().reindex(perf_order).fillna(0)
    colors_bar = [RED, MID, LIGHT, "#D1D1D6"]
    ax_perf.barh(perf_order[::-1], perf_vals.values[::-1], color=colors_bar[::-1])
    ax_perf.set_title("Performance Bands", fontweight="bold", fontsize=10)
    ax_perf.set_facecolor("#FAFAFA")
    ax_perf.spines[["top", "right"]].set_visible(False)
    ax_perf.tick_params(labelsize=9)

    # ── Row 3: Hiring over time (monthly) + Ethnicity breakdown ─────────────
    ax_time = fig.add_subplot(gs[3, :2])
    df2 = df.copy()
    df2["month"] = df2["hire_date"].dt.to_period("M")
    monthly = df2.groupby("month").size().reset_index(name="hires")
    monthly["month_dt"] = monthly["month"].dt.to_timestamp()
    # smooth with rolling
    monthly["smooth"] = monthly["hires"].rolling(3, center=True, min_periods=1).mean()
    ax_time.fill_between(monthly["month_dt"], monthly["smooth"], alpha=0.2, color=RED)
    ax_time.plot(monthly["month_dt"], monthly["smooth"], color=RED, linewidth=2)
    ax_time.set_title("Monthly Hires (3-Month Rolling Avg)", fontweight="bold", fontsize=10)
    ax_time.set_ylabel("Hires", fontsize=9)
    ax_time.set_facecolor("#FAFAFA")
    ax_time.spines[["top", "right"]].set_visible(False)
    ax_time.tick_params(labelsize=8)

    ax_eth = fig.add_subplot(gs[3, 2])
    eth_counts = df["ethnicity"].value_counts()
    ax_eth.pie(eth_counts.values, labels=eth_counts.index, autopct="%1.0f%%",
               colors=[RED, MID, LIGHT, ACCENT, "#D1D1D6"],
               startangle=90, pctdistance=0.78,
               textprops={"fontsize": 8})
    ax_eth.set_title("Ethnicity Breakdown", fontweight="bold", fontsize=10)

    path = f"{OUTPUT_DIR}/people_dashboard.png"
    plt.savefig(path, dpi=160, bbox_inches="tight")
    plt.close()
    print(f"Dashboard saved to {path}")
    return kpis


# ── 4. Text summary (for README / stakeholder brief) ─────────────────────────

def print_summary(kpis):
    print("\n── Workforce Snapshot ──────────────────────────────────────────")
    print(f"  Headcount       : {kpis['headcount']}")
    print(f"  Avg Tenure      : {kpis['avg_tenure']:.1f} yrs")
    print(f"  Avg Base Salary : ${kpis['avg_salary']/1e3:.0f}K")
    print(f"  % Exceeds Perf  : {kpis['pct_exceeds']:.1f}%")
    print(f"  % Female        : {kpis['gender_parity']:.1f}%")
    print(f"  New Hires (90d) : {kpis['new_hires_90d']}")


# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n",      type=int, default=600, help="Workforce size")
    parser.add_argument("--export", choices=["png", "pdf"], default="png")
    args = parser.parse_args()

    print("Generating workforce data...")
    df = generate_workforce(args.n)

    print("Building dashboard...")
    kpis = build_dashboard(df)
    print_summary(kpis)


if __name__ == "__main__":
    main()
