"""Data cleaning, validation, feature engineering, and star-schema export."""

from __future__ import annotations

import pathlib
import sqlite3
from typing import Any

import numpy as np
import pandas as pd

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CLEANED_CSV_PATH = PROCESSED_DIR / "hr_attrition_cleaned.csv"
SQLITE_DB_PATH = PROJECT_ROOT / "data" / "hr_analytics.db"

ORDINAL_MAPPINGS: dict[str, dict[int, str]] = {
    "Education": {
        1: "Below College",
        2: "College",
        3: "Bachelor",
        4: "Master",
        5: "Doctor",
    },
    "EnvironmentSatisfaction": {1: "Low", 2: "Medium", 3: "High", 4: "Very High"},
    "JobInvolvement": {1: "Low", 2: "Medium", 3: "High", 4: "Very High"},
    "JobSatisfaction": {1: "Low", 2: "Medium", 3: "High", 4: "Very High"},
    "PerformanceRating": {1: "Low", 2: "Good", 3: "Excellent", 4: "Outstanding"},
    "RelationshipSatisfaction": {1: "Low", 2: "Medium", 3: "High", 4: "Very High"},
    "WorkLifeBalance": {1: "Bad", 2: "Good", 3: "Better", 4: "Best"},
}

JOB_LEVEL_LABELS: dict[int, str] = {
    1: "Entry / Associate",
    2: "Mid-Level",
    3: "Senior",
    4: "Manager / Lead",
    5: "Director / Executive",
}

NUMERIC_COLS = [
    "Age",
    "DailyRate",
    "DistanceFromHome",
    "Education",
    "EmployeeNumber",
    "EnvironmentSatisfaction",
    "HourlyRate",
    "JobInvolvement",
    "JobLevel",
    "JobSatisfaction",
    "MonthlyIncome",
    "MonthlyRate",
    "NumCompaniesWorked",
    "PercentSalaryHike",
    "PerformanceRating",
    "RelationshipSatisfaction",
    "StockOptionLevel",
    "TotalWorkingYears",
    "TrainingTimesLastYear",
    "WorkLifeBalance",
    "YearsAtCompany",
    "YearsInCurrentRole",
    "YearsSinceLastPromotion",
    "YearsWithCurrManager",
]

CATEGORICAL_COLS = [
    "Attrition",
    "BusinessTravel",
    "Department",
    "EducationField",
    "Gender",
    "JobRole",
    "MaritalStatus",
    "OverTime",
]


def audit_raw_dataframe(df: pd.DataFrame) -> dict[str, Any]:
    """Generate a structured data-quality audit summary before cleaning."""
    constant_cols = [c for c in df.columns if df[c].nunique(dropna=False) <= 1]
    null_counts = df.isna().sum()
    return {
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "total_nulls": int(null_counts.sum()),
        "columns_with_nulls": null_counts[null_counts > 0].to_dict(),
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "duplicate_employee_numbers": int(df["EmployeeNumber"].duplicated().sum())
        if "EmployeeNumber" in df.columns
        else 0,
        "constant_columns": constant_cols,
        "total_working_lt_company": int(
            (df["TotalWorkingYears"] < df["YearsAtCompany"]).sum()
        )
        if {"TotalWorkingYears", "YearsAtCompany"}.issubset(df.columns)
        else 0,
        "role_tenure_gt_company": int(
            (df["YearsInCurrentRole"] > df["YearsAtCompany"]).sum()
        )
        if {"YearsInCurrentRole", "YearsAtCompany"}.issubset(df.columns)
        else 0,
    }


def clean_hr_dataframe(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Clean, standardize, validate, and enrich the HR attrition dataframe."""
    df = raw_df.copy()
    audit_before = audit_raw_dataframe(df)

    # 1. Standardize column names (strip whitespace if any)
    df.columns = [col.strip() for col in df.columns]

    # 2. Drop constant / zero-variance columns (e.g., EmployeeCount, Over18, StandardHours)
    constant_cols = [c for c in df.columns if df[c].nunique(dropna=False) <= 1]
    df = df.drop(columns=constant_cols)

    # 3. Clean string columns: strip whitespace and normalize standard text casing
    for col in CATEGORICAL_COLS:
        if col in df.columns:
            df[col] = (
                df[col]
                .astype(str)
                .str.strip()
                .replace({"nan": np.nan, "None": np.nan, "": np.nan})
            )

    # Standardize known binary/category typos if encountered
    if "Attrition" in df.columns:
        df["Attrition"] = df["Attrition"].str.title()
    if "OverTime" in df.columns:
        df["OverTime"] = df["OverTime"].str.title()
    if "Gender" in df.columns:
        df["Gender"] = df["Gender"].str.title()

    # 4. Enforce numeric types (coerce invalid strings to NaN before imputation)
    for col in NUMERIC_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # 5. Deduplicate exact rows and duplicate EmployeeNumber keys
    rows_before_dedup = len(df)
    df = df.drop_duplicates()
    if "EmployeeNumber" in df.columns:
        df = df.dropna(subset=["EmployeeNumber"])
        df = df.drop_duplicates(subset=["EmployeeNumber"], keep="first")
    duplicates_removed = rows_before_dedup - len(df)

    # 6. Handle missing values defensively (median for numeric, mode for categorical)
    imputed_counts: dict[str, int] = {}
    for col in df.columns:
        n_missing = int(df[col].isna().sum())
        if n_missing == 0:
            continue
        imputed_counts[col] = n_missing
        if pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())
        else:
            mode_val = df[col].mode(dropna=True)
            fill_val = mode_val.iloc[0] if not mode_val.empty else "Unknown"
            df[col] = df[col].fillna(fill_val)

    # Cast integer numeric columns cleanly after imputation
    for col in NUMERIC_COLS:
        if col in df.columns:
            df[col] = df[col].round().astype("int64")

    # 7. Domain range & logical consistency guards
    # Ensure tenure fields are non-negative and TotalWorkingYears >= YearsAtCompany
    non_negative_cols = [
        "Age",
        "DistanceFromHome",
        "MonthlyIncome",
        "NumCompaniesWorked",
        "TotalWorkingYears",
        "TrainingTimesLastYear",
        "YearsAtCompany",
        "YearsInCurrentRole",
        "YearsSinceLastPromotion",
        "YearsWithCurrManager",
    ]
    for col in non_negative_cols:
        if col in df.columns:
            df[col] = df[col].clip(lower=0)

    df["Age"] = df["Age"].clip(lower=18, upper=75)
    df["TotalWorkingYears"] = np.maximum(df["TotalWorkingYears"], df["YearsAtCompany"])
    df["YearsInCurrentRole"] = np.minimum(df["YearsInCurrentRole"], df["YearsAtCompany"])
    df["YearsSinceLastPromotion"] = np.minimum(
        df["YearsSinceLastPromotion"], df["YearsAtCompany"]
    )
    df["YearsWithCurrManager"] = np.minimum(
        df["YearsWithCurrManager"], df["YearsAtCompany"]
    )

    # 8. Map ordinal scores to human-readable labels
    for col, mapping in ORDINAL_MAPPINGS.items():
        if col in df.columns:
            df[f"{col}Label"] = df[col].map(mapping).fillna("Unknown")

    df["JobLevelLabel"] = df["JobLevel"].map(JOB_LEVEL_LABELS).fillna("Unknown")

    # 9. Feature engineering for workforce & attrition analytics
    df["AttritionFlag"] = (df["Attrition"] == "Yes").astype("int64")
    df["OverTimeFlag"] = (df["OverTime"] == "Yes").astype("int64")
    df["AnnualIncome"] = df["MonthlyIncome"] * 12

    df["AgeGroup"] = pd.cut(
        df["Age"],
        bins=[17, 25, 35, 45, 55, 100],
        labels=["18-25", "26-35", "36-45", "46-55", "56+"],
    ).astype(str)

    df["TenureBand"] = pd.cut(
        df["YearsAtCompany"],
        bins=[-1, 1, 4, 9, 100],
        labels=["0-1 Yrs", "2-4 Yrs", "5-9 Yrs", "10+ Yrs"],
    ).astype(str)

    df["IncomeBracket"] = pd.cut(
        df["MonthlyIncome"],
        bins=[0, 2999, 5999, 9999, 1_000_000],
        labels=[
            "Low (<$3k)",
            "Lower-Mid ($3k-$6k)",
            "Upper-Mid ($6k-$10k)",
            "High ($10k+)",
        ],
    ).astype(str)

    df["DistanceBand"] = pd.cut(
        df["DistanceFromHome"],
        bins=[0, 5, 15, 100],
        labels=["Near (1-5 mi)", "Moderate (6-15 mi)", "Far (16+ mi)"],
    ).astype(str)

    df["PromotionStagnationRatio"] = np.round(
        df["YearsSinceLastPromotion"] / (df["YearsAtCompany"] + 1), 3
    )

    df["OverallSatisfactionScore"] = np.round(
        df[
            [
                "EnvironmentSatisfaction",
                "JobSatisfaction",
                "RelationshipSatisfaction",
                "WorkLifeBalance",
            ]
        ].mean(axis=1),
        2,
    )

    # Pay positioning relative to peers in the exact same JobRole
    role_median_income = df.groupby("JobRole")["MonthlyIncome"].transform("median")
    df["RoleMedianIncome"] = role_median_income.round().astype("int64")
    df["SalaryVsRoleMedianRatio"] = np.round(
        df["MonthlyIncome"] / role_median_income, 3
    )

    # Composite Attrition Risk Score (0-100 heuristic for HR triage & Power BI watchlist)
    risk_points = (
        (df["OverTimeFlag"] * 30)
        + ((df["YearsAtCompany"] <= 2).astype(int) * 20)
        + ((df["JobLevel"] == 1).astype(int) * 15)
        + ((df["JobSatisfaction"] <= 2).astype(int) * 15)
        + ((df["WorkLifeBalance"] <= 2).astype(int) * 10)
        + ((df["StockOptionLevel"] == 0).astype(int) * 10)
    )
    df["AttritionRiskScore"] = risk_points.astype("int64")
    df["RiskTier"] = pd.cut(
        df["AttritionRiskScore"],
        bins=[-1, 24, 49, 100],
        labels=["Low Risk", "Medium Risk", "High Risk"],
    ).astype(str)

    # Sort deterministically by EmployeeNumber
    df = df.sort_values("EmployeeNumber").reset_index(drop=True)

    cleaning_report = {
        "audit_before": audit_before,
        "dropped_constant_columns": constant_cols,
        "duplicates_removed": int(duplicates_removed),
        "imputed_columns": imputed_counts,
        "rows_after": int(len(df)),
        "columns_after": int(df.shape[1]),
        "remaining_nulls": int(df.isna().sum().sum()),
    }
    return df, cleaning_report


def build_star_schema_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Normalize the flat cleaned HR table into a 4-table star schema for MySQL & Power BI."""
    # 1. dim_department_role
    dim_dept_role = (
        df[["Department", "JobRole"]]
        .drop_duplicates()
        .sort_values(["Department", "JobRole"])
        .reset_index(drop=True)
    )
    dim_dept_role.insert(0, "RoleKey", range(1, len(dim_dept_role) + 1))

    df_with_key = df.merge(dim_dept_role, on=["Department", "JobRole"], how="left")

    # 2. dim_employees
    dim_employees = df_with_key[
        [
            "EmployeeNumber",
            "Age",
            "AgeGroup",
            "Gender",
            "MaritalStatus",
            "Education",
            "EducationLabel",
            "EducationField",
            "DistanceFromHome",
            "DistanceBand",
            "BusinessTravel",
            "NumCompaniesWorked",
            "TotalWorkingYears",
            "RoleKey",
            "JobLevel",
            "JobLevelLabel",
        ]
    ].copy()

    # 3. dim_compensation
    dim_compensation = df_with_key[
        [
            "EmployeeNumber",
            "MonthlyIncome",
            "AnnualIncome",
            "IncomeBracket",
            "RoleMedianIncome",
            "SalaryVsRoleMedianRatio",
            "DailyRate",
            "HourlyRate",
            "MonthlyRate",
            "PercentSalaryHike",
            "StockOptionLevel",
            "OverTime",
            "OverTimeFlag",
        ]
    ].copy()

    # 4. fact_employee_survey
    fact_employee_survey = df_with_key[
        [
            "EmployeeNumber",
            "RoleKey",
            "Attrition",
            "AttritionFlag",
            "YearsAtCompany",
            "TenureBand",
            "YearsInCurrentRole",
            "YearsSinceLastPromotion",
            "YearsWithCurrManager",
            "PromotionStagnationRatio",
            "TrainingTimesLastYear",
            "EnvironmentSatisfaction",
            "EnvironmentSatisfactionLabel",
            "JobSatisfaction",
            "JobSatisfactionLabel",
            "RelationshipSatisfaction",
            "RelationshipSatisfactionLabel",
            "WorkLifeBalance",
            "WorkLifeBalanceLabel",
            "JobInvolvement",
            "JobInvolvementLabel",
            "PerformanceRating",
            "PerformanceRatingLabel",
            "OverallSatisfactionScore",
            "AttritionRiskScore",
            "RiskTier",
        ]
    ].copy()

    return {
        "dim_department_role": dim_dept_role,
        "dim_employees": dim_employees,
        "dim_compensation": dim_compensation,
        "fact_employee_survey": fact_employee_survey,
    }


def export_outputs(df: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> None:
    """Save cleaned flat CSV, star-schema CSVs, and SQLite analytical database."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEANED_CSV_PATH, index=False)
    for name, table_df in tables.items():
        table_df.to_csv(PROCESSED_DIR / f"{name}.csv", index=False)

    if SQLITE_DB_PATH.exists():
        SQLITE_DB_PATH.unlink()

    with sqlite3.connect(SQLITE_DB_PATH) as conn:
        df.to_sql("hr_attrition_master", conn, if_exists="replace", index=False)
        for name, table_df in tables.items():
            table_df.to_sql(name, conn, if_exists="replace", index=False)


def run_synthetic_cleaning_tests() -> None:
    """Verify cleaning logic handles nulls, duplicates, messy strings, and invalid numbers."""
    raw = pd.read_csv(RAW_PATH).head(5).copy()
    # Inject synthetic anomalies
    dirty = pd.concat([raw, raw.iloc[[0]]], ignore_index=True)  # duplicate row
    dirty.loc[1, "OverTime"] = "  yes "
    dirty.loc[2, "MonthlyIncome"] = np.nan
    dirty.loc[3, "Department"] = np.nan
    dirty.loc[4, "TotalWorkingYears"] = 1
    dirty.loc[4, "YearsAtCompany"] = 5

    cleaned, report = clean_hr_dataframe(dirty)
    assert len(cleaned) == 5, f"Expected 5 deduplicated rows, got {len(cleaned)}"
    assert report["duplicates_removed"] == 1
    assert cleaned["MonthlyIncome"].isna().sum() == 0
    assert cleaned["Department"].isna().sum() == 0
    assert cleaned.loc[cleaned["EmployeeNumber"] == dirty.loc[1, "EmployeeNumber"], "OverTime"].iloc[0] == "Yes"
    assert (cleaned["TotalWorkingYears"] >= cleaned["YearsAtCompany"]).all()
    print("[PASS] Synthetic data-cleaning unit assertions passed.")


def main() -> None:
    raw_df = pd.read_csv(RAW_PATH)
    cleaned_df, report = clean_hr_dataframe(raw_df)
    tables = build_star_schema_tables(cleaned_df)
    export_outputs(cleaned_df, tables)
    run_synthetic_cleaning_tests()

    print("\n=== DATA CLEANING REPORT ===")
    print(f"Raw shape          : {report['audit_before']['rows']} rows x {report['audit_before']['columns']} cols")
    print(f"Raw nulls          : {report['audit_before']['total_nulls']}")
    print(f"Raw duplicates     : {report['audit_before']['exact_duplicate_rows']} rows, {report['audit_before']['duplicate_employee_numbers']} EmployeeNumber dupes")
    print(f"Dropped constants  : {report['dropped_constant_columns']}")
    print(f"Cleaned shape      : {report['rows_after']} rows x {report['columns_after']} cols")
    print(f"Remaining nulls    : {report['remaining_nulls']}")
    print(f"Saved flat CSV     : {CLEANED_CSV_PATH}")
    print(f"Saved SQLite DB    : {SQLITE_DB_PATH}")
    for name, tbl in tables.items():
        print(f"Saved table        : {name}.csv ({len(tbl)} rows x {tbl.shape[1]} cols)")


if __name__ == "__main__":
    main()
