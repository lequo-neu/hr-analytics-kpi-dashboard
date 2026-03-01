import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
import numpy as np

PALETTE = ["#2E75B6", "#ED7D31", "#70AD47", "#FFC000", "#C00000", "#4472C4", "#A9D18E", "#F4B942"]
GRAY = "#595959"


def style_ax(ax, title=None, xlabel=None, ylabel=None):
    ax.set_facecolor("#F7F9FC")
    ax.grid(axis="y", linestyle="--", alpha=0.5, color="#CCCCCC")
    ax.spines[["top", "right"]].set_visible(False)
    if title:
        ax.set_title(title, fontsize=10, fontweight="bold", pad=8)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=9, color=GRAY)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=9, color=GRAY)
    ax.tick_params(labelsize=8.5)


def plot_headcount_trend(headcount_kpi: pd.DataFrame, ax=None):
    if ax is None:
        _, ax = plt.subplots(figsize=(10, 4))
    depts = headcount_kpi["department"].unique()
    for i, dept in enumerate(depts):
        sub = headcount_kpi[headcount_kpi["department"] == dept].sort_values("year")
        ax.plot(sub["year"], sub["headcount"], marker="o", label=dept,
                color=PALETTE[i % len(PALETTE)], linewidth=1.8, markersize=5)
    ax.legend(fontsize=7.5, ncol=2, loc="upper left")
    style_ax(ax, "Headcount Trend by Department (2021-2025)", "Year", "Headcount")
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    return ax


def plot_attrition_heatmap(attrition_kpi: pd.DataFrame, ax=None):
    if ax is None:
        _, ax = plt.subplots(figsize=(10, 4))
    pivot = attrition_kpi.pivot(index="department", columns="year", values="attrition_rate_pct").fillna(0)
    im = ax.imshow(pivot.values, cmap="RdYlGn_r", aspect="auto", vmin=0, vmax=25)
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns, fontsize=8.5)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index, fontsize=8.5)
    for i in range(len(pivot.index)):
        for j in range(len(pivot.columns)):
            ax.text(j, i, f"{pivot.values[i, j]:.1f}%", ha="center", va="center",
                    fontsize=7.5, color="black")
    plt.colorbar(im, ax=ax, label="Attrition Rate %")
    ax.set_title("Attrition Rate Heatmap by Department & Year", fontsize=10, fontweight="bold", pad=8)
    return ax


def plot_performance_distribution(performance: pd.DataFrame, year: int, ax=None):
    if ax is None:
        _, ax = plt.subplots(figsize=(10, 4))
    sub = performance[performance["year"] == year]
    rating_order = ["Exceeds", "Meets", "Below", "PIP"]
    dept_rating = sub.groupby(["department", "rating"]).size().unstack(fill_value=0)
    dept_rating = dept_rating.reindex(columns=[r for r in rating_order if r in dept_rating.columns])
    pct = dept_rating.div(dept_rating.sum(axis=1), axis=0) * 100
    colors_map = {"Exceeds": "#70AD47", "Meets": "#2E75B6", "Below": "#FFC000", "PIP": "#C00000"}
    bottom = np.zeros(len(pct))
    for col in pct.columns:
        ax.bar(pct.index, pct[col], bottom=bottom,
               label=col, color=colors_map.get(col, "#999999"), edgecolor="white", linewidth=0.5)
        bottom += pct[col].values
    ax.set_xticklabels(pct.index, rotation=30, ha="right", fontsize=8.5)
    ax.legend(fontsize=8, loc="upper right")
    style_ax(ax, f"Performance Rating Distribution by Department ({year})", "Department", "% of Employees")
    ax.set_ylim(0, 110)
    return ax


def plot_yoy_variance(yoy_df: pd.DataFrame, metric: str, ax=None):
    if ax is None:
        _, ax = plt.subplots(figsize=(10, 4))
    yoy_clean = yoy_df.dropna(subset=[metric])
    for i, dept in enumerate(yoy_clean["department"].unique()):
        sub = yoy_clean[yoy_clean["department"] == dept].sort_values("year")
        ax.plot(sub["year"], sub[metric], marker="s", label=dept,
                color=PALETTE[i % len(PALETTE)], linewidth=1.6, markersize=4)
    ax.axhline(0, color="red", linestyle="--", linewidth=1, alpha=0.6)
    style_ax(ax, f"YoY Variance: {metric}", "Year", metric)
    ax.legend(fontsize=7, ncol=2)
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    return ax


def plot_asset_return_by_dept(return_summary: pd.DataFrame, ax=None):
    if ax is None:
        _, ax = plt.subplots(figsize=(9, 4))
    df = return_summary.sort_values("return_rate_pct")
    colors = ["#C00000" if v < 80 else "#FFC000" if v < 92 else "#70AD47"
              for v in df["return_rate_pct"]]
    bars = ax.barh(df["department"], df["return_rate_pct"], color=colors, edgecolor="white")
    for bar, val in zip(bars, df["return_rate_pct"]):
        ax.text(val + 0.5, bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%", va="center", fontsize=8.5)
    ax.axvline(90, color="orange", linestyle="--", linewidth=1.2, label="90% target")
    ax.set_xlim(0, 108)
    ax.legend(fontsize=8)
    style_ax(ax, "Asset Return Rate by Department", "Return Rate %", "")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    ax.grid(axis="y", visible=False)
    return ax


def plot_delay_buckets(bottleneck_df: pd.DataFrame, ax=None):
    if ax is None:
        _, ax = plt.subplots(figsize=(10, 4))
    pivot = bottleneck_df.pivot_table(
        index="department", columns="delay_bucket", values="count", fill_value=0
    )
    bucket_order = ["On Time", "1-7 days", "8-30 days", "31-90 days", "90+ days"]
    pivot = pivot.reindex(columns=[b for b in bucket_order if b in pivot.columns])
    bucket_colors = {"On Time": "#70AD47", "1-7 days": "#A9D18E",
                     "8-30 days": "#FFC000", "31-90 days": "#ED7D31", "90+ days": "#C00000"}
    bottom = np.zeros(len(pivot))
    for col in pivot.columns:
        ax.bar(pivot.index, pivot[col], bottom=bottom, label=col,
               color=bucket_colors.get(col, "#999"), edgecolor="white", linewidth=0.4)
        bottom += pivot[col].values
    ax.set_xticklabels(pivot.index, rotation=30, ha="right", fontsize=8.5)
    ax.legend(fontsize=8, loc="upper right")
    style_ax(ax, "Asset Return Delay Distribution by Department", "Department", "Asset Count")
    return ax


def plot_risk_summary(dept_risk: pd.DataFrame, ax=None):
    if ax is None:
        _, ax = plt.subplots(figsize=(9, 4))
    df = dept_risk.sort_values("high_risk_pct", ascending=True)
    ax.barh(df["department"], df["high_risk_pct"], color="#C00000", alpha=0.75, label="High Risk %")
    ax.barh(df["department"], df["avg_risk_score"] * 100, color="#2E75B6", alpha=0.55,
            label="Avg Risk Score x100")
    for i, row in df.iterrows():
        ax.text(row["high_risk_pct"] + 0.5, list(df["department"]).index(row["department"]),
                f"{row['high_risk_pct']:.1f}%", va="center", fontsize=8)
    ax.legend(fontsize=8)
    style_ax(ax, "Attrition Risk Profile by Department", "% / Score x100", "")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    ax.grid(axis="y", visible=False)
    return ax
