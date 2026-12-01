# Executive HR Workforce & Attrition Insights Report

## 1. Executive Summary
Across **1,470 employees** (**\$114.71M** total annual payroll), the organization experienced **237 voluntary/involuntary exits**, yielding an overall attrition rate of **16.12%** and **\$13.61M** in departed annual payroll (conservative **1.0x salary replacement cost = \$13.61M**).

Statistical hypothesis testing (**Chi-Square + Cramér's V**, **Mann-Whitney U**) and 5-fold cross-validated predictive modeling (**Logistic Regression ROC-AUC = 0.834**, **Random Forest ROC-AUC = 0.801**) confirm that attrition is **not random**—it is heavily concentrated in four preventable operational clusters:

1. **Overtime & Burnout:** Employees working overtime exit at **30.53%** (127/416) vs. **10.44%** (110/1,054) for non-overtime staff ($\chi^2 = 87.56, p = 8.16 \times 10^{-21}, V = 0.243$). Combining overtime with **Bad Work-Life Balance** pushes attrition to **45.45%**.
2. **Entry-Level & Early-Tenure Churn:** **60.3%** of all exits (143/237) occur at **Job Level 1** (**26.34%** attrition), and **59.5%** of exits occur within the first **4 years** (**34.88%** in `0–1 Yrs`).
3. **Compensation Compression & High-Performer Deficit:** Attrited employees earned a median of **\$3,202/mo** vs. **\$5,204/mo** for retained staff (**-38.5%**, $p = 2.95 \times 10^{-14}$). Critically, **Outstanding performers (Rating = 4)** who left earned **\$3,718/mo** on average vs. **\$6,822/mo** for retained Outstanding peers—despite receiving similar percentage hikes (**22.05%** vs. **21.81%**).
4. **Role & Equity Hotspots:** **Sales Representatives (39.76%)**, **Laboratory Technicians (23.94%)**, and **Human Resources specialists (23.08%)** experience severe churn, compounded by **0 Stock Options (24.41% attrition vs. 9.40% at Level 1)** and **Frequent Travel without equity (34.71%)**.

---

## 2. Key Analytical Findings (Verified via Python & SQL)

### A. Department & Role Hotspots
| Segment | Headcount | Exits | Attrition Rate | Avg Monthly Income |
|---|---:|---:|---:|---:|
| **Sales (Department)** | 446 | 92 | **20.63%** | \$6,959 |
| **Human Resources (Department)** | 63 | 12 | **19.05%** | \$6,655 |
| **Research & Development (Department)** | 961 | 133 | **13.84%** | \$6,281 |
| **Sales Representative (Role)** | 83 | 33 | **39.76%** | \$2,626 |
| **Laboratory Technician (Role)** | 259 | 62 | **23.94%** | \$3,237 |
| **Human Resources (Role)** | 52 | 12 | **23.08%** | \$4,236 |

### B. Compensation & Pay Equity Signals
- **Lowest Income Quartile (Q1: \$1,009–\$2,911/mo):** **29.35%** attrition (108 exits) vs. **10.35%** in Q4 (\$8,381–\$19,999/mo).
- **Below Role Median (<85% compa-ratio):** **20.28%** attrition (87/429) vs. **13.37%** for employees paid at market (`85%–115%` of role median).
- **Same-Role Pay Gaps:** Attrited employees earned less than retained peers in the exact same role across HR (**-\$676/mo**), Research Scientists (**-\$548/mo**), Sales Representatives (**-\$434/mo**), and Lab Technicians (**-\$418/mo**).

### C. Active Flight-Risk Exposure
Using our composite `AttritionRiskScore`, **183 active employees** currently fall into the **High-Risk** tier, representing **\$11,224,224** in annual payroll exposure:
- **Research & Development:** 134 High-Risk active staff (\$7.89M payroll)
- **Sales:** 42 High-Risk active staff (\$3.06M payroll)
- **Human Resources:** 7 High-Risk active staff (\$0.26M payroll)

---

## 3. Prioritized HR Recommendations & Expected Business Impact

| Priority | Target Segment | Actionable Recommendation | Expected Impact / KPI Target |
|---|---|---|---|
| **P1: Overtime Governance & Shift Balancing** | 416 OverTime staff (esp. Sales `37.5%` & R&D `27.3%`) | Institute a monthly overtime cap/alert (>20 hrs/mo), automate manager workload rebalancing, and mandate recovery days after frequent travel cycles. | Cutting overtime-driven churn by 25% saves **~32 exits/yr** (**~\$1.8M** replacement cost avoided at 1.0x avg attrited salary). |
| **P1:Targeted Base-Pay Market Correction** | Level 1 & `<85%` compa-ratio staff (`Sales Rep`, `Lab Tech`, `HR`, `Research Scientist`) & Rating-4 performers | Conduct an immediate pay-band floor adjustment for Outstanding performers below role median and move Q1 roles toward the 50th percentile rather than relying solely on % hikes on a low base. | Aligning underpaid roles to market (`85%–115%` band) targets a **~6.9 percentage-point** attrition drop (`20.28%` → `13.37%`). |
| **P2: Day-1 to Year-2 Onboarding & Manager Coaching** | 0–1 Yr cohort (`34.88%` attrition) & employees with new managers (`YearsWithCurrManager`) | Launch structured 30/60/90/180-day onboarding milestones, peer mentorship, and manager check-ins (since higher `YearsWithCurrManager` cuts odds of exit by **~39%** per SD, OR = `0.608`). | Reducing `0–1 Yr` churn from `34.9%` toward `22%` preserves **~27 early-career hires/yr**. |
| **P2: Broad-Based Equity / Retention Grants** | `StockOptionLevel = 0` (`24.41%` attrition), especially `Travel_Frequently` (`34.71%`) | Replace pure cash bonuses in travel-heavy and high-churn IC roles with modest 1–2 year vesting equity or deferred retention grants (`Level 1` grants correlate with **9.40%** attrition). | Moves non-equity frequent travelers closer to the `16.67%` Level-1 benchmark. |
| **P3: Flexible Hybrid Stipends for Long Commutes** | `Far (16+ mi)` + Low/Med Satisfaction (`28.23%` attrition) | Offer 2–3 days/week remote flexibility or commuter stipends for employees commuting >15 miles in eligible roles. | Bridges the **12.1 percentage-point** gap between dissatisfied far commuters (`28.2%`) and satisfied peers (`16.1%`). |
