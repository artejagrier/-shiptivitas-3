#!/usr/bin/env python3
"""
generate_charts.py
Generates all analytics charts for the Shiptivitas Task 3 submission.
Run from the repository root:
    analytics/.venv/bin/python3 analytics/scripts/generate_charts.py
"""
import sqlite3
import csv
import os
import sys
from datetime import datetime, date

# Optional imports — fail fast with a clear message
try:
    import matplotlib
    matplotlib.use("Agg")  # non-interactive backend
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    import matplotlib.patches as mpatches
    from matplotlib.ticker import MaxNLocator
    import pandas as pd
except ImportError as exc:
    sys.exit(f"Missing dependency: {exc}\nRun: analytics/.venv/bin/pip install matplotlib pandas")

# ── Paths ────────────────────────────────────────────────────────────────────
SCRIPT_DIR   = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT    = os.path.dirname(os.path.dirname(SCRIPT_DIR))
DB_PATH      = os.path.join(REPO_ROOT, "shiptivity.db")
RESULTS_DIR  = os.path.join(REPO_ROOT, "analytics", "results")
CHARTS_DIR   = os.path.join(REPO_ROOT, "analytics", "charts")
os.makedirs(CHARTS_DIR, exist_ok=True)

RELEASE_DATE = date(2018, 6, 2)
COLOR_BEFORE  = "#4A90D9"
COLOR_AFTER   = "#E8773B"
COLOR_RELEASE = "#D63B3B"
COLOR_GRID    = "#EEEEEE"
BRAND_COLOR   = "#2C3E50"

STYLE = {
    "figure.facecolor": "white",
    "axes.facecolor":   "white",
    "axes.grid":        True,
    "grid.color":       COLOR_GRID,
    "grid.linewidth":   0.8,
    "font.family":      "sans-serif",
    "axes.spines.top":  False,
    "axes.spines.right":False,
}

# ── Load data from DB ─────────────────────────────────────────────────────────
def load_dau():
    con = sqlite3.connect(DB_PATH)
    rows = con.execute(
        "SELECT date(login_timestamp,'unixepoch') AS d, COUNT(DISTINCT user_id) AS dau "
        "FROM login_history GROUP BY d ORDER BY d"
    ).fetchall()
    con.close()
    dates = [datetime.strptime(r[0], "%Y-%m-%d").date() for r in rows]
    daus  = [r[1] for r in rows]
    return dates, daus

def load_comparison():
    path = os.path.join(RESULTS_DIR, "before_after_comparison.csv")
    with open(path) as f:
        reader = csv.DictReader(f)
        row = next(reader)
    return {
        "before": float(row["avg_dau_before"]),
        "after":  float(row["avg_dau_after"]),
        "diff":   float(row["absolute_difference"]),
        "pct":    float(row["pct_change"]),
        "days_before": int(row["observed_days_before"]),
        "days_after":  int(row["observed_days_after"]),
    }

def load_status_changes():
    con = sqlite3.connect(DB_PATH)
    rows = con.execute(
        "SELECT date(timestamp,'unixepoch') AS d, COUNT(*) AS cnt "
        "FROM card_change_history "
        "WHERE oldStatus IS NOT NULL AND oldStatus != '' "
        "GROUP BY d ORDER BY d"
    ).fetchall()
    con.close()
    dates = [datetime.strptime(r[0], "%Y-%m-%d").date() for r in rows]
    counts = [r[1] for r in rows]
    return dates, counts

def load_transition_breakdown():
    con = sqlite3.connect(DB_PATH)
    rows = con.execute(
        "SELECT date(timestamp,'unixepoch') AS d, "
        "       oldStatus || '→' || newStatus AS transition, "
        "       COUNT(*) AS cnt "
        "FROM card_change_history "
        "WHERE oldStatus IS NOT NULL AND oldStatus != '' "
        "GROUP BY d, transition ORDER BY d"
    ).fetchall()
    con.close()
    return rows

# ── Chart 1 — Daily Active Users Timeline ────────────────────────────────────
def chart_dau_timeline(dates, daus):
    with plt.style.context(STYLE):
        fig, ax = plt.subplots(figsize=(14, 5.5))

        before_x = [d for d in dates if d < RELEASE_DATE]
        before_y = [daus[i] for i, d in enumerate(dates) if d < RELEASE_DATE]
        after_x  = [d for d in dates if d > RELEASE_DATE]
        after_y  = [daus[i] for i, d in enumerate(dates) if d > RELEASE_DATE]
        release_y = [daus[i] for i, d in enumerate(dates) if d == RELEASE_DATE]

        ax.plot(before_x, before_y, color=COLOR_BEFORE, linewidth=1.4,
                label=f"Before release (avg {sum(before_y)/len(before_y):.1f} DAU/day)")
        ax.plot(after_x, after_y, color=COLOR_AFTER, linewidth=1.4,
                label=f"After release (avg {sum(after_y)/len(after_y):.1f} DAU/day)")
        if release_y:
            ax.scatter([RELEASE_DATE], release_y, color=COLOR_RELEASE, zorder=5, s=60)

        ax.axvline(RELEASE_DATE, color=COLOR_RELEASE, linestyle="--", linewidth=1.5,
                   label=f"Kanban release: {RELEASE_DATE}")

        # 7-day rolling average on full series
        df = pd.DataFrame({"date": dates, "dau": daus}).set_index("date")
        df["roll7"] = df["dau"].rolling(7, min_periods=1).mean()
        ax.plot(df.index, df["roll7"], color=BRAND_COLOR, linewidth=1.0,
                linestyle=":", alpha=0.7, label="7-day rolling avg")

        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
        ax.xaxis.set_major_locator(mdates.MonthLocator())
        plt.xticks(rotation=35, ha="right", fontsize=9)
        ax.set_xlabel("Date (UTC)", fontsize=10)
        ax.set_ylabel("Daily Active Users (distinct)", fontsize=10)
        ax.set_title("Shiptivitas — Daily Active Users Before and After Kanban Feature Release",
                     fontsize=13, fontweight="bold", pad=14)
        ax.legend(fontsize=9, framealpha=0.9)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))

        fig.tight_layout()
        path = os.path.join(CHARTS_DIR, "daily_active_users.png")
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print(f"  Saved: {path}")

# ── Chart 2 — Before / After Bar Comparison ──────────────────────────────────
def chart_before_after(cmp):
    with plt.style.context(STYLE):
        fig, ax = plt.subplots(figsize=(7, 5.5))

        labels  = [f"Before\n({cmp['days_before']} days)", f"After\n({cmp['days_after']} days)"]
        values  = [cmp["before"], cmp["after"]]
        colors  = [COLOR_BEFORE, COLOR_AFTER]
        bars    = ax.bar(labels, values, color=colors, width=0.45, edgecolor="white",
                         linewidth=1.2)

        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 0.15,
                    f"{val:.2f}", ha="center", va="bottom", fontsize=12, fontweight="bold")

        ax.text(0.5, 0.92,
                f"+{cmp['pct']:.1f}% change  (+{cmp['diff']:.2f} DAU/day)",
                transform=ax.transAxes, ha="center", fontsize=11,
                color=COLOR_RELEASE, fontweight="bold")

        ax.set_ylabel("Average Daily Active Users", fontsize=10)
        ax.set_title("Average DAU: Before vs After Kanban Feature Release",
                     fontsize=12, fontweight="bold", pad=14)
        ax.set_ylim(0, max(values) * 1.25)

        fig.tight_layout()
        path = os.path.join(CHARTS_DIR, "before_after_comparison.png")
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print(f"  Saved: {path}")

# ── Chart 3 — Daily Card Status Changes ──────────────────────────────────────
def chart_card_status_changes(sc_dates, sc_counts, transition_rows):
    with plt.style.context(STYLE):
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 9), sharex=False)

        # ── Panel A: stacked bar by transition type
        trans_map = {
            "backlog→in-progress": "#4A90D9",
            "in-progress→complete": "#2ECC71",
            "in-progress→backlog":  "#E74C3C",
            "complete→in-progress": "#F39C12",
        }
        df_t = pd.DataFrame(transition_rows, columns=["date", "transition", "count"])
        df_t["date"] = pd.to_datetime(df_t["date"])
        pivot = df_t.pivot_table(index="date", columns="transition",
                                  values="count", aggfunc="sum", fill_value=0)

        for col in trans_map:
            if col in pivot.columns:
                ax1.bar(pivot.index, pivot[col], label=col,
                        color=trans_map[col], alpha=0.85, width=1.0,
                        bottom=pivot[[c for c in trans_map if c in pivot.columns
                                      and list(trans_map.keys()).index(c) <
                                      list(trans_map.keys()).index(col)]].sum(axis=1)
                               if list(trans_map.keys()).index(col) > 0 else 0)

        ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
        ax1.xaxis.set_major_locator(mdates.MonthLocator())
        plt.setp(ax1.get_xticklabels(), rotation=30, ha="right", fontsize=8)
        ax1.set_ylabel("Status Changes", fontsize=10)
        ax1.set_title("Daily Card Status Changes by Transition Type", fontsize=11,
                       fontweight="bold")
        ax1.legend(fontsize=8, framealpha=0.9, loc="upper left")
        ax1.yaxis.set_major_locator(MaxNLocator(integer=True))

        # ── Panel B: 14-day rolling total
        df_daily = pd.DataFrame({"date": pd.to_datetime(sc_dates), "count": sc_counts})
        df_daily = df_daily.set_index("date").sort_index()
        full_idx = pd.date_range(df_daily.index.min(), df_daily.index.max(), freq="D")
        df_daily = df_daily.reindex(full_idx, fill_value=0)
        df_daily["roll14"] = df_daily["count"].rolling(14, min_periods=1).mean()

        ax2.bar(df_daily.index, df_daily["count"], color="#95A5A6",
                alpha=0.4, width=1.0, label="Daily total")
        ax2.plot(df_daily.index, df_daily["roll14"], color=BRAND_COLOR,
                 linewidth=1.6, label="14-day rolling avg")

        ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
        ax2.xaxis.set_major_locator(mdates.MonthLocator())
        plt.setp(ax2.get_xticklabels(), rotation=30, ha="right", fontsize=8)
        ax2.set_xlabel("Date (UTC)", fontsize=10)
        ax2.set_ylabel("Status Changes", fontsize=10)
        ax2.set_title("Daily Card Status Changes — Total with 14-Day Rolling Average",
                       fontsize=11, fontweight="bold")
        ax2.legend(fontsize=9)
        ax2.yaxis.set_major_locator(MaxNLocator(integer=True))

        fig.suptitle("Shiptivitas — Card Status Changes Over Time",
                     fontsize=13, fontweight="bold", y=1.01)
        fig.tight_layout()
        path = os.path.join(CHARTS_DIR, "card_status_changes.png")
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print(f"  Saved: {path}")

# ── Chart 4 — Monthly DAU trend (post-release) ───────────────────────────────
def chart_monthly_dau(dates, daus):
    with plt.style.context(STYLE):
        df = pd.DataFrame({"date": pd.to_datetime(dates), "dau": daus})
        df = df[df["date"].dt.date > RELEASE_DATE]
        monthly = df.groupby(df["date"].dt.to_period("M"))["dau"].mean().reset_index()
        monthly["date"] = monthly["date"].dt.to_timestamp()

        fig, ax = plt.subplots(figsize=(10, 4.5))
        ax.bar(monthly["date"], monthly["dau"], color=COLOR_AFTER,
               width=20, alpha=0.85, edgecolor="white")
        ax.plot(monthly["date"], monthly["dau"], color=BRAND_COLOR,
                linewidth=1.5, marker="o", markersize=5)

        for _, row in monthly.iterrows():
            ax.text(row["date"], row["dau"] + 0.15, f"{row['dau']:.1f}",
                    ha="center", va="bottom", fontsize=8)

        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
        plt.xticks(rotation=30, ha="right", fontsize=9)
        ax.set_ylabel("Avg Daily Active Users", fontsize=10)
        ax.set_title("Monthly Average DAU — Post Kanban Release",
                     fontsize=12, fontweight="bold", pad=12)
        ax.set_ylim(0, monthly["dau"].max() * 1.25)
        fig.tight_layout()
        path = os.path.join(CHARTS_DIR, "monthly_dau_post_release.png")
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print(f"  Saved: {path}")

# ── Main ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Generating Shiptivitas analytics charts...")
    dates, daus       = load_dau()
    cmp               = load_comparison()
    sc_dates, sc_counts = load_status_changes()
    trans_rows        = load_transition_breakdown()

    chart_dau_timeline(dates, daus)
    chart_before_after(cmp)
    chart_card_status_changes(sc_dates, sc_counts, trans_rows)
    chart_monthly_dau(dates, daus)
    print("Done. Charts saved to analytics/charts/")
