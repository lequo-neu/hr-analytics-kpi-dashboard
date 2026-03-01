import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report


def attrition_driver_correlation(employees: pd.DataFrame,
                                  performance: pd.DataFrame) -> pd.DataFrame:
    perf_latest = performance.sort_values("year").groupby("employee_id").last().reset_index()
    df = employees.merge(perf_latest[["employee_id", "score", "goals_met_pct"]], on="employee_id", how="left")
    df["left"] = (df["is_active"] == 0).astype(int)

    num_cols = ["age", "salary", "tenure_years", "score", "goals_met_pct"]
    corr = df[num_cols + ["left"]].corr()["left"].drop("left").sort_values()
    return corr.reset_index().rename(columns={"index": "feature", "left": "correlation_with_attrition"})


def sensitivity_analysis(employees: pd.DataFrame,
                          performance: pd.DataFrame) -> pd.DataFrame:
    perf_latest = performance.sort_values("year").groupby("employee_id").last().reset_index()
    df = employees.merge(perf_latest[["employee_id", "score", "goals_met_pct"]], on="employee_id", how="left")
    df["left"] = (df["is_active"] == 0).astype(int)

    rows = []
    for dept in df["department"].unique():
        sub = df[df["department"] == dept]
        for col in ["salary", "score", "tenure_years"]:
            if sub[col].std() == 0:
                continue
            corr = sub[[col, "left"]].corr().iloc[0, 1]
            rows.append({"department": dept, "variable": col, "correlation": round(corr, 3)})
    return pd.DataFrame(rows).sort_values(["department", "variable"])


def attrition_risk_model(employees: pd.DataFrame,
                          performance: pd.DataFrame) -> tuple:
    perf_latest = performance.sort_values("year").groupby("employee_id").last().reset_index()
    df = employees.merge(perf_latest[["employee_id", "score", "goals_met_pct"]], on="employee_id", how="left")
    df = df.dropna(subset=["score", "goals_met_pct"])

    le_dept = LabelEncoder()
    le_level = LabelEncoder()
    df["dept_enc"] = le_dept.fit_transform(df["department"])
    df["level_enc"] = le_level.fit_transform(df["job_level"])

    feature_cols = ["age", "salary", "tenure_years", "score", "goals_met_pct", "dept_enc", "level_enc"]
    X = df[feature_cols].fillna(0)
    y = (df["is_active"] == 0).astype(int)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    model = LogisticRegression(max_iter=300, random_state=42, class_weight="balanced")
    model.fit(X_train, y_train)

    df["attrition_risk_score"] = model.predict_proba(X)[:, 1].round(3)
    df["risk_flag"] = pd.cut(
        df["attrition_risk_score"],
        bins=[0, 0.33, 0.60, 1.01],
        labels=["Low", "Medium", "High"]
    )

    report = classification_report(y_test, model.predict(X_test), output_dict=True)
    coef_df = pd.DataFrame({
        "feature": feature_cols,
        "coefficient": model.coef_[0].round(4)
    }).sort_values("coefficient", key=abs, ascending=False)

    return df[["employee_id", "department", "job_level", "attrition_risk_score", "risk_flag"]], coef_df, report


def department_risk_summary(risk_df: pd.DataFrame) -> pd.DataFrame:
    return risk_df.groupby("department").agg(
        total=("employee_id", "count"),
        high_risk=("risk_flag", lambda x: (x == "High").sum()),
        medium_risk=("risk_flag", lambda x: (x == "Medium").sum()),
        avg_risk_score=("attrition_risk_score", "mean"),
    ).reset_index().assign(
        high_risk_pct=lambda d: (d["high_risk"] / d["total"] * 100).round(2),
        avg_risk_score=lambda d: d["avg_risk_score"].round(3),
    ).sort_values("high_risk_pct", ascending=False)
