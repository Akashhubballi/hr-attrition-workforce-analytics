-- ============================================================================
-- 03_hr_business_questions.sql
-- Purpose: 16 Executive & Operational HR Business Questions in MySQL 8.0+
-- Techniques: Multi-table JOINs, CTEs, Subqueries, GROUP BY/HAVING,
--             CASE WHEN, and Window Functions (RANK, DENSE_RANK, NTILE,
--             SUM() OVER, AVG() OVER).
-- ============================================================================

USE hr_workforce_analytics;

-- ----------------------------------------------------------------------------
-- Q1: Executive Workforce Baseline (Headcount, Attrition Rate, Avg Salary & Tenure)
-- Business Need: Establish the company-wide baseline KPIs for leadership.
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*) AS total_employees,
    SUM(CASE WHEN f.AttritionFlag = 0 THEN 1 ELSE 0 END) AS active_employees,
    SUM(f.AttritionFlag) AS attrited_employees,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income,
    ROUND(AVG(f.YearsAtCompany), 2) AS avg_company_tenure_yrs,
    ROUND(AVG(e.Age), 2) AS avg_employee_age
FROM fact_employee_survey f
JOIN dim_employees e ON f.EmployeeNumber = e.EmployeeNumber
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber;


-- ----------------------------------------------------------------------------
-- Q2: Department Attrition Share & Variance vs. Company Average (CTE + Window)
-- Business Need: Identify which departments contribute disproportionately to turnover.
-- ----------------------------------------------------------------------------
WITH dept_metrics AS (
    SELECT
        dr.Department,
        COUNT(*) AS headcount,
        SUM(f.AttritionFlag) AS attrited_count,
        ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS dept_attrition_rate_pct,
        ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income
    FROM fact_employee_survey f
    JOIN dim_department_role dr ON f.RoleKey = dr.RoleKey
    JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
    GROUP BY dr.Department
)
SELECT
    Department,
    headcount,
    attrited_count,
    ROUND(attrited_count * 100.0 / SUM(attrited_count) OVER (), 2) AS share_of_total_attrition_pct,
    dept_attrition_rate_pct,
    ROUND(dept_attrition_rate_pct - (SELECT AVG(AttritionFlag) * 100.0 FROM fact_employee_survey), 2) AS variance_vs_company_avg_pts,
    avg_monthly_income
FROM dept_metrics
ORDER BY dept_attrition_rate_pct DESC;


-- ----------------------------------------------------------------------------
-- Q3: Job Role Turnover Ranking Within Each Department (JOIN + Window RANK)
-- Business Need: Pinpoint the highest-turnover job roles inside each department.
-- ----------------------------------------------------------------------------
WITH role_summary AS (
    SELECT
        dr.Department,
        dr.JobRole,
        COUNT(*) AS headcount,
        SUM(f.AttritionFlag) AS attrited_count,
        ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
        ROUND(AVG(c.MonthlyIncome), 0) AS avg_monthly_income
    FROM fact_employee_survey f
    JOIN dim_department_role dr ON f.RoleKey = dr.RoleKey
    JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
    GROUP BY dr.Department, dr.JobRole
)
SELECT
    Department,
    JobRole,
    headcount,
    attrited_count,
    attrition_rate_pct,
    avg_monthly_income,
    RANK() OVER (PARTITION BY Department ORDER BY attrition_rate_pct DESC) AS dept_turnover_rank,
    DENSE_RANK() OVER (ORDER BY attrition_rate_pct DESC) AS company_turnover_rank
FROM role_summary
ORDER BY attrition_rate_pct DESC;


-- ----------------------------------------------------------------------------
-- Q4: Overtime Impact Across Departments (Conditional Aggregation + CTE)
-- Business Need: Quantify how much overtime accelerates attrition per department.
-- ----------------------------------------------------------------------------
SELECT
    dr.Department,
    c.OverTime,
    COUNT(*) AS headcount,
    SUM(f.AttritionFlag) AS attrited_count,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(f.WorkLifeBalance), 2) AS avg_wlb_score
FROM fact_employee_survey f
JOIN dim_department_role dr ON f.RoleKey = dr.RoleKey
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
GROUP BY dr.Department, c.OverTime
ORDER BY dr.Department, c.OverTime DESC;


-- ----------------------------------------------------------------------------
-- Q5: Salary Quartiles (NTILE) & Attrition Rate by Income Tier
-- Business Need: Test whether lower-paid quartiles experience sharper turnover.
-- ----------------------------------------------------------------------------
WITH income_quartiles AS (
    SELECT
        f.EmployeeNumber,
        f.AttritionFlag,
        c.MonthlyIncome,
        c.PercentSalaryHike,
        NTILE(4) OVER (ORDER BY c.MonthlyIncome) AS income_quartile
    FROM fact_employee_survey f
    JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
)
SELECT
    income_quartile,
    CASE income_quartile
        WHEN 1 THEN 'Q1 (Lowest 25%)'
        WHEN 2 THEN 'Q2 (Lower-Mid)'
        WHEN 3 THEN 'Q3 (Upper-Mid)'
        WHEN 4 THEN 'Q4 (Top 25%)'
    END AS quartile_label,
    COUNT(*) AS headcount,
    MIN(MonthlyIncome) AS min_income,
    MAX(MonthlyIncome) AS max_income,
    ROUND(AVG(MonthlyIncome), 2) AS avg_income,
    SUM(AttritionFlag) AS attrited_count,
    ROUND(AVG(AttritionFlag) * 100.0, 2) AS attrition_rate_pct
FROM income_quartiles
GROUP BY income_quartile
ORDER BY income_quartile;


-- ----------------------------------------------------------------------------
-- Q6: Pay Gap Analysis — Retained vs. Attrited Within Same Job Role (JOIN + HAVING)
-- Business Need: Determine if leavers were paid less than peers in the exact same role.
-- ----------------------------------------------------------------------------
SELECT
    dr.JobRole,
    COUNT(*) AS total_headcount,
    ROUND(AVG(CASE WHEN f.AttritionFlag = 0 THEN c.MonthlyIncome END), 2) AS avg_income_retained,
    ROUND(AVG(CASE WHEN f.AttritionFlag = 1 THEN c.MonthlyIncome END), 2) AS avg_income_attrited,
    ROUND(
        AVG(CASE WHEN f.AttritionFlag = 1 THEN c.MonthlyIncome END)
        - AVG(CASE WHEN f.AttritionFlag = 0 THEN c.MonthlyIncome END),
        2
    ) AS attrited_minus_retained_gap
FROM fact_employee_survey f
JOIN dim_department_role dr ON f.RoleKey = dr.RoleKey
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
GROUP BY dr.JobRole
HAVING SUM(f.AttritionFlag) >= 5
ORDER BY attrited_minus_retained_gap ASC;


-- ----------------------------------------------------------------------------
-- Q7: Early-Tenure Flight Risk by Tenure Band & Cumulative Attrition Share (Window)
-- Business Need: Identify which tenure window drives the largest share of exits.
-- ----------------------------------------------------------------------------
WITH tenure_stats AS (
    SELECT
        f.TenureBand,
        CASE f.TenureBand
            WHEN '0-1 Yrs' THEN 1
            WHEN '2-4 Yrs' THEN 2
            WHEN '5-9 Yrs' THEN 3
            ELSE 4
        END AS band_order,
        COUNT(*) AS headcount,
        SUM(f.AttritionFlag) AS attrited_count,
        ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct
    FROM fact_employee_survey f
    GROUP BY f.TenureBand
)
SELECT
    TenureBand,
    headcount,
    attrited_count,
    attrition_rate_pct,
    ROUND(attrited_count * 100.0 / SUM(attrited_count) OVER (), 2) AS pct_of_all_exits,
    ROUND(
        SUM(attrited_count) OVER (ORDER BY band_order) * 100.0
        / SUM(attrited_count) OVER (),
        2
    ) AS cumulative_exit_pct
FROM tenure_stats
ORDER BY band_order;


-- ----------------------------------------------------------------------------
-- Q8: Promotion Stagnation & Manager Tenure Effect on Turnover
-- Business Need: Evaluate whether stalled promotions or new managers trigger exits.
-- ----------------------------------------------------------------------------
SELECT
    CASE
        WHEN f.YearsSinceLastPromotion = 0 THEN '0 Yrs (Recent Promo/New)'
        WHEN f.YearsSinceLastPromotion BETWEEN 1 AND 2 THEN '1-2 Yrs'
        WHEN f.YearsSinceLastPromotion BETWEEN 3 AND 5 THEN '3-5 Yrs'
        ELSE '6+ Yrs Stagnant'
    END AS promo_wait_band,
    COUNT(*) AS headcount,
    SUM(f.AttritionFlag) AS attrited_count,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(f.YearsAtCompany), 2) AS avg_tenure_yrs,
    ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income
FROM fact_employee_survey f
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
GROUP BY promo_wait_band
ORDER BY attrition_rate_pct DESC;


-- ----------------------------------------------------------------------------
-- Q9: Burnout Matrix — Work-Life Balance × OverTime Compounding Risk
-- Business Need: Measure the compounding effect of poor work-life balance + overtime.
-- ----------------------------------------------------------------------------
SELECT
    f.WorkLifeBalance,
    f.WorkLifeBalanceLabel,
    c.OverTime,
    COUNT(*) AS headcount,
    SUM(f.AttritionFlag) AS attrited_count,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct
FROM fact_employee_survey f
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
GROUP BY f.WorkLifeBalance, f.WorkLifeBalanceLabel, c.OverTime
ORDER BY f.WorkLifeBalance ASC, c.OverTime DESC;


-- ----------------------------------------------------------------------------
-- Q10: Retention Impact of Equity (StockOptionLevel) & Business Travel
-- Business Need: Assess whether stock grants buffer frequent travelers against exit.
-- ----------------------------------------------------------------------------
SELECT
    e.BusinessTravel,
    c.StockOptionLevel,
    COUNT(*) AS headcount,
    SUM(f.AttritionFlag) AS attrited_count,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct
FROM fact_employee_survey f
JOIN dim_employees e ON f.EmployeeNumber = e.EmployeeNumber
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
GROUP BY e.BusinessTravel, c.StockOptionLevel
ORDER BY e.BusinessTravel, c.StockOptionLevel;


-- ----------------------------------------------------------------------------
-- Q11: Demographic Segmentation — Age Group × Marital Status Attrition Hotspots
-- Business Need: Understand workforce life-stage mobility patterns.
-- ----------------------------------------------------------------------------
SELECT
    e.AgeGroup,
    e.MaritalStatus,
    COUNT(*) AS headcount,
    SUM(f.AttritionFlag) AS attrited_count,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct
FROM fact_employee_survey f
JOIN dim_employees e ON f.EmployeeNumber = e.EmployeeNumber
GROUP BY e.AgeGroup, e.MaritalStatus
HAVING COUNT(*) >= 15
ORDER BY attrition_rate_pct DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Q12: High-Performer Flight Risk ("Regrettable Attrition")
-- Business Need: Check if top performers (Rating = 4) are leaving due to under-compensation.
-- ----------------------------------------------------------------------------
SELECT
    f.PerformanceRating,
    f.PerformanceRatingLabel,
    f.Attrition,
    COUNT(*) AS headcount,
    ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income,
    ROUND(AVG(c.PercentSalaryHike), 2) AS avg_salary_hike_pct,
    ROUND(AVG(c.SalaryVsRoleMedianRatio), 3) AS avg_compa_ratio_vs_role_median,
    ROUND(AVG(f.OverallSatisfactionScore), 2) AS avg_satisfaction_score
FROM fact_employee_survey f
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
GROUP BY f.PerformanceRating, f.PerformanceRatingLabel, f.Attrition
ORDER BY f.PerformanceRating DESC, f.Attrition DESC;


-- ----------------------------------------------------------------------------
-- Q13: Underpaid Relative to Role Peers — SalaryVsRoleMedianRatio Subquery
-- Business Need: Compare attrition among employees paid below 85% vs above 115% of role median.
-- ----------------------------------------------------------------------------
SELECT
    pay_position,
    COUNT(*) AS headcount,
    SUM(AttritionFlag) AS attrited_count,
    ROUND(AVG(AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(MonthlyIncome), 2) AS avg_monthly_income
FROM (
    SELECT
        f.EmployeeNumber,
        f.AttritionFlag,
        c.MonthlyIncome,
        CASE
            WHEN c.SalaryVsRoleMedianRatio < 0.85 THEN 'Below Role Median (<85%)'
            WHEN c.SalaryVsRoleMedianRatio BETWEEN 0.85 AND 1.15 THEN 'At Market (85%-115%)'
            ELSE 'Above Role Median (>115%)'
        END AS pay_position
    FROM fact_employee_survey f
    JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
) AS comp_bands
GROUP BY pay_position
ORDER BY attrition_rate_pct DESC;


-- ----------------------------------------------------------------------------
-- Q14: Commute Distance & Satisfaction Interaction
-- Business Need: Determine whether long commutes amplify low job satisfaction exits.
-- ----------------------------------------------------------------------------
SELECT
    e.DistanceBand,
    CASE WHEN f.JobSatisfaction <= 2 THEN 'Low/Med Satisfaction (1-2)' ELSE 'High Satisfaction (3-4)' END AS satisfaction_tier,
    COUNT(*) AS headcount,
    SUM(f.AttritionFlag) AS attrited_count,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct
FROM fact_employee_survey f
JOIN dim_employees e ON f.EmployeeNumber = e.EmployeeNumber
GROUP BY e.DistanceBand, satisfaction_tier
ORDER BY attrition_rate_pct DESC;


-- ----------------------------------------------------------------------------
-- Q15: Top 3 Highest-Paid Employees & Attrition Status Per Department (Window)
-- Business Need: Benchmark senior compensation distribution across departments.
-- ----------------------------------------------------------------------------
WITH ranked_earners AS (
    SELECT
        dr.Department,
        dr.JobRole,
        e.EmployeeNumber,
        e.JobLevel,
        c.MonthlyIncome,
        f.Attrition,
        DENSE_RANK() OVER (PARTITION BY dr.Department ORDER BY c.MonthlyIncome DESC) AS salary_rank_in_dept
    FROM fact_employee_survey f
    JOIN dim_employees e ON f.EmployeeNumber = e.EmployeeNumber
    JOIN dim_department_role dr ON f.RoleKey = dr.RoleKey
    JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
)
SELECT
    Department,
    salary_rank_in_dept,
    EmployeeNumber,
    JobRole,
    JobLevel,
    MonthlyIncome,
    Attrition
FROM ranked_earners
WHERE salary_rank_in_dept <= 3
ORDER BY Department, salary_rank_in_dept;


-- ----------------------------------------------------------------------------
-- Q16: Active Workforce Flight-Risk Watchlist & Estimated Replacement Cost
-- Business Need: Actionable HR list of active High-Risk employees & budget exposure.
-- Assumption: Replacement cost modeled at 1.0x Annual Income (conservative SHRM mid-point).
-- ----------------------------------------------------------------------------
SELECT
    dr.Department,
    f.RiskTier,
    COUNT(*) AS active_headcount,
    ROUND(AVG(f.AttritionRiskScore), 1) AS avg_risk_score,
    SUM(c.AnnualIncome) AS annual_payroll_at_risk_usd,
    ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income
FROM fact_employee_survey f
JOIN dim_department_role dr ON f.RoleKey = dr.RoleKey
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
WHERE f.AttritionFlag = 0
GROUP BY dr.Department, f.RiskTier
ORDER BY dr.Department,
    CASE f.RiskTier
        WHEN 'High Risk' THEN 1
        WHEN 'Medium Risk' THEN 2
        ELSE 3
    END;
