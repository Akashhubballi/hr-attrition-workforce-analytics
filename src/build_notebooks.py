"""Programmatically generate clean, well-documented Jupyter notebooks."""

from __future__ import annotations

import pathlib

import nbformat as nbf

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"


def build_nb_01() -> pathlib.Path:
    nb = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# 01 — HR Data Acquisition, Quality Audit, Cleaning & Star-Schema Prep\n"
            "\n"
            "**Objective:** Audit the raw IBM HR Employee Attrition dataset, execute a reproducible "
            "cleaning & validation pipeline (handling nulls, duplicates, string standardization, "
            "data types, zero-variance columns, and domain logic checks), engineer workforce analytics "
            "features, and export a 4-table star schema for MySQL and Power BI."
        ),
        nbf.v4.new_code_cell(
            "import pathlib\n"
            "import sys\n\n"
            "import numpy as np\n"
            "import pandas as pd\n\n"
            "PROJECT_ROOT = pathlib.Path.cwd().parent if pathlib.Path.cwd().name == 'notebooks' else pathlib.Path.cwd()\n"
            "if str(PROJECT_ROOT) not in sys.path:\n"
            "    sys.path.insert(0, str(PROJECT_ROOT))\n\n"
            "from src.download_data import download_dataset\n"
            "from src.clean_data import (\n"
            "    audit_raw_dataframe,\n"
            "    clean_hr_dataframe,\n"
            "    build_star_schema_tables,\n"
            "    export_outputs,\n"
            "    run_synthetic_cleaning_tests,\n"
            ")\n\n"
            "raw_path = download_dataset()\n"
            "raw_df = pd.read_csv(raw_path)\n"
            "print(f'Raw Dataset Shape: {raw_df.shape[0]:,} rows x {raw_df.shape[1]} columns')\n"
            "raw_df.head(3)"
        ),
        nbf.v4.new_markdown_cell(
            "## 1. Raw Data Quality Audit\n"
            "Before transforming any column, we inspect missing values, exact/key duplicates, "
            "constant (zero-variance) attributes, data types, and tenure consistency rules."
        ),
        nbf.v4.new_code_cell(
            "audit = audit_raw_dataframe(raw_df)\n"
            "pd.Series(audit, name='Audit Value')"
        ),
        nbf.v4.new_markdown_cell(
            "### Audit Findings\n"
            "- **Row / Column Count:** 1,470 employee records across 35 raw fields.\n"
            "- **Missing Values & Duplicates:** 0 nulls, 0 exact duplicates, and 0 duplicate `EmployeeNumber` keys.\n"
            "- **Zero-Variance Columns Identified:** `EmployeeCount` (always 1), `Over18` (always `'Y'`), and `StandardHours` (always 80) carry zero analytical signal and will be dropped.\n"
            "- **Ordinal Numeric Encodings:** Survey scores (`EnvironmentSatisfaction`, `JobSatisfaction`, `WorkLifeBalance`, etc.) are stored as integers `1–4`/`1–5` and require human-readable label columns for BI slicing."
        ),
        nbf.v4.new_markdown_cell(
            "## 2. Defensive Cleaning, Feature Engineering & Synthetic Edge-Case Verification\n"
            "Even when a public dataset has 0 nulls, an industry-grade ETL pipeline must defensively handle "
            "missing values, messy whitespace/casing, duplicate primary keys, and domain anomalies (`TotalWorkingYears < YearsAtCompany`). "
            "We verify those safeguards with synthetic unit assertions before exporting."
        ),
        nbf.v4.new_code_cell(
            "cleaned_df, report = clean_hr_dataframe(raw_df)\n"
            "run_synthetic_cleaning_tests()\n\n"
            "print('Dropped Constant Columns:', report['dropped_constant_columns'])\n"
            "print(f\"Cleaned Shape: {report['rows_after']:,} rows x {report['columns_after']} columns\")\n"
            "print('Remaining Nulls:', report['remaining_nulls'])\n\n"
            "engineered_cols = [\n"
            "    'EmployeeNumber', 'Attrition', 'AttritionFlag', 'AgeGroup', 'TenureBand',\n"
            "    'IncomeBracket', 'RoleMedianIncome', 'SalaryVsRoleMedianRatio',\n"
            "    'PromotionStagnationRatio', 'OverallSatisfactionScore', 'AttritionRiskScore', 'RiskTier'\n"
            "]\n"
            "cleaned_df[engineered_cols].head(8)"
        ),
        nbf.v4.new_markdown_cell(
            "## 3. Star-Schema Normalization & Database Export\n"
            "We normalize the cleaned dataset into 4 relational tables (`dim_department_role`, `dim_employees`, "
            "`dim_compensation`, and `fact_employee_survey`) for MySQL 8.0+ and Power BI, plus a local SQLite database for immediate SQL verification."
        ),
        nbf.v4.new_code_cell(
            "tables = build_star_schema_tables(cleaned_df)\n"
            "export_outputs(cleaned_df, tables)\n\n"
            "summary = pd.DataFrame([\n"
            "    {'Table': name, 'Rows': len(tbl), 'Columns': tbl.shape[1]}\n"
            "    for name, tbl in tables.items()\n"
            "])\n"
            "summary"
        ),
    ]
    nb["cells"] = cells
    out_path = NOTEBOOKS_DIR / "01_data_cleaning_and_prep.ipynb"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(nbf.writes(nb), encoding="utf-8")
    return out_path


def build_nb_02() -> pathlib.Path:
    nb = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# 02 — Exploratory Data Analysis, Statistical Hypothesis Testing & Attrition Drivers\n"
            "\n"
            "**Objective:** Quantify workforce demographics, department/role attrition hotspots, "
            "compensation equity gaps, overtime burnout effects, and tenure patterns using Python, "
            "Seaborn/Matplotlib, SciPy hypothesis tests, and interpretable ML models."
        ),
        nbf.v4.new_code_cell(
            "import os\n"
            "import pathlib\n"
            "import sys\n\n"
            "PROJECT_ROOT = pathlib.Path.cwd().parent if pathlib.Path.cwd().name == 'notebooks' else pathlib.Path.cwd()\n"
            "os.environ.setdefault('MPLCONFIGDIR', str(PROJECT_ROOT / '.mpl_cache'))\n"
            "if str(PROJECT_ROOT) not in sys.path:\n"
            "    sys.path.insert(0, str(PROJECT_ROOT))\n\n"
            "import matplotlib.pyplot as plt\n"
            "import numpy as np\n"
            "import pandas as pd\n"
            "import seaborn as sns\n"
            "from IPython.display import Image, display\n\n"
            "from src.eda_visuals import run_statistical_tests, fit_driver_models, generate_figures\n\n"
            "df = pd.read_csv(PROJECT_ROOT / 'data' / 'processed' / 'hr_attrition_cleaned.csv')\n"
            "print(f'Loaded {len(df):,} employees | Overall Attrition Rate: {df[\"AttritionFlag\"].mean()*100:.2f}% ({df[\"AttritionFlag\"].sum()} exits)')"
        ),
        nbf.v4.new_markdown_cell(
            "## 1. Workforce Demographics & Compensation Summary\n"
            "Let's compare key numeric metrics (Age, Monthly Income, Experience, Tenure) between retained and attrited employees."
        ),
        nbf.v4.new_code_cell(
            "summary_cols = ['Age', 'MonthlyIncome', 'TotalWorkingYears', 'YearsAtCompany', 'YearsSinceLastPromotion', 'DistanceFromHome', 'OverallSatisfactionScore']\n"
            "df.groupby('Attrition')[summary_cols].agg(['mean', 'median']).round(2).T"
        ),
        nbf.v4.new_markdown_cell(
            "## 2. Department & Job Role Turnover Breakdown"
        ),
        nbf.v4.new_code_cell(
            "role_summary = (\n"
            "    df.groupby(['Department', 'JobRole'])\n"
            "    .agg(\n"
            "        Headcount=('EmployeeNumber', 'count'),\n"
            "        Attrited=('AttritionFlag', 'sum'),\n"
            "        AttritionRatePct=('AttritionFlag', lambda s: round(s.mean() * 100, 2)),\n"
            "        MedianMonthlyIncome=('MonthlyIncome', 'median'),\n"
            "        OverTimePct=('OverTimeFlag', lambda s: round(s.mean() * 100, 1)),\n"
            "    )\n"
            "    .sort_values('AttritionRatePct', ascending=False)\n"
            ")\n"
            "role_summary"
        ),
        nbf.v4.new_markdown_cell(
            "## 3. Non-Parametric & Categorical Hypothesis Testing\n"
            "- **Chi-Square Test of Independence + Cramér's V** for categorical factors (`OverTime`, `JobRole`, `TenureBand`, `StockOptionLevel`, etc.).\n"
            "- **Mann-Whitney U Test + Rank-Biserial Correlation ($r$)** for skewed numeric metrics (`MonthlyIncome`, `TotalWorkingYears`, `YearsAtCompany`)."
        ),
        nbf.v4.new_code_cell(
            "stat_tests = run_statistical_tests(df)\n\n"
            "chi2_df = pd.DataFrame(stat_tests['chi_square'])\n"
            "mw_df = pd.DataFrame(stat_tests['mann_whitney_u'])\n\n"
            "print('=== Chi-Square Test Results (Sorted by Cramér\\'s V) ===')\n"
            "display(chi2_df)\n"
            "print('\\n=== Mann-Whitney U Test Results (Sorted by |Rank-Biserial r|) ===')\n"
            "display(mw_df)"
        ),
        nbf.v4.new_markdown_cell(
            "## 4. Multivariate Attrition Driver Modeling\n"
            "We fit 5-fold cross-validated **Logistic Regression** (standardized log-odds / odds ratios) "
            "and **Random Forest** classifiers to isolate independent drivers while controlling for confounding factors."
        ),
        nbf.v4.new_code_cell(
            "model_results = fit_driver_models(df)\n"
            "print(f\"Logistic Regression 5-Fold ROC-AUC: {model_results['logistic_regression_cv_auc']:.4f}\")\n"
            "print(f\"Random Forest 5-Fold ROC-AUC      : {model_results['random_forest_cv_auc']:.4f}\")\n\n"
            "pd.DataFrame(model_results['top_logistic_drivers']).head(10)"
        ),
        nbf.v4.new_markdown_cell(
            "## 5. Publication-Grade Visual Analysis\n"
            "Generating and displaying the 8 analytical charts saved under `reports/figures/`."
        ),
        nbf.v4.new_code_cell(
            "fig_paths = generate_figures(df, model_results)\n"
            "for p in fig_paths:\n"
            "    print(p.name)\n"
            "    display(Image(filename=str(p)))"
        ),
    ]
    nb["cells"] = cells
    out_path = NOTEBOOKS_DIR / "02_eda_attrition_and_statistical_analysis.ipynb"
    out_path.write_text(nbf.writes(nb), encoding="utf-8")
    return out_path


if __name__ == "__main__":
    p1 = build_nb_01()
    p2 = build_nb_02()
    print("Generated notebooks:", p1, p2)
