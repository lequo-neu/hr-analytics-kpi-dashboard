import pandas as pd
import numpy as np


def headcount_trend(headcount_df: pd.DataFrame) -> pd.DataFrame:
    df = headcount_df.copy()
    df = df.sort_values(["department", "year"])
    df["headcount_yoy_change"] = df.groupby("department")["headcount"].diff()
    df["headcount_yoy_pct"] = (
        df.groupby("department")["headcount"].pct_change() * 100
    ).round(2)
    return df


def attrition_rate(employees: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for year in employees["hire_date"].dt.year.unique():
        for dept in employees["department"].unique():
            dept_emp = employees[employees["department"] == dept]
            active_soy = dept_emp[
                (dept_emp["hire_date"].dt.year <= year) &
                (dept_emp["termination_date"].isna() |
                 (dept_emp["termination_date"].dt.year >= year))
            ]
            terms = dept_emp[
                dept_emp["termination_date"].notna() &
                (dept_emp["termination_date"].dt.year == year)
            ]
            headcount = len(active_soy)
            terminated = len(terms)
            rate = round(terminated / headcount * 100, 2) if headcount > 0 else 0
            rows.append({
                "year": year,
                "department": dept,
                "headcount_soy": headcount,
                "terminations": terminated,
                "attrition_rate_pct": rate,
            })
    return pd.DataFrame(rows).sort_values(["year", "department"])


def performance_kpis(performance: pd.DataFrame) -> pd.DataFrame:
    df = performance.groupby(["year", "department"]).agg(
        avg_score=("score", "mean"),
        avg_goals_met=("goals_met_pct", "mean"),
        pct_exceeds=("rating", lambda x: (x == "Exceeds").mean() * 100),
        pct_meets=("rating", lambda x: (x == "Meets").mean() * 100),
        pct_below=("rating", lambda x: (x == "Below").mean() * 100),
        pct_pip=("rating", lambda x: (x == "PIP").mean() * 100),
        n_reviews=("score", "count"),
    ).reset_index()
    df = df.sort_values(["department", "year"])
    df["score_yoy_change"] = df.groupby("department")["avg_score"].diff().round(3)
    for col in ["avg_score", "avg_goals_met", "pct_exceeds", "pct_meets", "pct_below", "pct_pip"]:
        df[col] = df[col].round(2)
    return df


def yoy_variance(headcount_kpi: pd.DataFrame, attrition_kpi: pd.DataFrame,
                 performance_kpi: pd.DataFrame) -> pd.DataFrame:
    base = headcount_kpi[["year", "department", "headcount", "headcount_yoy_change", "headcount_yoy_pct"]]
    base = base.merge(
        attrition_kpi[["year", "department", "attrition_rate_pct", "terminations"]],
        on=["year", "department"], how="left"
    )
    base = base.merge(
        performance_kpi[["year", "department", "avg_score", "avg_goals_met", "score_yoy_change"]],
        on=["year", "department"], how="left"
    )
    return base


def hiring_kpis(hiring: pd.DataFrame) -> pd.DataFrame:
    df = hiring.groupby(["hire_year", "department"]).agg(
        total_hires=("employee_id", "count"),
        avg_time_to_fill=("time_to_fill_days", "mean"),
        offer_acceptance_rate=("offer_accepted", "mean"),
        pct_internal=("source", lambda x: (x == "Internal").mean() * 100),
        pct_referral=("source", lambda x: (x == "Referral").mean() * 100),
    ).reset_index()
    df["avg_time_to_fill"] = df["avg_time_to_fill"].round(1)
    df["offer_acceptance_rate"] = (df["offer_acceptance_rate"] * 100).round(2)
    df["pct_internal"] = df["pct_internal"].round(2)
    df["pct_referral"] = df["pct_referral"].round(2)
    return df.rename(columns={"hire_year": "year"})
