# HR Analytics & KPI Dashboard

End-to-end HR analytics pipeline simulating enterprise HR Operations data, built for TRUMPF-style internship deliverables.

---

## Business Motivation

Large organizations manage HR data across disconnected systems — HRIS, asset management, performance platforms, and recruiting tools. This project builds a consolidated analytics pipeline that:
- Unifies multi-source HR data into a structured, queryable model
- Computes standard HR KPIs with YoY variance and department drill-down
- Identifies process inefficiencies in asset lifecycle management
- Flags attrition risk proactively using a predictive model

---

## Architecture

```
data/raw/           Simulated source CSVs (5 tables)
data/processed/     Cleaned data + SQLite DB + dashboard-ready CSVs
notebooks/          Single end-to-end Jupyter notebook (10 sections)
src/                Modular Python source modules
sql/                Schema DDL + analytical queries
reports/            Charts and process documentation
```

---

## Dataset

| Table | Rows | Description |
|---|---|---|
| employees | 1,200 | Core employee master (941 active, 259 terminated) |
| performance | ~4,500 | Annual review scores per employee (2021–2025) |
| hiring | 1,200 | Recruitment records with time-to-fill and source |
| assets | ~3,800 | Equipment assignments and return tracking |
| headcount_snapshot | 40 | End-of-year headcount by department |

---

## KPI Definitions

- **Headcount**: Active employees at end of each calendar year
- **Attrition Rate**: Terminations / Start-of-year headcount × 100
- **YoY Change**: Absolute and percentage variance vs. prior year
- **Performance Score**: Mean review score (1–5 scale), per department per year
- **Time to Fill**: Calendar days from requisition open to offer acceptance
- **Asset Return Rate**: Returned assets / Total assigned-to-terminated employees × 100

---

## Results

### 1. Headcount Trend & YoY Growth

![Headcount Trend](reports/fig_headcount.png)

**Key findings:**
- All 8 departments show consistent headcount growth from 2021 to 2025, with Sales (+17.1%) and Finance (+19.3%) leading YoY growth in 2024
- Engineering is the largest department (215 headcount) and continues to grow, reflecting sustained technical hiring demand
- Marketing shows the slowest growth (+5.3%) despite having the highest attrition rate — a net headcount risk if hiring does not accelerate
- Operations and IT show strong acceleration in 2023–2024, likely driven by digital transformation investments

| Department | 2024 Headcount | YoY Growth | Hires | Avg Time to Fill |
|---|---|---|---|---|
| Engineering | 215 | +12.0% | 42 | 45.2 days |
| Sales | 205 | +17.1% | 45 | 42.2 days |
| Operations | 151 | +16.2% | 29 | 40.6 days |
| IT | 119 | +15.5% | 25 | 37.3 days |
| Finance | 99 | +19.3% | 22 | **49.0 days** |
| HR | 97 | +10.2% | 16 | 39.4 days |
| Marketing | 80 | +5.3% | 14 | 41.9 days |
| Legal | 72 | +14.3% | 14 | 41.2 days |

> Finance has the longest time-to-fill at 49 days — sourcing strategy review recommended.

---

### 2. Attrition Rate Heatmap

![Attrition Heatmap](reports/fig_attrition.png)

**Key findings:**
- Marketing is the highest-risk department in 2024 with an 11.1% attrition rate, significantly above its 3-year average of 7.3% — a worsening trend that warrants immediate retention action
- Engineering shows a spike to 8.1% in 2024 vs. a 3-year average of only 4.4%, suggesting a recent shift in workforce sentiment or external market pull
- Finance is improving: 5.7% in 2024 vs. 3-year average of 7.3% — retention initiatives appear to be working
- Operations remains the most stable department with consistently low attrition (3-year avg 2.9%)

| Department | 2024 Rate | 3-Yr Avg | Trend |
|---|---|---|---|
| Marketing | 11.1% | 7.3% | ⚠ Worsening |
| Engineering | 8.1% | 4.4% | ⚠ Spike |
| IT | 7.0% | 3.7% | Increasing |
| HR | 6.7% | 5.2% | Stable |
| Legal | 6.5% | 6.4% | Stable |
| Finance | 5.7% | 7.3% | Improving |
| Operations | 5.0% | 2.9% | Slight increase |

---

### 3. Performance Distribution by Department

![Performance Distribution](reports/fig_performance.png)

**Key findings:**
- Performance scores are tightly clustered across departments (3.12–3.28), suggesting the review calibration process is relatively consistent organization-wide
- HR has the highest average score (3.28) and lowest PIP rate (6.2% combined Below+PIP); Legal and Engineering follow
- Marketing has the highest "Exceeds" rate (31.3%) but also an elevated attrition rate — high performers may be receiving competing offers
- Sales has the lowest average score (3.12) with 16.1% Below+PIP; paired with 45 new hires in 2024, this suggests onboarding quality or ramp-time issues
- Operations shows 29.1% Exceeds despite moderate scores — performance distribution is skewed; warrants further calibration review

---

### 4. Asset Collection Process Analysis

![Asset Process](reports/fig_asset_process.png)

**Key findings:**
- Overall asset return rate is 92.0% (610/663 assets from terminated employees), but HR (87.3%) and Engineering (90.2%) fall below the 90% compliance target
- Total unreturned asset value: **$40,550** — Engineering accounts for the largest exposure ($10,650) due to high headcount and higher-value equipment
- The dominant delay pattern falls in the 8–30 day bucket across all departments, indicating a systemic process gap in follow-up — not isolated incidents
- Average delay for late returns is 45.8 days; maximum observed is 89 days

**Asset return rate by department:**

| Department | Return Rate | Unreturned Value |
|---|---|---|
| HR | 87.3% | $6,100 |
| Engineering | 90.2% | $10,650 |
| IT | 90.9% | $1,900 |
| Operations | 90.9% | $7,450 |
| Sales | 92.9% | $5,850 |
| Legal | 93.4% | $4,200 |
| Finance | 93.8% | $4,250 |
| Marketing | 98.0% | $150 |

**Process improvement recommendations:**
1. **Automated return reminders** — trigger at T-7, T+0, T+3 relative to expected return date; directly addresses the 8–30 day delay cluster
2. **Escalation protocol** — surface 30+ day non-returns to department manager and HR BP; create mandatory offboarding asset checklist
3. **Financial recovery tracking** — integrate unreturned asset value into monthly HR Operations report; block final paycheck confirmation until return verified
4. **Workday integration** — connect asset management to Workday offboarding to auto-create IT return tickets on termination event; eliminates T+1 to T+3 manual handoff delay

---

### 5. Attrition Risk Model

![Attrition Risk](reports/fig_attrition_risk.png)

**Key findings:**
- Logistic Regression model trained on salary, tenure, performance score, job level, and department to predict individual attrition risk
- Salary and performance score are the strongest predictors — low-scoring employees with below-market compensation and tenure under 2 years represent the highest-risk cohort
- Marketing and Engineering have the highest concentration of High-risk employees, consistent with the elevated attrition rates observed in 2024
- Department-level risk scores can be surfaced to HR Business Partners in Q1 planning cycles to prioritize retention conversations before departure decisions are made

---

## Dashboard Output

All tables in `data/processed/dashboard_*.csv` are structured for direct Power BI import:

| File | Contents |
|---|---|
| `dashboard_exec_summary.csv` | KPI card data — one row per department |
| `dashboard_yoy_kpi.csv` | Full YoY variance table (headcount, attrition, performance) |
| `dashboard_performance_kpi.csv` | Rating distribution by department and year |
| `dashboard_attrition_rolling.csv` | 3-year rolling attrition average |

---

## Modeling Approach

- **KPI Engine**: DAX-style calculations in pandas (rolling averages, YoY pct change, stacked rating distributions)
- **Asset Analysis**: Delay bucketing, overdue detection, missing record flagging, financial exposure quantification
- **Attrition Risk**: Logistic Regression (scikit-learn) with salary, tenure, performance score, and job level as features

---

## Setup

```bash
cd hr_analytics_project
pip install -r requirements.txt
jupyter notebook notebooks/hr_analytics.ipynb
```

Run cells top to bottom. Cell 2 generates all raw data (~20 seconds).
