import pandas as pd
import numpy as np


def asset_return_analysis(assets: pd.DataFrame) -> pd.DataFrame:
    terminated_assets = assets[assets["expected_return_date"].notna()].copy()
    summary = terminated_assets.groupby("department").agg(
        total_assets=("asset_id", "count"),
        total_returned=("is_returned", "sum"),
        not_returned=("is_returned", lambda x: (x == 0).sum()),
        avg_delay_days=("return_delay_days", lambda x: x[x > 0].mean()),
        max_delay_days=("return_delay_days", "max"),
        total_asset_value=("asset_value", "sum"),
        unreturned_value=("asset_value", lambda x: x[terminated_assets.loc[x.index, "is_returned"] == 0].sum()),
    ).reset_index()
    summary["return_rate_pct"] = (summary["total_returned"] / summary["total_assets"] * 100).round(2)
    summary["avg_delay_days"] = summary["avg_delay_days"].round(1)
    return summary


def overdue_assets(assets: pd.DataFrame) -> pd.DataFrame:
    overdue = assets[assets["is_overdue"] == 1].copy()
    overdue["days_since_expected"] = (
        pd.Timestamp("2025-12-31") - assets.loc[overdue.index, "expected_return_date"]
    ).dt.days
    return overdue.sort_values("days_since_expected", ascending=False)


def workflow_bottlenecks(assets: pd.DataFrame) -> pd.DataFrame:
    terminated = assets[assets["expected_return_date"].notna()].copy()
    buckets = pd.cut(
        terminated["return_delay_days"].fillna(0),
        bins=[-1, 0, 7, 30, 90, float("inf")],
        labels=["On Time", "1-7 days", "8-30 days", "31-90 days", "90+ days"]
    )
    terminated["delay_bucket"] = buckets
    result = terminated.groupby(["department", "delay_bucket"], observed=True).agg(
        count=("asset_id", "count"),
        total_value=("asset_value", "sum"),
    ).reset_index()
    result["pct_of_dept"] = (
        result.groupby("department")["count"].transform(lambda x: x / x.sum() * 100)
    ).round(2)
    return result


def missing_records(assets: pd.DataFrame, employees: pd.DataFrame) -> pd.DataFrame:
    terminated_emp = employees[employees["is_active"] == 0][["employee_id", "department", "termination_date"]]
    emp_assets = assets.groupby("employee_id")["asset_id"].count().reset_index()
    emp_assets.columns = ["employee_id", "asset_count"]
    merged = terminated_emp.merge(emp_assets, on="employee_id", how="left")
    merged["asset_count"] = merged["asset_count"].fillna(0).astype(int)
    merged["missing_record_flag"] = (merged["asset_count"] == 0).astype(int)
    return merged


def process_improvement_recommendations(bottleneck_df: pd.DataFrame,
                                         overdue_df: pd.DataFrame,
                                         return_summary: pd.DataFrame) -> list:
    recs = []
    worst_dept = return_summary.sort_values("return_rate_pct").iloc[0]
    recs.append({
        "area": "Automated Return Reminders",
        "finding": f"{worst_dept['department']} has lowest return rate ({worst_dept['return_rate_pct']}%)",
        "recommendation": "Implement automated email + ticketing reminder at T-7, T-0, and T+3 days relative to expected return date.",
        "impact": "High",
    })
    high_delay = bottleneck_df[bottleneck_df["delay_bucket"] == "90+ days"]
    if len(high_delay) > 0:
        top = high_delay.sort_values("count", ascending=False).iloc[0]
        recs.append({
            "area": "90+ Day Delay Escalation",
            "finding": f"{top['department']} has {int(top['count'])} assets delayed 90+ days",
            "recommendation": "Escalate to department manager and HR Business Partner after 30-day delay. Create mandatory asset audit checklist for offboarding.",
            "impact": "High",
        })
    unret_value = return_summary["unreturned_value"].sum()
    recs.append({
        "area": "Financial Recovery Tracking",
        "finding": f"Total unreturned asset value: ${unret_value:,.0f}",
        "recommendation": "Integrate asset tracking into HRIS offboarding checklist. Block final paycheck processing until asset return confirmed.",
        "impact": "Medium",
    })
    recs.append({
        "area": "System Integration",
        "finding": "Asset assignment and offboarding workflows are managed separately",
        "recommendation": "Integrate asset management system with Workday offboarding workflow to trigger return tasks automatically upon termination event.",
        "impact": "High",
    })
    return recs
