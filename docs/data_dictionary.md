# HR Analytics Data Dictionary

## 1. Raw Dataset Source
- **Dataset:** IBM HR Analytics Employee Attrition & Performance (`WA_Fn-UseC_-HR-Employee-Attrition.csv`)
- **Raw Dimensions:** 1,470 rows × 35 columns
- **Dropped Constant Columns (Zero Variance):** `EmployeeCount` (1), `Over18` (`Y`), `StandardHours` (80)
- **Cleaned Flat Dataset:** `data/processed/hr_attrition_cleaned.csv` (1,470 rows × 53 columns)

---

## 2. Normalized Star-Schema Tables (`data/processed/` & MySQL `hr_workforce_analytics`)

### `dim_department_role` (11 rows × 3 columns)
| Column | Type | Description |
|---|---|---|
| `RoleKey` | INT (PK) | Surrogate key for unique `(Department, JobRole)` combinations |
| `Department` | VARCHAR(60) | Organizational unit (`Sales`, `Research & Development`, `Human Resources`) |
| `JobRole` | VARCHAR(80) | Functional job role (9 distinct titles; `Manager` spans all 3 departments) |

### `dim_employees` (1,470 rows × 16 columns)
| Column | Type | Description |
|---|---|---|
| `EmployeeNumber` | INT (PK) | Unique employee identifier |
| `Age` | TINYINT | Employee age in years (18–60) |
| `AgeGroup` | VARCHAR(15) | Engineered age cohort (`18-25`, `26-35`, `36-45`, `46-55`, `56+`) |
| `Gender` | VARCHAR(15) | Employee gender (`Female`, `Male`) |
| `MaritalStatus` | VARCHAR(20) | `Single`, `Married`, `Divorced` |
| `Education` | TINYINT | Ordinal education level (`1`–`5`) |
| `EducationLabel` | VARCHAR(30) | Mapped label (`Below College` to `Doctor`) |
| `EducationField` | VARCHAR(50) | Academic field (`Life Sciences`, `Medical`, `Marketing`, etc.) |
| `DistanceFromHome` | SMALLINT | One-way commute distance in miles |
| `DistanceBand` | VARCHAR(25) | Engineered commute tier (`Near (1-5 mi)`, `Moderate (6-15 mi)`, `Far (16+ mi)`) |
| `BusinessTravel` | VARCHAR(30) | Travel cadence (`Non-Travel`, `Travel_Rarely`, `Travel_Frequently`) |
| `NumCompaniesWorked` | TINYINT | Prior employers count |
| `TotalWorkingYears` | TINYINT | Total career experience in years |
| `RoleKey` | INT (FK) | Foreign key to `dim_department_role` |
| `JobLevel` | TINYINT | Career grade (`1` Entry to `5` Executive) |
| `JobLevelLabel` | VARCHAR(30) | Mapped seniority label |

### `dim_compensation` (1,470 rows × 13 columns)
| Column | Type | Description |
|---|---|---|
| `EmployeeNumber` | INT (PK/FK) | Unique employee identifier |
| `MonthlyIncome` | INT | Base monthly salary (USD) |
| `AnnualIncome` | INT | Engineered `MonthlyIncome * 12` |
| `IncomeBracket` | VARCHAR(30) | Engineered pay band (`Low (<$3k)` to `High ($10k+)`) |
| `RoleMedianIncome` | INT | Peer median `MonthlyIncome` for the employee's `JobRole` |
| `SalaryVsRoleMedianRatio` | DECIMAL(6,3) | Internal compa-ratio (`MonthlyIncome / RoleMedianIncome`) |
| `DailyRate`, `HourlyRate`, `MonthlyRate` | INT | Secondary payroll rate metrics |
| `PercentSalaryHike` | TINYINT | Most recent annual salary increase (%) |
| `StockOptionLevel` | TINYINT | Equity grant tier (`0`–`3`) |
| `OverTime` | VARCHAR(5) | `Yes` / `No` overtime status |
| `OverTimeFlag` | TINYINT(1) | Binary flag (`1` = Yes, `0` = No) |

### `fact_employee_survey` (1,470 rows × 26 columns)
| Column | Type | Description |
|---|---|---|
| `EmployeeNumber` | INT (PK/FK) | Unique employee identifier |
| `RoleKey` | INT (FK) | Foreign key to `dim_department_role` |
| `Attrition` | VARCHAR(5) | Target outcome (`Yes` / `No`) |
| `AttritionFlag` | TINYINT(1) | Binary target (`1` = Attrited, `0` = Retained) |
| `YearsAtCompany` | TINYINT | Company tenure in years |
| `TenureBand` | VARCHAR(20) | Engineered tenure band (`0-1 Yrs`, `2-4 Yrs`, `5-9 Yrs`, `10+ Yrs`) |
| `YearsInCurrentRole` | TINYINT | Years in current role |
| `YearsSinceLastPromotion` | TINYINT | Years since last promotion |
| `YearsWithCurrManager` | TINYINT | Years reporting to current manager |
| `PromotionStagnationRatio` | DECIMAL(6,3) | `YearsSinceLastPromotion / (YearsAtCompany + 1)` |
| `TrainingTimesLastYear` | TINYINT | Training sessions completed in prior year |
| `EnvironmentSatisfaction` (+ `Label`) | TINYINT / VARCHAR | Work environment rating (`1` Low – `4` Very High) |
| `JobSatisfaction` (+ `Label`) | TINYINT / VARCHAR | Job satisfaction rating (`1` Low – `4` Very High) |
| `RelationshipSatisfaction` (+ `Label`) | TINYINT / VARCHAR | Peer/manager relationship rating (`1`–`4`) |
| `WorkLifeBalance` (+ `Label`) | TINYINT / VARCHAR | Work-life balance rating (`1` Bad – `4` Best) |
| `JobInvolvement` (+ `Label`) | TINYINT / VARCHAR | Job involvement score (`1`–`4`) |
| `PerformanceRating` (+ `Label`) | TINYINT / VARCHAR | Annual performance score (`3` Excellent, `4` Outstanding) |
| `OverallSatisfactionScore` | DECIMAL(4,2) | Mean of the 4 satisfaction & work-life scores |
| `AttritionRiskScore` | SMALLINT | Heuristic risk index (`0`–`100`) combining overtime, tenure, level, satisfaction, WLB, and stock options |
| `RiskTier` | VARCHAR(20) | `Low Risk` (0–24), `Medium Risk` (25–49), `High Risk` (50–100) |
