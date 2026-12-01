# Verified SQL Query Results (Executed Against Star-Schema Database)

Database: `hr_analytics.db` (exact schema parity with MySQL `hr_workforce_analytics`).

## Data Quality Checks (`02_data_quality_checks.sql`)

### 1. Row-count parity check across all star-schema tables
| table_name | row_count |
| --- | --- |
| dim_department_role | 11 |
| dim_employees | 1470 |
| dim_compensation | 1470 |
| fact_employee_survey | 1470 |

### 2. Duplicate EmployeeNumber check (expected: 0 rows)
_0 rows returned (expected for integrity checks)._

### 3. Orphan foreign-key check (expected: 0 rows)
| orphan_fact_records |
| --- |
| 0 |

### 4. Null / domain validity check on critical KPI columns (expected: all 0)
| invalid_age | invalid_income | invalid_attrition | tenure_anomaly |
| --- | --- | --- | --- |
| 0 | 0 | 0 | 0 |

## 16 HR Business Questions (`03_hr_business_questions.sql`)

### Q1: Executive Workforce Baseline (Headcount, Attrition Rate, Avg Salary & Tenure)
_Rows returned: 1_

| total_employees | active_employees | attrited_employees | attrition_rate_pct | avg_monthly_income | avg_company_tenure_yrs | avg_employee_age |
| --- | --- | --- | --- | --- | --- | --- |
| 1470 | 1233 | 237 | 16.12 | 6502.93 | 7.01 | 36.92 |

### Q2: Department Attrition Share & Variance vs. Company Average (CTE + Window)
_Rows returned: 3_

| Department | headcount | attrited_count | share_of_total_attrition_pct | dept_attrition_rate_pct | variance_vs_company_avg_pts | avg_monthly_income |
| --- | --- | --- | --- | --- | --- | --- |
| Sales | 446 | 92 | 38.82 | 20.63 | 4.51 | 6959.17 |
| Human Resources | 63 | 12 | 5.06 | 19.05 | 2.93 | 6654.51 |
| Research & Development | 961 | 133 | 56.12 | 13.84 | -2.28 | 6281.25 |

### Q3: Job Role Turnover Ranking Within Each Department (JOIN + Window RANK)
_Rows returned: 11_

| Department | JobRole | headcount | attrited_count | attrition_rate_pct | avg_monthly_income | dept_turnover_rank | company_turnover_rank |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sales | Sales Representative | 83 | 33 | 39.76 | 2626 | 1 | 1 |
| Research & Development | Laboratory Technician | 259 | 62 | 23.94 | 3237 | 1 | 2 |
| Human Resources | Human Resources | 52 | 12 | 23.08 | 4236 | 1 | 3 |
| Sales | Sales Executive | 326 | 57 | 17.48 | 6924 | 2 | 4 |
| Research & Development | Research Scientist | 292 | 47 | 16.1 | 3240 | 2 | 5 |
| Research & Development | Manufacturing Director | 145 | 10 | 6.9 | 7295 | 3 | 6 |
| Research & Development | Healthcare Representative | 131 | 9 | 6.87 | 7529 | 4 | 7 |
| Research & Development | Manager | 54 | 3 | 5.56 | 17130 | 5 | 8 |
| Sales | Manager | 37 | 2 | 5.41 | 16987 | 3 | 9 |
| Research & Development | Research Director | 80 | 2 | 2.5 | 16034 | 6 | 10 |
| Human Resources | Manager | 11 | 0 | 0 | 18089 | 2 | 11 |

### Q4: Overtime Impact Across Departments (Conditional Aggregation + CTE)
_Rows returned: 6_

| Department | OverTime | headcount | attrited_count | attrition_rate_pct | avg_wlb_score |
| --- | --- | --- | --- | --- | --- |
| Human Resources | Yes | 17 | 5 | 29.41 | 2.88 |
| Human Resources | No | 46 | 7 | 15.22 | 2.93 |
| Research & Development | Yes | 271 | 74 | 27.31 | 2.7 |
| Research & Development | No | 690 | 59 | 8.55 | 2.73 |
| Sales | Yes | 128 | 48 | 37.5 | 2.77 |
| Sales | No | 318 | 44 | 13.84 | 2.84 |

### Q5: Salary Quartiles (NTILE) & Attrition Rate by Income Tier
_Rows returned: 4_

| income_quartile | quartile_label | headcount | min_income | max_income | avg_income | attrited_count | attrition_rate_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Q1 (Lowest 25%) | 368 | 1009 | 2911 | 2352.62 | 108 | 29.35 |
| 2 | Q2 (Lower-Mid) | 368 | 2911 | 4930 | 3963.87 | 52 | 14.13 |
| 3 | Q3 (Upper-Mid) | 367 | 4936 | 8380 | 6191.14 | 39 | 10.63 |
| 4 | Q4 (Top 25%) | 367 | 8381 | 19999 | 13522.33 | 38 | 10.35 |

### Q6: Pay Gap Analysis — Retained vs. Attrited Within Same Job Role (JOIN + HAVING)
_Rows returned: 8_

| JobRole | total_headcount | avg_income_retained | avg_income_attrited | attrited_minus_retained_gap |
| --- | --- | --- | --- | --- |
| Human Resources | 52 | 4391.75 | 3715.75 | -676 |
| Research Scientist | 292 | 3328.12 | 2780.47 | -547.65 |
| Sales Representative | 83 | 2798.44 | 2364.73 | -433.71 |
| Laboratory Technician | 259 | 3337.22 | 2919.26 | -417.97 |
| Manager | 102 | 17201.48 | 16797.4 | -404.08 |
| Manufacturing Director | 145 | 7289.93 | 7365.5 | 75.57 |
| Sales Executive | 326 | 6804.62 | 7489 | 684.38 |
| Healthcare Representative | 131 | 7453.56 | 8548.22 | 1094.66 |

### Q7: Early-Tenure Flight Risk by Tenure Band & Cumulative Attrition Share (Window)
_Rows returned: 4_

| TenureBand | headcount | attrited_count | attrition_rate_pct | pct_of_all_exits | cumulative_exit_pct |
| --- | --- | --- | --- | --- | --- |
| 0-1 Yrs | 215 | 75 | 34.88 | 31.65 | 31.65 |
| 2-4 Yrs | 365 | 66 | 18.08 | 27.85 | 59.49 |
| 5-9 Yrs | 524 | 58 | 11.07 | 24.47 | 83.97 |
| 10+ Yrs | 366 | 38 | 10.38 | 16.03 | 100 |

### Q8: Promotion Stagnation & Manager Tenure Effect on Turnover
_Rows returned: 4_

| promo_wait_band | headcount | attrited_count | attrition_rate_pct | avg_tenure_yrs | avg_monthly_income |
| --- | --- | --- | --- | --- | --- |
| 0 Yrs (Recent Promo/New) | 581 | 110 | 18.93 | 4.4 | 5499.64 |
| 6+ Yrs Stagnant | 215 | 35 | 16.28 | 13.8 | 9432.55 |
| 1-2 Yrs | 516 | 76 | 14.73 | 5.75 | 5945.66 |
| 3-5 Yrs | 158 | 16 | 10.13 | 11.46 | 8025.7 |

### Q9: Burnout Matrix — Work-Life Balance × OverTime Compounding Risk
_Rows returned: 8_

| WorkLifeBalance | WorkLifeBalanceLabel | OverTime | headcount | attrited_count | attrition_rate_pct |
| --- | --- | --- | --- | --- | --- |
| 1 | Bad | Yes | 22 | 10 | 45.45 |
| 1 | Bad | No | 58 | 15 | 25.86 |
| 2 | Good | Yes | 104 | 32 | 30.77 |
| 2 | Good | No | 240 | 26 | 10.83 |
| 3 | Better | Yes | 254 | 73 | 28.74 |
| 3 | Better | No | 639 | 54 | 8.45 |
| 4 | Best | Yes | 36 | 12 | 33.33 |
| 4 | Best | No | 117 | 15 | 12.82 |

### Q10: Retention Impact of Equity (StockOptionLevel) & Business Travel
_Rows returned: 12_

| BusinessTravel | StockOptionLevel | headcount | attrited_count | attrition_rate_pct |
| --- | --- | --- | --- | --- |
| Non-Travel | 0 | 60 | 9 | 15 |
| Non-Travel | 1 | 62 | 3 | 4.84 |
| Non-Travel | 2 | 16 | 0 | 0 |
| Non-Travel | 3 | 12 | 0 | 0 |
| Travel_Frequently | 0 | 121 | 42 | 34.71 |
| Travel_Frequently | 1 | 114 | 19 | 16.67 |
| Travel_Frequently | 2 | 28 | 5 | 17.86 |
| Travel_Frequently | 3 | 14 | 3 | 21.43 |
| Travel_Rarely | 0 | 450 | 103 | 22.89 |
| Travel_Rarely | 1 | 420 | 34 | 8.1 |
| Travel_Rarely | 2 | 114 | 7 | 6.14 |
| Travel_Rarely | 3 | 59 | 12 | 20.34 |

### Q11: Demographic Segmentation — Age Group × Marital Status Attrition Hotspots
_Rows returned: 10_

| AgeGroup | MaritalStatus | headcount | attrited_count | attrition_rate_pct |
| --- | --- | --- | --- | --- |
| 18-25 | Single | 63 | 30 | 47.62 |
| 26-35 | Single | 202 | 60 | 29.7 |
| 18-25 | Married | 45 | 13 | 28.89 |
| 56+ | Married | 23 | 4 | 17.39 |
| 46-55 | Single | 60 | 10 | 16.67 |
| 26-35 | Married | 268 | 38 | 14.18 |
| 26-35 | Divorced | 136 | 18 | 13.24 |
| 36-45 | Single | 133 | 17 | 12.78 |
| 46-55 | Married | 117 | 13 | 11.11 |
| 36-45 | Divorced | 115 | 10 | 8.7 |

### Q12: High-Performer Flight Risk ("Regrettable Attrition")
_Rows returned: 4_

| PerformanceRating | PerformanceRatingLabel | Attrition | headcount | avg_monthly_income | avg_salary_hike_pct | avg_compa_ratio_vs_role_median | avg_satisfaction_score |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | Outstanding | Yes | 37 | 3717.62 | 22.05 | 1.038 | 2.46 |
| 4 | Outstanding | No | 189 | 6822.16 | 21.81 | 1.082 | 2.74 |
| 3 | Excellent | Yes | 200 | 4984.94 | 13.81 | 1.063 | 2.56 |
| 3 | Excellent | No | 1044 | 6834.66 | 14.04 | 1.118 | 2.77 |

### Q13: Underpaid Relative to Role Peers — SalaryVsRoleMedianRatio Subquery
_Rows returned: 3_

| pay_position | headcount | attrited_count | attrition_rate_pct | avg_monthly_income |
| --- | --- | --- | --- | --- |
| Below Role Median (<85%) | 429 | 87 | 20.28 | 4302.21 |
| Above Role Median (>115%) | 495 | 77 | 15.56 | 7600.81 |
| At Market (85%-115%) | 546 | 73 | 13.37 | 7236.74 |

### Q14: Commute Distance & Satisfaction Interaction
_Rows returned: 6_

| DistanceBand | satisfaction_tier | headcount | attrited_count | attrition_rate_pct |
| --- | --- | --- | --- | --- |
| Far (16+ mi) | Low/Med Satisfaction (1-2) | 124 | 35 | 28.23 |
| Moderate (6-15 mi) | Low/Med Satisfaction (1-2) | 199 | 40 | 20.1 |
| Far (16+ mi) | High Satisfaction (3-4) | 205 | 33 | 16.1 |
| Near (1-5 mi) | Low/Med Satisfaction (1-2) | 246 | 37 | 15.04 |
| Moderate (6-15 mi) | High Satisfaction (3-4) | 310 | 42 | 13.55 |
| Near (1-5 mi) | High Satisfaction (3-4) | 386 | 50 | 12.95 |

### Q15: Top 3 Highest-Paid Employees & Attrition Status Per Department (Window)
_Rows returned: 9_

| Department | salary_rank_in_dept | EmployeeNumber | JobRole | JobLevel | MonthlyIncome | Attrition |
| --- | --- | --- | --- | --- | --- | --- |
| Human Resources | 1 | 1338 | Manager | 5 | 19717 | No |
| Human Resources | 2 | 1625 | Manager | 5 | 19658 | No |
| Human Resources | 3 | 1973 | Manager | 5 | 19636 | No |
| Research & Development | 1 | 259 | Manager | 5 | 19999 | No |
| Research & Development | 2 | 1035 | Research Director | 5 | 19973 | No |
| Research & Development | 3 | 1191 | Manager | 5 | 19943 | No |
| Sales | 1 | 1282 | Manager | 5 | 19847 | No |
| Sales | 2 | 1038 | Manager | 5 | 19845 | Yes |
| Sales | 3 | 1740 | Manager | 5 | 19833 | No |

### Q16: Active Workforce Flight-Risk Watchlist & Estimated Replacement Cost
_Rows returned: 9_

| Department | RiskTier | active_headcount | avg_risk_score | annual_payroll_at_risk_usd | avg_monthly_income |
| --- | --- | --- | --- | --- | --- |
| Human Resources | High Risk | 7 | 58.6 | 264816 | 3152.57 |
| Human Resources | Medium Risk | 24 | 36.5 | 2025768 | 7033.92 |
| Human Resources | Low Risk | 20 | 11 | 2205156 | 9188.15 |
| Research & Development | High Risk | 134 | 61.3 | 7894944 | 4909.79 |
| Research & Development | Medium Risk | 386 | 34.1 | 27683556 | 5976.59 |
| Research & Development | Low Risk | 308 | 10 | 30300420 | 8198.17 |
| Sales | High Risk | 42 | 56.1 | 3064464 | 6080.29 |
| Sales | Medium Risk | 133 | 33.3 | 11539548 | 7230.29 |
| Sales | Low Risk | 179 | 9.9 | 16118544 | 7503.98 |
