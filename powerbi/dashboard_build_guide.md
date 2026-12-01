# Power BI Interactive Dashboard Build Guide

This blueprint produces a 4-page executive HR Workforce & Attrition Analytics dashboard using the custom theme (`data_model_and_theme.json`) and DAX library (`dax_measures.md`).

---

## Step 1: Import Data & Apply Theme
1. Open **Power BI Desktop** → **Get Data** → **Text/CSV** (or **MySQL database** pointing to `hr_workforce_analytics`).
2. Load the four tables from `data/processed/`:
   - `dim_department_role.csv`
   - `dim_employees.csv`
   - `dim_compensation.csv`
   - `fact_employee_survey.csv`
3. In **View → Themes → Browse for themes**, select `powerbi/data_model_and_theme.json`.
4. Verify relationships in **Model View** per `powerbi/dax_measures.md` (Section 1).
5. Create the `_Measures` table and add all 26 DAX measures + 2 What-If parameters.
6. Set Sort-By columns for clean axis ordering:
   - Create helper sort columns or sort `AgeGroup`, `TenureBand`, `IncomeBracket`, `WorkLifeBalanceLabel`, and `JobSatisfactionLabel` by their numeric counterparts (`Education`, `WorkLifeBalance`, `JobSatisfaction`, etc.).

---

## Step 2: Global Header & Slicer Pane (Apply Across Pages 1–3)
- **Top Banner (`1280 x 72 px`):** Dark Navy `#1F4E79` header bar with Dashboard Title (`HR Workforce & Attrition Analytics`), dynamic subtitle card (`[KPI Subtitle Dynamic]`), and a **Reset Filters** bookmark button.
- **Left/Top Slicer Bar:**
  - `dim_department_role[Department]` (Tile / Dropdown)
  - `dim_employees[JobLevelLabel]` (Dropdown)
  - `dim_compensation[OverTime]` (Horizontal Chiclet / Tile)
  - `dim_employees[Gender]` & `dim_employees[AgeGroup]` (Dropdowns)

---

## Page 1: Executive Workforce Overview
**Purpose:** Immediate C-suite snapshot of headcount, attrition volume, departmental hotspots, and demographics.

| Zone | Visual Type | Fields & Measures | Formatting / Insights |
|---|---|---|---|
| Top KPI Row (6 Cards) | New Card Visual | `[Total Employees]`, `[Active Employees]`, `[Attrited Employees]`, `[Attrition Rate %]`, `[Avg Monthly Income]`, `[Historical Replacement Cost ($)]` | Display `[Attrition Rate %]` with conditional callout color (`>16.1%` = `#D95F02`) |
| Middle Left | Clustered Bar Chart | Y: `dim_department_role[Department]`, X: `[Attrition Rate %]` + `[Share of Total Exits %]` | Add constant reference line at `16.12%` Company Avg |
| Middle Right | Horizontal Bar Chart (Sorted Desc) | Y: `dim_department_role[JobRole]`, X: `[Attrition Rate %]`, Tooltip: `[Attrited Employees]`, `[Total Employees]` | Conditional bar color: Orange `#D95F02` if `[Attrition Rate %] > 0.1612` else Teal `#2B8CBE` |
| Bottom Left | Stacked Column / Line Combo | X: `fact_employee_survey[TenureBand]`, Column Y: `[Total Employees]`, Line Y: `[Attrition Rate %]` | Highlights early-tenure cliff (`34.9%` in `0-1 Yrs`) |
| Bottom Right | Clustered Bar Chart | Y: `dim_employees[AgeGroup]`, Legend: `dim_employees[MaritalStatus]`, X: `[Attrition Rate %]` | Exposes `18-25 Single` (`47.6%`) hotspot |

---

## Page 2: Compensation & Pay Equity Analysis
**Purpose:** Prove how compensation levels, peer compa-ratio, job level, and salary hikes relate to attrition.

| Zone | Visual Type | Fields & Measures | Formatting / Insights |
|---|---|---|---|
| Top KPI Row (4 Cards) | Card Visuals | `[Median Monthly Income]`, `[Avg Income (Retained)]`, `[Avg Income (Attrited)]`, `[Pay Gap (Attrited vs Retained)]` | Shows `-$2,002` median gap (`$3,202` vs `$5,204`) |
| Center Left | Scatter Plot | X: `dim_employees[TotalWorkingYears]`, Y: `dim_compensation[MonthlyIncome]`, Legend: `fact_employee_survey[Attrition]`, Play/Detail: `EmployeeNumber` | Demonstrates attrition clustering below market trajectory |
| Center Right | Line & Clustered Column | X: `dim_employees[JobLevelLabel]`, Column: `[Median Monthly Income]`, Line: `[Attrition Rate %]` | Shows Level 1 turnover vs Level 4-5 retention |
| Bottom Left | Clustered Bar Chart | Y: `dim_department_role[JobRole]`, X: `[Avg Income (Retained)]` vs `[Avg Income (Attrited)]` | Reveals internal pay deficits in HR, Research Scientist, Sales Rep |
| Bottom Right | Bar Chart (Quartiles) | X: `dim_compensation[IncomeBracket]`, Y: `[Attrition Rate %]`, Tooltip: `[Underpaid Headcount (<85% Role Median)]` | Shows Q1 (`29.35%`) vs Q4 (`10.35%`) turnover |

---

## Page 3: Retention, Burnout & Engagement Drivers
**Purpose:** Diagnose controllable operational drivers: overtime, work-life balance, promotion wait, manager stability, and travel.

| Zone | Visual Type | Fields & Measures | Formatting / Insights |
|---|---|---|---|
| Top Left | Matrix Heatmap | Rows: `fact_employee_survey[WorkLifeBalanceLabel]`, Columns: `dim_compensation[OverTime]`, Values: `[Attrition Rate %]` | Apply background color gradient (`#FFFFFF` → `#C0392B`); highlights `45.5%` Bad WLB + OverTime cell |
| Top Right | Clustered Column | X: `dim_compensation[StockOptionLevel]`, Legend: `dim_employees[BusinessTravel]`, Y: `[Attrition Rate %]` | Highlights `34.7%` attrition in Frequent Travelers with 0 stock options |
| Bottom Left | Clustered Column | X: `fact_employee_survey[JobSatisfactionLabel]`, Y: `[Attrition Rate %]`, Line: `[Avg Satisfaction Score]` | Compare Low vs Very High satisfaction |
| Bottom Right | Bar / Ribbon Chart | X: `dim_employees[DistanceBand]`, Legend: `fact_employee_survey[JobSatisfactionLabel]`, Y: `[Attrition Rate %]` | Shows commute friction (`28.2%` when Far + Low/Med satisfaction) |

---

## Page 4: High-Risk Watchlist, What-If ROI Simulator & Drill-Through
**Purpose:** Convert analytics into an actionable HR intervention queue and financial business case.

| Zone | Visual Type | Fields & Measures | Formatting / Insights |
|---|---|---|---|
| Top Left (What-If Panel) | 2 Slicer Sliders + 3 KPI Cards | Parameters: `Replacement Cost Multiplier`, `Target Attrition Reduction %`; Cards: `[Active High-Risk Headcount]`, `[Active High-Risk Payroll Exposure]`, `[Projected Savings from Retention ($)]` | Interactive CFO/CHRO ROI calculator |
| Main Table | Interactive Table | Filter: `fact_employee_survey[Attrition] = "No"`; Columns: `EmployeeNumber`, `Department`, `JobRole`, `JobLevel`, `MonthlyIncome`, `SalaryVsRoleMedianRatio`, `OverTime`, `YearsAtCompany`, `AttritionRiskScore`, `RiskTier` | Sort by `AttritionRiskScore DESC`; conditional icon/badge on `RiskTier` |
| Drill-Through Page (`Employee Profile`) | Multi-Row Card + Gauge | Drill-through field: `dim_employees[EmployeeNumber]` | Displays full compensation, satisfaction scores, manager tenure, and risk drivers for any single employee |
