-- ============================================================================
-- 02_data_quality_checks.sql
-- Purpose: Post-load data quality & referential integrity verification queries.
-- ============================================================================

USE hr_workforce_analytics;

-- 1. Row-count parity check across all star-schema tables
SELECT 'dim_department_role'  AS table_name, COUNT(*) AS row_count FROM dim_department_role
UNION ALL
SELECT 'dim_employees'        AS table_name, COUNT(*) AS row_count FROM dim_employees
UNION ALL
SELECT 'dim_compensation'     AS table_name, COUNT(*) AS row_count FROM dim_compensation
UNION ALL
SELECT 'fact_employee_survey' AS table_name, COUNT(*) AS row_count FROM fact_employee_survey;

-- 2. Duplicate EmployeeNumber check (expected: 0 rows)
SELECT EmployeeNumber, COUNT(*) AS occurrences
FROM dim_employees
GROUP BY EmployeeNumber
HAVING COUNT(*) > 1;

-- 3. Orphan foreign-key check (expected: 0 rows)
SELECT COUNT(*) AS orphan_fact_records
FROM fact_employee_survey f
LEFT JOIN dim_employees e ON f.EmployeeNumber = e.EmployeeNumber
LEFT JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
WHERE e.EmployeeNumber IS NULL OR c.EmployeeNumber IS NULL;

-- 4. Null / domain validity check on critical KPI columns (expected: all 0)
SELECT
    SUM(CASE WHEN e.Age < 18 OR e.Age > 75 THEN 1 ELSE 0 END) AS invalid_age,
    SUM(CASE WHEN c.MonthlyIncome <= 0 THEN 1 ELSE 0 END)     AS invalid_income,
    SUM(CASE WHEN f.Attrition NOT IN ('Yes', 'No') THEN 1 ELSE 0 END) AS invalid_attrition,
    SUM(CASE WHEN e.TotalWorkingYears < f.YearsAtCompany THEN 1 ELSE 0 END) AS tenure_anomaly
FROM fact_employee_survey f
JOIN dim_employees e ON f.EmployeeNumber = e.EmployeeNumber
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber;
