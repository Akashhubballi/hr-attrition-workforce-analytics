# GitHub Upload & Portfolio Presentation Guide

Follow these steps to publish your completed **HR Employee Attrition & Workforce Analytics** repository to GitHub cleanly and present it to recruiters and hiring managers.

---

## 1. Pre-Upload Checklist
- [x] `.gitignore` excludes local `.db`/`.sqlite`, `.ipynb_checkpoints/`, `__pycache__/`, `.mpl_cache/`, and `.env`.
- [x] Raw and processed CSVs are lightweight (< 1 MB total), so GitHub renders previews cleanly without Git LFS.
- [x] Both Jupyter Notebooks (`notebooks/01_...ipynb` and `notebooks/02_...ipynb`) are executed with saved outputs and charts.
- [x] `reports/figures/` contains all 8 high-resolution PNG charts referenced in `README.md`.
- [ ] *(Optional)* Once you build your `.pbix` file in Power BI Desktop following `powerbi/dashboard_build_guide.md`, save it as `powerbi/HR_Workforce_Attrition_Dashboard.pbix` and add 2–3 dashboard screenshots to `reports/figures/` before pushing.

---

## 2. Initialize Git & Push to GitHub

Run the following commands from the project root (`hr-attrition-workforce-analytics`):

```bash
# 1. Initialize repository and set default branch to main
git init -b main

# 2. Stage all project files (respecting .gitignore)
git add .

# 3. Verify staged files before committing
git status

# 4. Create initial commit
git commit -m "feat: complete end-to-end HR Employee Attrition & Workforce Analytics project"

# 5. Create a new empty repository on GitHub (via browser or GitHub CLI):
#    gh repo create hr-attrition-workforce-analytics --public --source=. --remote=origin --push
# OR manually link your GitHub remote:
git remote add origin https://github.com/<your-username>/hr-attrition-workforce-analytics.git
git push -u origin main
```

---

## 3. Resume & Interview Talking Points (STAR Format)

- **Situation / Task:** Analyzed 1,470 employee records (16.12% baseline attrition) across 3 departments and 9 job roles to uncover root causes of voluntary turnover and build an executive retention system.
- **Action:**
  - Built an automated Python ETL & validation pipeline (`Pandas`/`NumPy`) exporting a 4-table normalized star schema into **MySQL 8.0+**.
  - Conducted non-parametric hypothesis testing (**Chi-Square + Cramér's V**, **Mann-Whitney U**) and 5-fold cross-validated **Logistic Regression (ROC-AUC 0.834)** to isolate top turnover drivers.
  - Wrote **16 production SQL queries** using CTEs, multi-table JOINs, and Window Functions (`RANK`, `NTILE`, `SUM() OVER`) and modeled a 4-page **Power BI** dashboard with 26 DAX measures and a What-If turnover ROI simulator.
- **Result:** Identified **OverTime (30.5% vs 10.4% attrition)**, **early-tenure (<2 yrs: 34.9% attrition)**, **Entry-level / Q1 compensation (<\$2,911/mo: 29.4% attrition)**, and **Sales Representatives (39.8% attrition)** as primary churn drivers, surfacing **183 active High-Risk employees (\$11.2M payroll exposure)** for targeted retention interventions.
