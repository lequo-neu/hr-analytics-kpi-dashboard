import pandas as pd
import sqlite3
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

SCHEMAS = {
    "employees":          ["employee_id", "department", "job_level", "location", "hire_date",
                           "termination_date", "termination_reason", "is_active", "age", "gender", "salary"],
    "performance":        ["employee_id", "department", "year", "rating", "score", "goals_met_pct"],
    "hiring":             ["employee_id", "department", "job_level", "hire_year", "hire_month",
                           "time_to_fill_days", "source", "offer_accepted"],
    "assets":             ["asset_id", "employee_id", "department", "asset_type", "assign_date",
                           "expected_return_date", "actual_return_date", "return_delay_days",
                           "is_returned", "asset_value"],
    "headcount_snapshot": ["year", "department", "headcount", "avg_salary", "avg_tenure_years"],
}


def load_raw(raw_dir: Path) -> dict:
    tables = {}
    for name in SCHEMAS:
        path = raw_dir / f"{name}.csv"
        df = pd.read_csv(path)
        missing = [c for c in SCHEMAS[name] if c not in df.columns]
        if missing:
            logger.warning(f"{name}: missing columns {missing}")
        logger.info(f"Loaded {name}: {len(df):,} rows")
        tables[name] = df
    return tables


def clean_employees(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(subset=["employee_id"]).drop_duplicates(subset=["employee_id"])
    df["hire_date"] = pd.to_datetime(df["hire_date"])
    df["termination_date"] = pd.to_datetime(df["termination_date"], errors="coerce")
    df["salary"] = df["salary"].clip(30000, 300000)
    df["age"] = df["age"].clip(18, 70)
    df["tenure_years"] = (
        df["termination_date"].fillna(pd.Timestamp("2025-12-31")) - df["hire_date"]
    ).dt.days / 365.25
    df["tenure_years"] = df["tenure_years"].clip(0).round(2)
    return df


def clean_performance(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(subset=["employee_id", "year"])
    df["score"] = df["score"].clip(1.0, 5.0)
    df["goals_met_pct"] = df["goals_met_pct"].clip(0, 100)
    return df


def clean_assets(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(subset=["asset_id", "employee_id"])
    df["assign_date"] = pd.to_datetime(df["assign_date"])
    df["expected_return_date"] = pd.to_datetime(df["expected_return_date"], errors="coerce")
    df["actual_return_date"] = pd.to_datetime(df["actual_return_date"], errors="coerce")
    df["return_delay_days"] = df["return_delay_days"].fillna(0).clip(0)
    df["asset_value"] = df["asset_value"].fillna(0).clip(0)
    df["is_overdue"] = (
        (df["is_returned"] == 0) &
        (df["expected_return_date"].notna()) &
        (df["expected_return_date"] < pd.Timestamp("2025-12-31"))
    ).astype(int)
    return df


def transform_all(tables: dict) -> dict:
    clean = {
        "employees":          clean_employees(tables["employees"]),
        "performance":        clean_performance(tables["performance"]),
        "hiring":             tables["hiring"].copy(),
        "assets":             clean_assets(tables["assets"]),
        "headcount_snapshot": tables["headcount_snapshot"].copy(),
    }
    logger.info("Transform complete.")
    return clean


def load_to_sqlite(tables: dict, db_path: Path):
    conn = sqlite3.connect(db_path)
    for name, df in tables.items():
        df_out = df.copy()
        for col in df_out.select_dtypes(include=["datetime64[ns]"]).columns:
            df_out[col] = df_out[col].astype(str)
        df_out.to_sql(name, conn, if_exists="replace", index=False)
        logger.info(f"  {name}: {len(df_out):,} rows -> SQLite")
    conn.close()
    logger.info(f"SQLite saved: {db_path}")


def save_processed(tables: dict, processed_dir: Path):
    processed_dir.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        df_out = df.copy()
        for col in df_out.select_dtypes(include=["datetime64[ns]"]).columns:
            df_out[col] = df_out[col].astype(str)
        df_out.to_csv(processed_dir / f"{name}.csv", index=False)
