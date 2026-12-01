"""Exploratory Data Analysis, statistical tests, driver modeling, and chart generation."""

from __future__ import annotations

import json
import os
import pathlib

# Ensure Matplotlib uses a writable config/cache dir before importing pyplot
PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_ROOT / ".mpl_cache"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

CLEANED_PATH = PROJECT_ROOT / "data" / "processed" / "hr_attrition_cleaned.csv"
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"
STATS_SUMMARY_PATH = PROJECT_ROOT / "reports" / "eda_statistical_summary.json"

# Executive palette (colorblind-safe)
PALETTE = {"No": "#1F4E79", "Yes": "#D95F02"}
ACCENT_BLUE = "#1F4E79"
ACCENT_TEAL = "#2B8CBE"
ACCENT_ORANGE = "#D95F02"
ACCENT_RED = "#C0392B"
NEUTRAL_GRAY = "#6C757D"

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update(
    {
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5,
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        "legend.fontsize": 9.5,
    }
)


def cramers_v(chi2: float, n: int, r: int, k: int) -> float:
    """Calculate bias-corrected Cramér's V effect size."""
    phi2 = chi2 / n
    phi2_corr = max(0.0, phi2 - ((k - 1) * (r - 1)) / (n - 1))
    r_corr = r - ((r - 1) ** 2) / (n - 1)
    k_corr = k - ((k - 1) ** 2) / (n - 1)
    denom = min(k_corr - 1, r_corr - 1)
    return float(np.sqrt(phi2_corr / denom)) if denom > 0 else 0.0


def run_statistical_tests(df: pd.DataFrame) -> dict:
    """Run Chi-square & Mann-Whitney U hypothesis tests against Attrition."""
    cat_features = [
        "OverTime",
        "Department",
        "JobRole",
        "MaritalStatus",
        "BusinessTravel",
        "WorkLifeBalanceLabel",
        "JobSatisfactionLabel",
        "EnvironmentSatisfactionLabel",
        "StockOptionLevel",
        "TenureBand",
        "AgeGroup",
        "Gender",
    ]
    chi2_results = []
    for col in cat_features:
        ct = pd.crosstab(df[col], df["Attrition"])
        chi2, p_val, dof, _ = stats.chi2_contingency(ct)
        v = cramers_v(chi2, len(df), ct.shape[0], ct.shape[1])
        chi2_results.append(
            {
                "feature": col,
                "chi2": round(float(chi2), 3),
                "dof": int(dof),
                "p_value": float(p_val),
                "cramers_v": round(v, 4),
                "significant_0_05": bool(p_val < 0.05),
            }
        )
    chi2_results.sort(key=lambda x: x["cramers_v"], reverse=True)

    num_features = [
        "MonthlyIncome",
        "Age",
        "TotalWorkingYears",
        "YearsAtCompany",
        "YearsInCurrentRole",
        "YearsWithCurrManager",
        "YearsSinceLastPromotion",
        "DistanceFromHome",
        "PercentSalaryHike",
        "NumCompaniesWorked",
        "TrainingTimesLastYear",
        "OverallSatisfactionScore",
    ]
    mw_results = []
    left = df[df["AttritionFlag"] == 1]
    stayed = df[df["AttritionFlag"] == 0]
    for col in num_features:
        u_stat, p_val = stats.mannwhitneyu(
            left[col], stayed[col], alternative="two-sided"
        )
        # Rank-biserial correlation: r = 1 - (2U)/(n1*n2)
        n1, n2 = len(left), len(stayed)
        rank_biserial = 1.0 - (2.0 * u_stat) / (n1 * n2)
        mw_results.append(
            {
                "feature": col,
                "mean_attrited": round(float(left[col].mean()), 2),
                "median_attrited": round(float(left[col].median()), 2),
                "mean_retained": round(float(stayed[col].mean()), 2),
                "median_retained": round(float(stayed[col].median()), 2),
                "mann_whitney_u": round(float(u_stat), 1),
                "p_value": float(p_val),
                "rank_biserial_r": round(float(rank_biserial), 4),
                "significant_0_05": bool(p_val < 0.05),
            }
        )
    mw_results.sort(key=lambda x: abs(x["rank_biserial_r"]), reverse=True)

    return {"chi_square": chi2_results, "mann_whitney_u": mw_results}


def fit_driver_models(df: pd.DataFrame) -> dict:
    """Fit interpretable Logistic Regression & Random Forest models to rank attrition drivers."""
    feature_cols = [
        "Age",
        "BusinessTravel",
        "Department",
        "DistanceFromHome",
        "Education",
        "EnvironmentSatisfaction",
        "Gender",
        "JobInvolvement",
        "JobLevel",
        "JobRole",
        "JobSatisfaction",
        "MaritalStatus",
        "MonthlyIncome",
        "NumCompaniesWorked",
        "OverTimeFlag",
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
    X = df[feature_cols]
    y = df["AttritionFlag"]

    cat_cols = X.select_dtypes(include=["object", "string", "category"]).columns.tolist()
    num_cols = [c for c in feature_cols if c not in cat_cols]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), num_cols),
            ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), cat_cols),
        ]
    )

    lr_pipe = Pipeline(
        [
            ("prep", preprocessor),
            (
                "clf",
                LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
            ),
        ]
    )
    lr_auc = cross_val_score(lr_pipe, X, y, cv=5, scoring="roc_auc").mean()
    lr_pipe.fit(X, y)

    ohe_names = (
        lr_pipe.named_steps["prep"]
        .named_transformers_["cat"]
        .get_feature_names_out(cat_cols)
        .tolist()
    )
    all_feature_names = num_cols + ohe_names
    coefs = lr_pipe.named_steps["clf"].coef_[0]
    lr_drivers = (
        pd.DataFrame(
            {
                "feature": all_feature_names,
                "log_odds": coefs,
                "odds_ratio": np.exp(coefs),
                "abs_log_odds": np.abs(coefs),
            }
        )
        .sort_values("abs_log_odds", ascending=False)
        .head(15)
    )

    rf_pipe = Pipeline(
        [
            ("prep", preprocessor),
            (
                "clf",
                RandomForestClassifier(
                    n_estimators=300,
                    max_depth=8,
                    class_weight="balanced",
                    random_state=42,
                ),
            ),
        ]
    )
    rf_auc = cross_val_score(rf_pipe, X, y, cv=5, scoring="roc_auc").mean()
    rf_pipe.fit(X, y)
    rf_importances = (
        pd.DataFrame(
            {
                "feature": all_feature_names,
                "importance": rf_pipe.named_steps["clf"].feature_importances_,
            }
        )
        .sort_values("importance", ascending=False)
        .head(15)
    )

    return {
        "logistic_regression_cv_auc": round(float(lr_auc), 4),
        "random_forest_cv_auc": round(float(rf_auc), 4),
        "top_logistic_drivers": lr_drivers.round(4).to_dict(orient="records"),
        "top_rf_drivers": rf_importances.round(4).to_dict(orient="records"),
    }


def _rate_table(df: pd.DataFrame, col: str, order: list[str] | None = None) -> pd.DataFrame:
    grp = (
        df.groupby(col, observed=False)
        .agg(headcount=("AttritionFlag", "count"), attrited=("AttritionFlag", "sum"))
        .assign(attrition_rate=lambda x: x["attrited"] / x["headcount"] * 100)
    )
    if order is not None:
        grp = grp.reindex([o for o in order if o in grp.index])
    return grp.reset_index()


def generate_figures(df: pd.DataFrame, model_results: dict) -> list[pathlib.Path]:
    """Generate 8 publication-ready HR analytics charts."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[pathlib.Path] = []
    overall_rate = df["AttritionFlag"].mean() * 100

    # 1. Overall Attrition & Demographics
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    counts = df["Attrition"].value_counts().reindex(["No", "Yes"])
    axes[0].pie(
        counts,
        labels=[f"Retained\n({counts['No']:,})", f"Attrited\n({counts['Yes']:,})"],
        autopct="%1.1f%%",
        startangle=90,
        colors=[PALETTE["No"], PALETTE["Yes"]],
        wedgeprops={"width": 0.42, "edgecolor": "white", "linewidth": 2},
        textprops={"fontsize": 10.5, "fontweight": "bold"},
    )
    axes[0].set_title(f"Overall Workforce Attrition (N={len(df):,})")

    age_tbl = _rate_table(df, "AgeGroup", ["18-25", "26-35", "36-45", "46-55", "56+"])
    bars = axes[1].bar(age_tbl["AgeGroup"], age_tbl["attrition_rate"], color=ACCENT_TEAL)
    axes[1].axhline(overall_rate, color=ACCENT_RED, linestyle="--", linewidth=1.3, label=f"Avg ({overall_rate:.1f}%)")
    for b, (_, row) in zip(bars, age_tbl.iterrows()):
        axes[1].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{row['attrition_rate']:.1f}%\n(n={int(row['headcount'])})", ha="center", va="bottom", fontsize=8.5)
    axes[1].set_ylim(0, age_tbl["attrition_rate"].max() + 8)
    axes[1].set_title("Attrition Rate by Age Group")
    axes[1].set_ylabel("Attrition Rate (%)")
    axes[1].legend(loc="upper right")

    ms_tbl = _rate_table(df, "MaritalStatus", ["Single", "Married", "Divorced"])
    bars = axes[2].bar(ms_tbl["MaritalStatus"], ms_tbl["attrition_rate"], color=[ACCENT_ORANGE, ACCENT_BLUE, ACCENT_TEAL])
    axes[2].axhline(overall_rate, color=ACCENT_RED, linestyle="--", linewidth=1.3, label=f"Avg ({overall_rate:.1f}%)")
    for b, (_, row) in zip(bars, ms_tbl.iterrows()):
        axes[2].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{row['attrition_rate']:.1f}%\n(n={int(row['headcount'])})", ha="center", va="bottom", fontsize=8.5)
    axes[2].set_ylim(0, ms_tbl["attrition_rate"].max() + 7)
    axes[2].set_title("Attrition Rate by Marital Status")
    axes[2].set_ylabel("Attrition Rate (%)")
    axes[2].legend(loc="upper right")

    fig.tight_layout()
    p1 = FIGURES_DIR / "01_overall_attrition_and_demographics.png"
    fig.savefig(p1, bbox_inches="tight")
    plt.close(fig)
    saved.append(p1)

    # 2. Department & Job Role Attrition
    fig, axes = plt.subplots(1, 2, figsize=(16, 6), gridspec_kw={"width_ratios": [1, 1.55]})
    dept_tbl = _rate_table(df, "Department").sort_values("attrition_rate", ascending=True)
    bars = axes[0].barh(dept_tbl["Department"], dept_tbl["attrition_rate"], color=ACCENT_BLUE)
    axes[0].axvline(overall_rate, color=ACCENT_RED, linestyle="--", linewidth=1.3, label=f"Company Avg ({overall_rate:.1f}%)")
    for b, (_, row) in zip(bars, dept_tbl.iterrows()):
        axes[0].text(b.get_width() + 0.5, b.get_y() + b.get_height() / 2, f"{row['attrition_rate']:.1f}% ({int(row['attrited'])}/{int(row['headcount'])})", va="center", fontsize=9.5)
    axes[0].set_xlim(0, dept_tbl["attrition_rate"].max() + 9)
    axes[0].set_title("Attrition Rate by Department")
    axes[0].set_xlabel("Attrition Rate (%)")
    axes[0].legend(loc="lower right")

    role_tbl = _rate_table(df, "JobRole").sort_values("attrition_rate", ascending=True)
    role_colors = [ACCENT_ORANGE if r > overall_rate else ACCENT_TEAL for r in role_tbl["attrition_rate"]]
    bars = axes[1].barh(role_tbl["JobRole"], role_tbl["attrition_rate"], color=role_colors)
    axes[1].axvline(overall_rate, color=ACCENT_RED, linestyle="--", linewidth=1.3, label=f"Company Avg ({overall_rate:.1f}%)")
    for b, (_, row) in zip(bars, role_tbl.iterrows()):
        axes[1].text(b.get_width() + 0.6, b.get_y() + b.get_height() / 2, f"{row['attrition_rate']:.1f}% ({int(row['attrited'])}/{int(row['headcount'])})", va="center", fontsize=9)
    axes[1].set_xlim(0, role_tbl["attrition_rate"].max() + 12)
    axes[1].set_title("Attrition Rate by Job Role (Orange = Above Avg)")
    axes[1].set_xlabel("Attrition Rate (%)")
    axes[1].legend(loc="lower right")

    fig.tight_layout()
    p2 = FIGURES_DIR / "02_department_and_job_role_attrition.png"
    fig.savefig(p2, bbox_inches="tight")
    plt.close(fig)
    saved.append(p2)

    # 3. Salary Distribution & Job Level Analysis
    fig, axes = plt.subplots(1, 2, figsize=(15.5, 5.5))
    sns.boxplot(data=df, x="Attrition", y="MonthlyIncome", hue="Attrition", palette=PALETTE, legend=False, ax=axes[0], width=0.5)
    med_no = df.loc[df["Attrition"] == "No", "MonthlyIncome"].median()
    med_yes = df.loc[df["Attrition"] == "Yes", "MonthlyIncome"].median()
    axes[0].text(0, med_no + 350, f"Median: ${med_no:,.0f}", ha="center", fontweight="bold", color=PALETTE["No"])
    axes[0].text(1, med_yes + 350, f"Median: ${med_yes:,.0f}", ha="center", fontweight="bold", color=PALETTE["Yes"])
    axes[0].set_title("Monthly Income Distribution by Attrition")
    axes[0].set_ylabel("Monthly Income ($)")
    axes[0].set_xlabel("Attrition Status")

    jl_tbl = _rate_table(df, "JobLevel")
    jl_inc = df.groupby("JobLevel")["MonthlyIncome"].median()
    ax2 = axes[1]
    bars = ax2.bar(jl_tbl["JobLevel"].astype(str), jl_tbl["attrition_rate"], color=ACCENT_ORANGE, alpha=0.85, label="Attrition Rate (%)")
    for b, (_, row) in zip(bars, jl_tbl.iterrows()):
        ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.6, f"{row['attrition_rate']:.1f}%", ha="center", fontsize=9, fontweight="bold")
    ax2.set_ylim(0, jl_tbl["attrition_rate"].max() + 6)
    ax2.set_xlabel("Job Level (1 = Entry, 5 = Executive)")
    ax2.set_ylabel("Attrition Rate (%)", color=ACCENT_ORANGE)
    ax2_twin = ax2.twinx()
    ax2_twin.plot(jl_tbl["JobLevel"].astype(str), [jl_inc[k] for k in jl_tbl["JobLevel"]], color=ACCENT_BLUE, marker="o", linewidth=2.5, label="Median Monthly Income ($)")
    ax2_twin.set_ylabel("Median Monthly Income ($)", color=ACCENT_BLUE)
    ax2.set_title("Job Level: Attrition Rate vs. Median Monthly Income")

    fig.tight_layout()
    p3 = FIGURES_DIR / "03_salary_distribution_and_job_level.png"
    fig.savefig(p3, bbox_inches="tight")
    plt.close(fig)
    saved.append(p3)

    # 4. Salary vs Experience Scatter
    fig, ax = plt.subplots(figsize=(11, 6))
    for status, grp in df.groupby("Attrition"):
        ax.scatter(
            grp["TotalWorkingYears"],
            grp["MonthlyIncome"],
            alpha=0.55 if status == "No" else 0.75,
            s=36 if status == "No" else 48,
            label=f"Attrition = {status} (n={len(grp)})",
            color=PALETTE[status],
            edgecolors="white",
            linewidth=0.4,
        )
    sns.regplot(data=df[df["Attrition"] == "No"], x="TotalWorkingYears", y="MonthlyIncome", scatter=False, ax=ax, color=PALETTE["No"], line_kws={"linewidth": 2.2})
    sns.regplot(data=df[df["Attrition"] == "Yes"], x="TotalWorkingYears", y="MonthlyIncome", scatter=False, ax=ax, color=PALETTE["Yes"], line_kws={"linewidth": 2.2, "linestyle": "--"})
    ax.set_title("Monthly Income vs. Total Working Years by Attrition")
    ax.set_xlabel("Total Working Years")
    ax.set_ylabel("Monthly Income ($)")
    ax.legend(loc="upper left")
    fig.tight_layout()
    p4 = FIGURES_DIR / "04_salary_vs_experience_scatter.png"
    fig.savefig(p4, bbox_inches="tight")
    plt.close(fig)
    saved.append(p4)

    # 5. OverTime & Work-Life Balance Heatmap
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.2), gridspec_kw={"width_ratios": [1, 1.35]})
    ot_tbl = _rate_table(df, "OverTime", ["No", "Yes"])
    bars = axes[0].bar(ot_tbl["OverTime"], ot_tbl["attrition_rate"], color=[PALETTE["No"], PALETTE["Yes"]], width=0.52)
    for b, (_, row) in zip(bars, ot_tbl.iterrows()):
        axes[0].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{row['attrition_rate']:.1f}%\n({int(row['attrited'])}/{int(row['headcount'])})", ha="center", fontweight="bold")
    axes[0].set_ylim(0, ot_tbl["attrition_rate"].max() + 7)
    axes[0].set_title("OverTime Impact on Attrition (3x Surge)")
    axes[0].set_ylabel("Attrition Rate (%)")
    axes[0].set_xlabel("Works OverTime")

    pivot = (
        df.pivot_table(
            index="WorkLifeBalanceLabel",
            columns="OverTime",
            values="AttritionFlag",
            aggfunc="mean",
        )
        .reindex(["Bad", "Good", "Better", "Best"])
        * 100
    )
    sns.heatmap(pivot, annot=True, fmt=".1f", cmap="YlOrRd", linewidths=1, cbar_kws={"label": "Attrition Rate (%)"}, ax=axes[1])
    axes[1].set_title("Attrition Rate (%) Matrix: Work-Life Balance × OverTime")
    axes[1].set_xlabel("OverTime")
    axes[1].set_ylabel("Work-Life Balance Rating")

    fig.tight_layout()
    p5 = FIGURES_DIR / "05_overtime_and_worklife_heatmap.png"
    fig.savefig(p5, bbox_inches="tight")
    plt.close(fig)
    saved.append(p5)

    # 6. Tenure & Promotion Stagnation
    fig, axes = plt.subplots(1, 2, figsize=(15.5, 5.2))
    ten_tbl = _rate_table(df, "TenureBand", ["0-1 Yrs", "2-4 Yrs", "5-9 Yrs", "10+ Yrs"])
    bars = axes[0].bar(ten_tbl["TenureBand"], ten_tbl["attrition_rate"], color=[ACCENT_RED, ACCENT_ORANGE, ACCENT_TEAL, ACCENT_BLUE])
    axes[0].axhline(overall_rate, color=NEUTRAL_GRAY, linestyle="--", linewidth=1.2)
    for b, (_, row) in zip(bars, ten_tbl.iterrows()):
        axes[0].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{row['attrition_rate']:.1f}%\n(n={int(row['headcount'])})", ha="center", fontsize=9)
    axes[0].set_ylim(0, ten_tbl["attrition_rate"].max() + 8)
    axes[0].set_title("Attrition Rate by Company Tenure Band")
    axes[0].set_ylabel("Attrition Rate (%)")

    mgr_df = df.assign(MgrTenureBand=pd.cut(df["YearsWithCurrManager"], bins=[-1, 0, 2, 5, 20], labels=["0 Yrs (New)", "1-2 Yrs", "3-5 Yrs", "6+ Yrs"]))
    mgr_tbl = _rate_table(mgr_df, "MgrTenureBand", ["0 Yrs (New)", "1-2 Yrs", "3-5 Yrs", "6+ Yrs"])
    bars = axes[1].bar(mgr_tbl["MgrTenureBand"].astype(str), mgr_tbl["attrition_rate"], color=ACCENT_TEAL)
    axes[1].axhline(overall_rate, color=NEUTRAL_GRAY, linestyle="--", linewidth=1.2)
    for b, (_, row) in zip(bars, mgr_tbl.iterrows()):
        axes[1].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{row['attrition_rate']:.1f}%\n(n={int(row['headcount'])})", ha="center", fontsize=9)
    axes[1].set_ylim(0, mgr_tbl["attrition_rate"].max() + 8)
    axes[1].set_title("Attrition Rate by Years with Current Manager")
    axes[1].set_ylabel("Attrition Rate (%)")

    fig.tight_layout()
    p6 = FIGURES_DIR / "06_tenure_and_promotion_stagnation.png"
    fig.savefig(p6, bbox_inches="tight")
    plt.close(fig)
    saved.append(p6)

    # 7. Satisfaction, Stock Options, Commute & Travel
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    specs = [
        ("JobSatisfactionLabel", ["Low", "Medium", "High", "Very High"], "Job Satisfaction vs. Attrition"),
        ("StockOptionLevel", [0, 1, 2, 3], "Stock Option Level vs. Attrition"),
        ("BusinessTravel", ["Non-Travel", "Travel_Rarely", "Travel_Frequently"], "Business Travel Frequency vs. Attrition"),
        ("DistanceBand", ["Near (1-5 mi)", "Moderate (6-15 mi)", "Far (16+ mi)"], "Commute Distance vs. Attrition"),
    ]
    for ax, (col, order, title) in zip(axes.flat, specs):
        tbl = _rate_table(df, col, order)
        x_labels = [str(v) for v in tbl[col]]
        bars = ax.bar(x_labels, tbl["attrition_rate"], color=ACCENT_BLUE)
        ax.axhline(overall_rate, color=ACCENT_RED, linestyle="--", linewidth=1.2, label=f"Avg ({overall_rate:.1f}%)")
        for b, (_, row) in zip(bars, tbl.iterrows()):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.6, f"{row['attrition_rate']:.1f}%\n(n={int(row['headcount'])})", ha="center", fontsize=8.5)
        ax.set_ylim(0, tbl["attrition_rate"].max() + 7)
        ax.set_title(title)
        ax.set_ylabel("Attrition Rate (%)")
        ax.legend(loc="upper right")

    fig.tight_layout()
    p7 = FIGURES_DIR / "07_satisfaction_and_commute_drivers.png"
    fig.savefig(p7, bbox_inches="tight")
    plt.close(fig)
    saved.append(p7)

    # 8. Predictive Driver Importance (Logistic Regression Log-Odds & Random Forest)
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.5))
    lr_df = pd.DataFrame(model_results["top_logistic_drivers"]).sort_values("log_odds", ascending=True)
    lr_colors = [ACCENT_ORANGE if v > 0 else ACCENT_BLUE for v in lr_df["log_odds"]]
    axes[0].barh(lr_df["feature"], lr_df["log_odds"], color=lr_colors)
    axes[0].axvline(0, color="black", linewidth=1)
    axes[0].set_title(f"Top Logistic Regression Drivers (5-Fold CV AUC = {model_results['logistic_regression_cv_auc']:.3f})")
    axes[0].set_xlabel("Standardized Log-Odds (+ Increases Attrition, - Retains)")

    rf_df = pd.DataFrame(model_results["top_rf_drivers"]).sort_values("importance", ascending=True)
    axes[1].barh(rf_df["feature"], rf_df["importance"], color=ACCENT_TEAL)
    axes[1].set_title(f"Top Random Forest Feature Importances (5-Fold CV AUC = {model_results['random_forest_cv_auc']:.3f})")
    axes[1].set_xlabel("Gini Importance")

    fig.tight_layout()
    p8 = FIGURES_DIR / "08_attrition_driver_feature_importance.png"
    fig.savefig(p8, bbox_inches="tight")
    plt.close(fig)
    saved.append(p8)

    return saved


def main() -> None:
    df = pd.read_csv(CLEANED_PATH)
    stat_tests = run_statistical_tests(df)
    model_results = fit_driver_models(df)
    saved_figs = generate_figures(df, model_results)

    summary = {
        "dataset": {
            "total_employees": int(len(df)),
            "attrited_employees": int(df["AttritionFlag"].sum()),
            "retained_employees": int((df["AttritionFlag"] == 0).sum()),
            "attrition_rate_pct": round(float(df["AttritionFlag"].mean() * 100), 2),
            "avg_monthly_income": round(float(df["MonthlyIncome"].mean()), 2),
            "median_monthly_income": round(float(df["MonthlyIncome"].median()), 2),
            "avg_age": round(float(df["Age"].mean()), 2),
            "avg_tenure_years": round(float(df["YearsAtCompany"].mean()), 2),
        },
        "statistical_tests": stat_tests,
        "driver_models": model_results,
    }
    STATS_SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATS_SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("=== EDA & STATISTICAL SUMMARY ===")
    print(f"Attrition Rate: {summary['dataset']['attrition_rate_pct']}% ({summary['dataset']['attrited_employees']}/{summary['dataset']['total_employees']})")
    print(f"Logistic Regression 5-Fold ROC-AUC: {model_results['logistic_regression_cv_auc']}")
    print(f"Random Forest 5-Fold ROC-AUC      : {model_results['random_forest_cv_auc']}")
    print("\nTop 5 Chi-Square Associations (by Cramér's V):")
    for row in stat_tests["chi_square"][:5]:
        print(f"  - {row['feature']}: V={row['cramers_v']}, chi2={row['chi2']}, p={row['p_value']:.2e}")
    print("\nTop 5 Mann-Whitney U Numeric Differences (by |rank-biserial r|):")
    for row in stat_tests["mann_whitney_u"][:5]:
        print(f"  - {row['feature']}: r={row['rank_biserial_r']}, left_med={row['median_attrited']}, stay_med={row['median_retained']}, p={row['p_value']:.2e}")
    print(f"\nSaved {len(saved_figs)} figures to {FIGURES_DIR}")
    print(f"Saved JSON summary to {STATS_SUMMARY_PATH}")


if __name__ == "__main__":
    main()
