# HR Employee Attrition & Workforce Analytics

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-NumPy-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![MySQL](https://img.shields.io/badge/SQL-MySQL%208.0%2B-4479A1?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Power BI](https://img.shields.io/badge/BI-Power%20BI%20Desktop-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)

An end-to-end, reproducible **People Analytics** project analyzing employee demographics, compensation equity, burnout drivers, and retention risk across **1,470 employee records**.

Built using **Python (Pandas, NumPy, Matplotlib, Seaborn, SciPy, Scikit-Learn)**, **MySQL 8.0+ (Star Schema + 16 Business SQL Queries)**, **Power BI (26 DAX Measures + 4-Page Executive Dashboard Blueprint)**, and **Streamlit (Interactive HR Analytics Dashboard)**.

---

## 🚀 Interactive Streamlit Dashboard

An interactive dashboard that helps explore workforce composition, employee attrition, compensation, satisfaction, and risk indicators.

### Live Dashboard

**[View Interactive HR Analytics Dashboard](ADD_YOUR_STREAMLIT_APP_URL_HERE)**

*Replace the placeholder with your actual Streamlit Community Cloud URL after deployment.*

### Dashboard Features

| Dashboard Page | Features |
|---|---|
| Executive Overview | Workforce KPIs, active employees, attrition count, and attrition rate |
| Attrition Analysis | Attrition by overtime, age group, tenure, and marital status |
| Department & Job Roles | Department-wise and job-role-wise attrition comparisons |
| Compensation Analysis | Salary distributions, income by job role, and salary versus experience |
| Employee Risk & Satisfaction | Risk tier distribution, risk scores, and satisfaction indicators |
| Data Explorer | Interactive employee records, filters, search, and CSV download |

### Dashboard Technologies

- Python
- Pandas
- Streamlit
- Plotly

### Run the Dashboard Locally

```bash
pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Open the dashboard at:

`http://localhost:8501`

---

## Executive Snapshot

| Metric | Value | Key Insight |
|---|---:|---|
| **Total Workforce** | **1,470** | 1,233 Active / 237 Attrited |
| **Overall Attrition Rate** | **16.12%** | **$13.61M** departed annual payroll (1.0x replacement exposure) |
| **Top Risk Driver (OverTime)** | **30.53% vs. 10.44%** | **2.9x higher** attrition for overtime workers (p = 8.16 × 10⁻²¹) |
| **Highest-Churn Role** | **Sales Representative (39.76%)** | Followed by Lab Technician (**23.94%**) & HR (**23.08%**) |
| **Pay Disparity (Median)** | **$3,202 vs. $5,204/mo** | Leavers earned **38.5% less** than retained peers (p = 2.95 × 10⁻¹⁴) |
| **Active High-Risk Watchlist** | **183 Employees** | **$11.22M** annual payroll currently at high flight risk |
| **Predictive Driver AUC** | **0.834 (LogReg)** | 5-fold cross-validated ROC-AUC isolating independent risk factors |

---

## Project Architecture & Folder Structure

```text
hr-attrition-workforce-analytics/
├── data/
│   ├── raw/
│   │   └── WA_Fn-UseC_-HR-Employee-Attrition.csv
│   └── processed/
│       ├── hr_attrition_cleaned.csv
│       ├── dim_department_role.csv
│       ├── dim_employees.csv
│       ├── dim_compensation.csv
│       └── fact_employee_survey.csv
├── notebooks/
│   ├── 01_data_cleaning_and_prep.ipynb
│   └── 02_eda_attrition_and_statistical_analysis.ipynb
├── src/
│   ├── download_data.py
│   ├── clean_data.py
│   ├── eda_visuals.py
│   ├── run_sql_verification.py
│   └── build_notebooks.py
├── sql/
│   ├── 01_schema_and_load_mysql.sql
│   ├── 02_data_quality_checks.sql
│   └── 03_hr_business_questions.sql
├── powerbi/
│   ├── data_model_and_theme.json
│   ├── dax_measures.md
│   └── dashboard_build_guide.md
├── reports/
│   ├── figures/
│   ├── eda_statistical_summary.json
│   ├── sql_query_results.md
│   └── executive_hr_insights_report.md
├── docs/
│   ├── data_dictionary.md
│   └── github_upload_guide.md
├── streamlit_app.py
├── requirements.txt
└── README.md
```

---

## Visual Highlights (Python / Seaborn / Matplotlib)

### 1. Department & Job Role Turnover Hotspots

![Department and Job Role Attrition](reports/figures/02_department_and_job_role_attrition.png)

### 2. Burnout Matrix: OverTime × Work-Life Balance

![OverTime and Work-Life Balance Heatmap](reports/figures/05_overtime_and_worklife_heatmap.png)

### 3. Salary Distribution & Job Level Analysis

![Salary Distribution and Job Level](reports/figures/03_salary_distribution_and_job_level.png)

### 4. Multivariate Attrition Driver Importance (5-Fold CV ROC-AUC = 0.834)

![Attrition Driver Feature Importance](reports/figures/08_attrition_driver_feature_importance.png)

---

## Stage-by-Stage Implementation

### Stage 1: Dataset Acquisition

- Uses the public **IBM HR Analytics Employee Attrition & Performance** dataset (`WA_Fn-UseC_-HR-Employee-Attrition.csv`, 1,470 rows × 35 columns).
- Automated via `python src/download_data.py` (or downloadable from Kaggle).

### Stage 2: Data Cleaning & Star-Schema Engineering (`src/clean_data.py`)

- Audited raw data: **0 nulls**, **0 duplicate rows/keys**, **0 tenure anomalies**, and **3 zero-variance constant columns** (`EmployeeCount`, `Over18`, `StandardHours`) dropped.
- Includes defensive imputation, key deduplication, whitespace/casing normalization, and unit assertions on synthetic dirty edge cases.
- Engineered analytical features: `AttritionFlag`, `AgeGroup`, `TenureBand`, `IncomeBracket`, `DistanceBand`, `RoleMedianIncome`, `SalaryVsRoleMedianRatio`, `PromotionStagnationRatio`, `OverallSatisfactionScore`, `AttritionRiskScore`, and `RiskTier`.
- Normalized into a **4-table Star Schema** (`dim_department_role`, `dim_employees`, `dim_compensation`, `fact_employee_survey`).

### Stage 3: EDA & Statistical Rigor (`src/eda_visuals.py` & notebooks)

- **Chi-Square + Cramér's V:** Proved significant dependencies for `OverTime` (V = 0.243), `JobRole` (V = 0.231), `TenureBand` (V = 0.223), and `StockOptionLevel` (V = 0.198).
- **Mann-Whitney U:** Confirmed significant median gaps in `TotalWorkingYears` (7 vs. 10 yrs), `MonthlyIncome` ($3,202 vs. $5,204), and `YearsAtCompany` (3 vs. 6 yrs).
- **Multivariate Modeling:** 5-fold CV Logistic Regression (**ROC-AUC 0.834**) revealed that `Frequent Travel` (OR = 4.81), `Single` status (OR = 3.18), `OverTime` (OR = 2.13), and `YearsSinceLastPromotion` (OR = 1.68) elevate exit odds, whereas `YearsWithCurrManager` (OR = 0.61) and `YearsInCurrentRole` (OR = 0.62) stabilize retention.

### Stage 4: MySQL Analysis (`sql/`)

- [`sql/01_schema_and_load_mysql.sql`](sql/01_schema_and_load_mysql.sql): Creates `hr_workforce_analytics` with foreign keys, indexes, `LOAD DATA LOCAL INFILE` setup, and `vw_hr_analytics_master`.
- [`sql/03_hr_business_questions.sql`](sql/03_hr_business_questions.sql): Solves **16 business questions** using CTEs, multi-table `JOIN`s, subqueries, `GROUP BY`/`HAVING`, and Window Functions (`RANK()`, `DENSE_RANK()`, `NTILE(4)`, `SUM() OVER()`).
- All 16 queries were executed and verified in [`reports/sql_query_results.md`](reports/sql_query_results.md).

### Stage 5: Power BI Dashboard (`powerbi/`)

- **4-Page Interactive Report Blueprint:** Executive Overview → Compensation & Pay Equity → Burnout & Engagement Drivers → High-Risk Watchlist & What-If ROI Simulator + Employee Drill-Through.
- Includes **26 DAX Measures** ([`powerbi/dax_measures.md`](powerbi/dax_measures.md)) and an executive JSON theme ([`powerbi/data_model_and_theme.json`](powerbi/data_model_and_theme.json)).

### Stage 6: Interactive Streamlit Dashboard (`streamlit_app.py`)

- Developed a six-page interactive HR Analytics dashboard.
- Added sidebar filters for department, job role, gender, and overtime.
- Created interactive visualizations using Plotly.
- Included employee-level data exploration and filtered CSV downloads.
- Built with Streamlit, Pandas, and Plotly.

---

## Quickstart: Reproduce Locally

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Download raw dataset (if not already present)
python src/download_data.py

# 3. Clean data, run validation tests, and export Star-Schema CSVs + SQLite DB
python src/clean_data.py

# 4. Run EDA, statistical tests, ML driver models, and regenerate 8 PNG charts
python src/eda_visuals.py

# 5. Verify all 4 QA checks and 16 HR business SQL queries
python src/run_sql_verification.py

# 6. Launch the interactive Streamlit dashboard
python -m streamlit run streamlit_app.py
```

For full recommendations, see [`reports/executive_hr_insights_report.md`](reports/executive_hr_insights_report.md).

For publishing to GitHub, see [`docs/github_upload_guide.md`](docs/github_upload_guide.md).

---

## Important Note

This project uses the public IBM HR Analytics Employee Attrition & Performance sample dataset for educational and analytical purposes. Attrition risk scores and tiers are exploratory indicators and should not be used to make decisions about real individual employees.

---

## Author

**Akash Hubballi**

[GitHub](https://github.com/Akashhubballi) | [LinkedIn](https://www.linkedin.com/in/akash-hubballi/)
