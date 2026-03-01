-- Active headcount by department
SELECT department, COUNT(*) AS headcount
FROM employees
WHERE is_active = 1
GROUP BY department
ORDER BY headcount DESC;

-- Attrition rate by department and year
SELECT
    strftime('%Y', termination_date) AS year,
    department,
    COUNT(*) AS terminations
FROM employees
WHERE termination_date IS NOT NULL
GROUP BY year, department
ORDER BY year, department;

-- Average performance score YoY
SELECT year, department,
    ROUND(AVG(score), 3) AS avg_score,
    ROUND(AVG(goals_met_pct), 2) AS avg_goals_met,
    COUNT(*) AS reviews
FROM performance
GROUP BY year, department
ORDER BY department, year;

-- Time to fill by department and level
SELECT department, job_level,
    ROUND(AVG(time_to_fill_days), 1) AS avg_ttf,
    COUNT(*) AS hires,
    ROUND(AVG(offer_accepted) * 100, 2) AS offer_acceptance_rate_pct
FROM hiring
GROUP BY department, job_level
ORDER BY department, avg_ttf DESC;

-- Asset return compliance by department
SELECT
    department,
    COUNT(*) AS total_assigned_to_terminated,
    SUM(is_returned) AS returned,
    SUM(CASE WHEN is_returned = 0 THEN 1 ELSE 0 END) AS not_returned,
    ROUND(SUM(is_returned) * 100.0 / COUNT(*), 2) AS return_rate_pct,
    ROUND(AVG(CASE WHEN return_delay_days > 0 THEN return_delay_days END), 1) AS avg_delay_days,
    ROUND(SUM(CASE WHEN is_returned = 0 THEN asset_value ELSE 0 END), 2) AS unreturned_value
FROM assets
WHERE expected_return_date IS NOT NULL
GROUP BY department
ORDER BY return_rate_pct ASC;

-- Overdue assets detail
SELECT a.asset_id, a.employee_id, a.department, a.asset_type,
    a.expected_return_date, a.asset_value,
    e.termination_date, e.termination_reason
FROM assets a
JOIN employees e ON a.employee_id = e.employee_id
WHERE a.is_overdue = 1
ORDER BY a.expected_return_date ASC;

-- Salary band analysis by department and level
SELECT department, job_level,
    COUNT(*) AS headcount,
    ROUND(MIN(salary), 0) AS min_salary,
    ROUND(AVG(salary), 0) AS avg_salary,
    ROUND(MAX(salary), 0) AS max_salary
FROM employees
WHERE is_active = 1
GROUP BY department, job_level
ORDER BY department, avg_salary DESC;
