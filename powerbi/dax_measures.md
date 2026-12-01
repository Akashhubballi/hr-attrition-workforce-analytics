# Power BI DAX Measures Library & Star-Schema Model

## 1. Star-Schema Data Model Relationships

Load the four CSV files from `data/processed/` (or connect directly to MySQL `hr_workforce_analytics`) and verify these exact relationships in **Model View**:

| From Table (Many / Fact) | From Column | To Table (One / Dim) | To Column | Cardinality | Cross-Filter Direction |
|---|---|---|---|---|---|
| `fact_employee_survey` | `EmployeeNumber` | `dim_employees` | `EmployeeNumber` | 1 : 1 | Both (or Single from `dim_employees` → `fact_employee_survey`) |
| `fact_employee_survey` | `RoleKey` | `dim_department_role` | `RoleKey` | Many : 1 (`* : 1`) | Single (`dim_department_role` → `fact_employee_survey`) |
| `dim_compensation` | `EmployeeNumber` | `dim_employees` | `EmployeeNumber` | 1 : 1 | Single (`dim_employees` → `dim_compensation`) |

> **Tip:** Create a dedicated empty Measures Table named `_Measures` (`Home -> Enter Data -> Name: _Measures`), create all DAX measures below inside `_Measures`, organize them into **Display Folders**, and hide the dummy `Column1` column.

---

## 2. Folder: `01_Headcount_&_Attrition`

```dax
Total Employees =
COUNTROWS ( fact_employee_survey )
```

```dax
Attrited Employees =
SUM ( fact_employee_survey[AttritionFlag] )
```

```dax
Active Employees =
[Total Employees] - [Attrited Employees]
```

```dax
Attrition Rate % =
DIVIDE ( [Attrited Employees], [Total Employees], 0 )
```

```dax
Retention Rate % =
1 - [Attrition Rate %]
```

```dax
Company Avg Attrition Rate % =
CALCULATE (
    [Attrition Rate %],
    ALL ( dim_department_role ),
    ALL ( dim_employees ),
    ALL ( dim_compensation )
)
```

```dax
Attrition Variance vs Avg (bps) =
( [Attrition Rate %] - [Company Avg Attrition Rate %] ) * 10000
```

```dax
Share of Total Exits % =
DIVIDE (
    [Attrited Employees],
    CALCULATE ( [Attrited Employees], ALLSELECTED ( fact_employee_survey ) ),
    0
)
```

---

## 3. Folder: `02_Compensation_&_Pay_Equity`

```dax
Avg Monthly Income =
AVERAGE ( dim_compensation[MonthlyIncome] )
```

```dax
Median Monthly Income =
MEDIAN ( dim_compensation[MonthlyIncome] )
```

```dax
Total Annual Payroll =
SUM ( dim_compensation[AnnualIncome] )
```

```dax
Avg Income (Retained) =
CALCULATE (
    [Avg Monthly Income],
    fact_employee_survey[AttritionFlag] = 0
)
```

```dax
Avg Income (Attrited) =
CALCULATE (
    [Avg Monthly Income],
    fact_employee_survey[AttritionFlag] = 1
)
```

```dax
Pay Gap (Attrited vs Retained) =
[Avg Income (Attrited)] - [Avg Income (Retained)]
```

```dax
Avg Compa-Ratio vs Role Median =
AVERAGE ( dim_compensation[SalaryVsRoleMedianRatio] )
```

```dax
Underpaid Headcount (<85% Role Median) =
CALCULATE (
    [Total Employees],
    dim_compensation[SalaryVsRoleMedianRatio] < 0.85
)
```

---

## 4. Folder: `03_Retention_&_Satisfaction`

```dax
Avg Company Tenure (Yrs) =
AVERAGE ( fact_employee_survey[YearsAtCompany] )
```

```dax
Avg Years Since Promotion =
AVERAGE ( fact_employee_survey[YearsSinceLastPromotion] )
```

```dax
OverTime Headcount =
CALCULATE (
    [Total Employees],
    dim_compensation[OverTimeFlag] = 1
)
```

```dax
OverTime Share % =
DIVIDE ( [OverTime Headcount], [Total Employees], 0 )
```

```dax
OverTime Attrition Rate % =
CALCULATE (
    [Attrition Rate %],
    dim_compensation[OverTimeFlag] = 1
)
```

```dax
Non-OverTime Attrition Rate % =
CALCULATE (
    [Attrition Rate %],
    dim_compensation[OverTimeFlag] = 0
)
```

```dax
Avg Satisfaction Score =
AVERAGE ( fact_employee_survey[OverallSatisfactionScore] )
```

```dax
High-Performer Attrited Count =
CALCULATE (
    [Attrited Employees],
    fact_employee_survey[PerformanceRating] = 4
)
```

---

## 5. Folder: `04_Risk_Scoring_&_WhatIf`

Create two **Numeric Range What-If Parameters** in Power BI (`Modeling -> New parameter -> Numeric range`):
1. `Replacement Cost Multiplier` (Min `0.5`, Max `2.0`, Increment `0.1`, Default `1.0`)
2. `Target Attrition Reduction %` (Min `0.05`, Max `0.50`, Increment `0.05`, Default `0.25`)

```dax
Active High-Risk Headcount =
CALCULATE (
    [Active Employees],
    fact_employee_survey[RiskTier] = "High Risk"
)
```

```dax
Active High-Risk Payroll Exposure =
CALCULATE (
    [Total Annual Payroll],
    fact_employee_survey[AttritionFlag] = 0,
    fact_employee_survey[RiskTier] = "High Risk"
)
```

```dax
Historical Replacement Cost ($) =
VAR Multiplier = SELECTEDVALUE ( 'Replacement Cost Multiplier'[Replacement Cost Multiplier], 1.0 )
RETURN
SUMX (
    FILTER ( fact_employee_survey, fact_employee_survey[AttritionFlag] = 1 ),
    RELATED ( dim_compensation[AnnualIncome] ) * Multiplier
)
```

```dax
Projected Savings from Retention ($) =
[Historical Replacement Cost ($)]
    * SELECTEDVALUE ( 'Target Attrition Reduction %'[Target Attrition Reduction %], 0.25 )
```

```dax
Risk Tier Color =
SWITCH (
    SELECTEDVALUE ( fact_employee_survey[RiskTier] ),
    "High Risk", "#C0392B",
    "Medium Risk", "#D95F02",
    "Low Risk", "#2F855A",
    "#6C757D"
)
```

```dax
KPI Subtitle Dynamic =
VAR Dept = SELECTEDVALUE ( dim_department_role[Department], "All Departments" )
VAR OT = SELECTEDVALUE ( dim_compensation[OverTime], "All OverTime Statuses" )
RETURN
"Scope: " & Dept & " | OverTime: " & OT
```
