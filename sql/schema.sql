CREATE TABLE IF NOT EXISTS employees (
    employee_id     TEXT PRIMARY KEY,
    department      TEXT,
    job_level       TEXT,
    location        TEXT,
    hire_date       TEXT,
    termination_date TEXT,
    termination_reason TEXT,
    is_active       INTEGER,
    age             INTEGER,
    gender          TEXT,
    salary          REAL,
    tenure_years    REAL
);

CREATE TABLE IF NOT EXISTS performance (
    employee_id     TEXT,
    department      TEXT,
    year            INTEGER,
    rating          TEXT,
    score           REAL,
    goals_met_pct   REAL,
    PRIMARY KEY (employee_id, year)
);

CREATE TABLE IF NOT EXISTS hiring (
    employee_id         TEXT PRIMARY KEY,
    department          TEXT,
    job_level           TEXT,
    hire_year           INTEGER,
    hire_month          INTEGER,
    time_to_fill_days   INTEGER,
    source              TEXT,
    offer_accepted      INTEGER
);

CREATE TABLE IF NOT EXISTS assets (
    asset_id            TEXT PRIMARY KEY,
    employee_id         TEXT,
    department          TEXT,
    asset_type          TEXT,
    assign_date         TEXT,
    expected_return_date TEXT,
    actual_return_date  TEXT,
    return_delay_days   REAL,
    is_returned         INTEGER,
    is_overdue          INTEGER,
    asset_value         REAL
);

CREATE TABLE IF NOT EXISTS headcount_snapshot (
    year            INTEGER,
    department      TEXT,
    headcount       INTEGER,
    avg_salary      REAL,
    avg_tenure_years REAL,
    PRIMARY KEY (year, department)
);

CREATE INDEX IF NOT EXISTS idx_emp_dept     ON employees(department);
CREATE INDEX IF NOT EXISTS idx_perf_year    ON performance(year);
CREATE INDEX IF NOT EXISTS idx_asset_emp    ON assets(employee_id);
CREATE INDEX IF NOT EXISTS idx_asset_dept   ON assets(department);
