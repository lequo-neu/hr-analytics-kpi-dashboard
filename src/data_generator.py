import numpy as np
import pandas as pd
from pathlib import Path

SEED = 42
rng = np.random.default_rng(SEED)

DEPARTMENTS = ["Engineering", "HR", "Finance", "Sales", "Operations", "IT", "Legal", "Marketing"]
LOCATIONS = ["Farmington CT", "Hartford CT", "Remote", "New York NY", "Chicago IL"]
JOB_LEVELS = ["Junior", "Mid", "Senior", "Lead", "Manager", "Director"]
PERFORMANCE_RATINGS = ["Exceeds", "Meets", "Below", "PIP"]
ASSET_TYPES = ["Laptop", "Monitor", "Phone", "Badge", "Headset", "Docking Station"]
TERMINATION_REASONS = ["Voluntary", "Involuntary", "Retirement", "Contract End"]

N_EMPLOYEES = 1200
N_YEARS = range(2021, 2026)


def generate_employees():
    emp_ids = [f"E{str(i).zfill(4)}" for i in range(N_EMPLOYEES)]
    hire_years = rng.choice(range(2018, 2025), N_EMPLOYEES, p=[0.08, 0.10, 0.12, 0.15, 0.18, 0.20, 0.17])
    hire_months = rng.integers(1, 13, N_EMPLOYEES)
    hire_dates = [f"{y}-{str(m).zfill(2)}-{str(rng.integers(1,28))}" for y, m in zip(hire_years, hire_months)]

    active_flags = rng.random(N_EMPLOYEES) > 0.22
    term_dates = []
    term_reasons = []
    for i, active in enumerate(active_flags):
        if not active:
            hy = hire_years[i]
            ty = rng.integers(hy + 1, 2026) if hy < 2025 else 2025
            tm = rng.integers(1, 13)
            term_dates.append(f"{ty}-{str(tm).zfill(2)}-15")
            term_reasons.append(rng.choice(TERMINATION_REASONS, p=[0.55, 0.25, 0.12, 0.08]))
        else:
            term_dates.append(None)
            term_reasons.append(None)

    data = {
        "employee_id": emp_ids,
        "department": rng.choice(DEPARTMENTS, N_EMPLOYEES, p=[0.20, 0.08, 0.10, 0.18, 0.15, 0.12, 0.07, 0.10]),
        "job_level": rng.choice(JOB_LEVELS, N_EMPLOYEES, p=[0.20, 0.30, 0.25, 0.12, 0.09, 0.04]),
        "location": rng.choice(LOCATIONS, N_EMPLOYEES, p=[0.35, 0.20, 0.15, 0.18, 0.12]),
        "hire_date": hire_dates,
        "termination_date": term_dates,
        "termination_reason": term_reasons,
        "is_active": active_flags.astype(int),
        "age": rng.integers(22, 62, N_EMPLOYEES),
        "gender": rng.choice(["M", "F", "Other"], N_EMPLOYEES, p=[0.52, 0.44, 0.04]),
        "salary": np.clip(
            rng.normal(85000, 25000, N_EMPLOYEES), 38000, 220000
        ).round(-2),
    }
    return pd.DataFrame(data)


def generate_performance(employees: pd.DataFrame):
    rows = []
    for _, emp in employees.iterrows():
        hire_year = int(emp["hire_date"][:4])
        for year in N_YEARS:
            if year < hire_year:
                continue
            if emp["termination_date"] is not None and isinstance(emp["termination_date"], str) and int(emp["termination_date"][:4]) <= year:
                continue
            base_p = [0.25, 0.55, 0.15, 0.05]
            if emp["job_level"] in ["Director", "Manager"]:
                base_p = [0.30, 0.55, 0.12, 0.03]
            rows.append({
                "employee_id": emp["employee_id"],
                "department": emp["department"],
                "year": year,
                "rating": rng.choice(PERFORMANCE_RATINGS, p=base_p),
                "score": float(np.clip(rng.normal(3.2, 0.6), 1.0, 5.0).round(2)),
                "goals_met_pct": float(np.clip(rng.normal(78, 15), 20, 100).round(1)),
            })
    return pd.DataFrame(rows)


def generate_hiring(employees: pd.DataFrame):
    rows = []
    for _, emp in employees.iterrows():
        hire_year = int(emp["hire_date"][:4])
        hire_month = int(emp["hire_date"][5:7])
        rows.append({
            "employee_id": emp["employee_id"],
            "department": emp["department"],
            "job_level": emp["job_level"],
            "hire_year": hire_year,
            "hire_month": hire_month,
            "time_to_fill_days": int(np.clip(rng.normal(42, 18), 7, 180)),
            "source": rng.choice(["Internal", "LinkedIn", "Referral", "Agency", "Job Board"],
                                  p=[0.15, 0.30, 0.20, 0.15, 0.20]),
            "offer_accepted": int(rng.random() > 0.12),
        })
    return pd.DataFrame(rows)


def generate_assets(employees: pd.DataFrame):
    rows = []
    asset_counter = 1
    for _, emp in employees.iterrows():
        n_assets = rng.integers(1, 5)
        for _ in range(n_assets):
            hire_dt = pd.to_datetime(emp["hire_date"])
            assign_offset = rng.integers(0, 30)
            assign_date = hire_dt + pd.Timedelta(days=int(assign_offset))

            is_returned = 0
            return_date = None
            return_delay_days = None

            if not emp["is_active"]:
                term_dt = pd.to_datetime(emp["termination_date"])
                expected_return = term_dt + pd.Timedelta(days=7)
                actual_offset = rng.integers(-3, 90)
                actual_return = expected_return + pd.Timedelta(days=int(actual_offset))
                is_returned = int(rng.random() > 0.08)
                if is_returned:
                    return_date = str(actual_return.date())
                    return_delay_days = max(0, int(actual_offset))
                else:
                    return_date = None
                    return_delay_days = None

            rows.append({
                "asset_id": f"A{str(asset_counter).zfill(5)}",
                "employee_id": emp["employee_id"],
                "department": emp["department"],
                "asset_type": rng.choice(ASSET_TYPES),
                "assign_date": str(assign_date.date()),
                "expected_return_date": str((pd.to_datetime(emp["termination_date"]) + pd.Timedelta(days=7)).date())
                    if emp["termination_date"] else None,
                "actual_return_date": return_date,
                "return_delay_days": return_delay_days,
                "is_returned": is_returned,
                "asset_value": float(rng.choice([800, 1200, 1500, 300, 150, 250])),
            })
            asset_counter += 1
    return pd.DataFrame(rows)


def generate_headcount_snapshot(employees: pd.DataFrame):
    rows = []
    for year in N_YEARS:
        for dept in DEPARTMENTS:
            dept_emp = employees[employees["department"] == dept]
            term_year = dept_emp["termination_date"].str[:4]
            term_year_int = pd.to_numeric(term_year, errors="coerce")
            active_eoy = dept_emp[
            (dept_emp["hire_date"].str[:4].astype(int) <= year) &
                (dept_emp["termination_date"].isna() | (term_year_int > year))
        ]
            rows.append({
                "year": year,
                "department": dept,
                "headcount": len(active_eoy),
                "avg_salary": round(active_eoy["salary"].mean(), 2) if len(active_eoy) > 0 else 0,
                "avg_tenure_years": round(
                    (year - active_eoy["hire_date"].str[:4].astype(int)).mean(), 2
                ) if len(active_eoy) > 0 else 0,
            })
    return pd.DataFrame(rows)


def save_all(output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    print("Generating employees...")
    employees = generate_employees()
    employees.to_csv(output_dir / "employees.csv", index=False)

    print("Generating performance records...")
    performance = generate_performance(employees)
    performance.to_csv(output_dir / "performance.csv", index=False)

    print("Generating hiring records...")
    hiring = generate_hiring(employees)
    hiring.to_csv(output_dir / "hiring.csv", index=False)

    print("Generating asset records...")
    assets = generate_assets(employees)
    assets.to_csv(output_dir / "assets.csv", index=False)

    print("Generating headcount snapshots...")
    headcount = generate_headcount_snapshot(employees)
    headcount.to_csv(output_dir / "headcount_snapshot.csv", index=False)

    print(f"\nDone.")
    print(f"  Employees:   {len(employees):,}")
    print(f"  Performance: {len(performance):,}")
    print(f"  Hiring:      {len(hiring):,}")
    print(f"  Assets:      {len(assets):,}")
    print(f"  Headcount:   {len(headcount):,}")
    return employees, performance, hiring, assets, headcount


if __name__ == "__main__":
    save_all(Path("../data/raw"))
