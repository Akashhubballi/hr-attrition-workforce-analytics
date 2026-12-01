
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="HR Attrition & Workforce Analytics",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = Path(__file__).parent / "data" / "processed" / "hr_attrition_cleaned.csv"


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data(path):
    df = pd.read_csv(path)

    numeric_columns = [
        "Age", "MonthlyIncome", "AnnualIncome", "YearsAtCompany",
        "TotalWorkingYears", "YearsInCurrentRole",
        "YearsSinceLastPromotion", "DistanceFromHome",
        "AttritionFlag", "OverTimeFlag", "AttritionRiskScore",
        "OverallSatisfactionScore", "WorkLifeBalance",
        "JobSatisfaction", "EnvironmentSatisfaction",
    ]

    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    return df


if not DATA_PATH.exists():
    st.error(f"Dataset not found: {DATA_PATH}")
    st.info(
        "Make sure data/processed/hr_attrition_cleaned.csv "
        "exists in your project."
    )
    st.stop()

df = load_data(DATA_PATH)

required_columns = [
    "EmployeeNumber", "Attrition", "Department", "JobRole",
    "MonthlyIncome", "OverTime", "Age", "YearsAtCompany",
]

missing = [col for col in required_columns if col not in df.columns]

if missing:
    st.error(f"Missing required columns: {', '.join(missing)}")
    st.stop()


# --------------------------------------------------
# HELPERS
# --------------------------------------------------

def money(value):
    if pd.isna(value):
        return "N/A"
    return f"${value:,.0f}"


def safe_rate(numerator, denominator):
    if denominator == 0:
        return 0
    return numerator / denominator * 100


def filtered_data(data, departments, roles, genders, overtime):
    result = data.copy()

    if departments:
        result = result[result["Department"].isin(departments)]

    if roles:
        result = result[result["JobRole"].isin(roles)]

    if genders and "Gender" in result.columns:
        result = result[result["Gender"].isin(genders)]

    if overtime != "All" and "OverTime" in result.columns:
        result = result[result["OverTime"] == overtime]

    return result


def attrition_summary(data, group_column):
    summary = (
        data.groupby(group_column, dropna=False)
        .agg(
            Employees=("EmployeeNumber", "count"),
            Attrition_Count=("AttritionFlag", "sum"),
        )
        .reset_index()
    )

    summary["Attrition_Rate"] = (
        summary["Attrition_Count"] / summary["Employees"] * 100
    )

    return summary.sort_values("Attrition_Rate", ascending=False)


# --------------------------------------------------
# SIDEBAR AND FILTERS
# --------------------------------------------------

st.sidebar.title("👥 HR Analytics")
st.sidebar.caption("Employee Attrition & Workforce Dashboard")
st.sidebar.divider()

pages = [
    "Executive Overview",
    "Attrition Analysis",
    "Department & Job Roles",
    "Compensation Analysis",
    "Employee Risk & Satisfaction",
    "Data Explorer",
]

selected_page = st.sidebar.radio("Navigate", pages)

st.sidebar.divider()
st.sidebar.subheader("Dashboard Filters")

departments = sorted(df["Department"].dropna().unique().tolist())
roles = sorted(df["JobRole"].dropna().unique().tolist())
genders = (
    sorted(df["Gender"].dropna().unique().tolist())
    if "Gender" in df.columns else []
)

selected_departments = st.sidebar.multiselect(
    "Department",
    departments,
    default=departments,
)

selected_roles = st.sidebar.multiselect(
    "Job Role",
    roles,
    default=roles,
)

selected_genders = st.sidebar.multiselect(
    "Gender",
    genders,
    default=genders,
) if genders else []

overtime_options = (
    ["All"] + sorted(df["OverTime"].dropna().unique().tolist())
    if "OverTime" in df.columns else ["All"]
)

selected_overtime = st.sidebar.selectbox(
    "OverTime",
    overtime_options,
)

data = filtered_data(
    df,
    selected_departments,
    selected_roles,
    selected_genders,
    selected_overtime,
)

if data.empty:
    st.warning("No employees match the selected filters. Change your filters.")
    st.stop()

total_employees = len(data)
attrited = int(data["AttritionFlag"].fillna(0).sum())
active = total_employees - attrited
attrition_rate = safe_rate(attrited, total_employees)
average_income = data["MonthlyIncome"].mean()
average_age = data["Age"].mean()

st.sidebar.caption(f"Showing {total_employees:,} employees")
st.sidebar.caption("Source: IBM HR Analytics sample dataset")


# --------------------------------------------------
# COMMON HEADER
# --------------------------------------------------

st.title("HR Employee Attrition & Workforce Analytics")
st.caption(
    "Explore workforce composition, employee attrition, "
    "compensation, satisfaction, and risk indicators."
)

st.divider()


# --------------------------------------------------
# PAGE 1: EXECUTIVE OVERVIEW
# --------------------------------------------------

if selected_page == "Executive Overview":

    st.header("Executive Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Employees", f"{total_employees:,}")
    c2.metric("Active Employees", f"{active:,}")
    c3.metric("Employees Attrited", f"{attrited:,}")
    c4.metric("Attrition Rate", f"{attrition_rate:.2f}%")

    c5, c6, c7 = st.columns(3)

    c5.metric("Average Monthly Income", money(average_income))
    c6.metric(
        "Average Age",
        f"{average_age:.1f}" if pd.notna(average_age) else "N/A",
    )
    c7.metric(
        "Average Tenure",
        f"{data['YearsAtCompany'].mean():.1f} years",
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Attrition Distribution")

        attrition_counts = (
            data["Attrition"]
            .value_counts()
            .rename_axis("Attrition")
            .reset_index(name="Employees")
        )

        fig = px.pie(
            attrition_counts,
            names="Attrition",
            values="Employees",
            hole=0.55,
        )
        fig.update_layout(legend_title_text="Status")
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Employees by Department")

        dept_counts = (
            data["Department"]
            .value_counts()
            .reset_index()
        )
        dept_counts.columns = ["Department", "Employees"]

        fig = px.bar(
            dept_counts,
            x="Department",
            y="Employees",
            color="Department",
            text="Employees",
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Workforce Attrition Snapshot")

    snapshot = attrition_summary(data, "Department")
    snapshot["Attrition_Rate"] = snapshot["Attrition_Rate"].round(2)

    st.dataframe(
        snapshot.rename(
            columns={
                "Attrition_Count": "Attrited Employees",
                "Attrition_Rate": "Attrition Rate (%)",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )


# --------------------------------------------------
# PAGE 2: ATTRITION ANALYSIS
# --------------------------------------------------

elif selected_page == "Attrition Analysis":

    st.header("Employee Attrition Analysis")

    left, right = st.columns(2)

    with left:
        st.subheader("Attrition by Overtime")

        if "OverTime" in data.columns:
            overtime_summary = attrition_summary(data, "OverTime")

            fig = px.bar(
                overtime_summary,
                x="OverTime",
                y="Attrition_Rate",
                text="Attrition_Rate",
                color="OverTime",
                labels={"Attrition_Rate": "Attrition Rate (%)"},
            )
            fig.update_traces(texttemplate="%{text:.1f}%")
            st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Attrition by Age Group")

        if "AgeGroup" in data.columns:
            age_summary = attrition_summary(data, "AgeGroup")

            fig = px.bar(
                age_summary,
                x="AgeGroup",
                y="Attrition_Rate",
                text="Attrition_Rate",
                labels={"Attrition_Rate": "Attrition Rate (%)"},
            )
            fig.update_traces(texttemplate="%{text:.1f}%")
            st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)

    with left:
        st.subheader("Attrition by Tenure")

        if "TenureBand" in data.columns:
            tenure_summary = attrition_summary(data, "TenureBand")

            fig = px.bar(
                tenure_summary,
                x="TenureBand",
                y="Attrition_Rate",
                color="Attrition_Rate",
                labels={"Attrition_Rate": "Attrition Rate (%)"},
            )
            st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Attrition by Marital Status")

        if "MaritalStatus" in data.columns:
            marital_summary = attrition_summary(data, "MaritalStatus")

            fig = px.bar(
                marital_summary,
                x="MaritalStatus",
                y="Attrition_Rate",
                text="Attrition_Rate",
                labels={"Attrition_Rate": "Attrition Rate (%)"},
            )
            fig.update_traces(texttemplate="%{text:.1f}%")
            st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# PAGE 3: DEPARTMENT AND JOB ROLE
# --------------------------------------------------

elif selected_page == "Department & Job Roles":

    st.header("Department & Job Role Analysis")

    left, right = st.columns(2)

    with left:
        st.subheader("Attrition Rate by Department")

        dept_summary = attrition_summary(data, "Department")

        fig = px.bar(
            dept_summary,
            x="Department",
            y="Attrition_Rate",
            color="Attrition_Rate",
            text="Attrition_Rate",
            labels={"Attrition_Rate": "Attrition Rate (%)"},
        )
        fig.update_traces(texttemplate="%{text:.1f}%")
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Attrition Rate by Job Role")

        role_summary = attrition_summary(data, "JobRole")

        fig = px.bar(
            role_summary.sort_values("Attrition_Rate"),
            x="Attrition_Rate",
            y="JobRole",
            orientation="h",
            color="Attrition_Rate",
            labels={"Attrition_Rate": "Attrition Rate (%)"},
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Department and Job Role Breakdown")

    pivot = pd.pivot_table(
        data,
        index="Department",
        columns="JobRole",
        values="AttritionFlag",
        aggfunc="mean",
    ) * 100

    fig = px.imshow(
        pivot,
        text_auto=".1f",
        aspect="auto",
        color_continuous_scale="RdYlGn_r",
        labels={"color": "Attrition Rate (%)"},
    )
    st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# PAGE 4: COMPENSATION
# --------------------------------------------------

elif selected_page == "Compensation Analysis":

    st.header("Compensation & Salary Analysis")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Average Monthly Income",
        money(data["MonthlyIncome"].mean()),
    )
    c2.metric(
        "Median Monthly Income",
        money(data["MonthlyIncome"].median()),
    )
    c3.metric(
        "Average Annual Income",
        money(data["AnnualIncome"].mean())
        if "AnnualIncome" in data.columns else "N/A",
    )

    left, right = st.columns(2)

    with left:
        st.subheader("Monthly Income Distribution")

        fig = px.histogram(
            data,
            x="MonthlyIncome",
            color="Attrition",
            nbins=30,
            marginal="box",
            barmode="overlay",
            opacity=0.7,
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Monthly Income by Job Role")

        fig = px.box(
            data,
            x="JobRole",
            y="MonthlyIncome",
            color="Attrition",
            points="outliers",
        )
        fig.update_xaxes(tickangle=35)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Salary vs Years of Experience")

    fig = px.scatter(
        data,
        x="TotalWorkingYears",
        y="MonthlyIncome",
        color="Attrition",
        size="JobLevel" if "JobLevel" in data.columns else None,
        hover_data=["JobRole", "Department", "YearsAtCompany"],
        labels={
            "TotalWorkingYears": "Total Working Years",
            "MonthlyIncome": "Monthly Income ($)",
        },
    )
    st.plotly_chart(fig, use_container_width=True)

    if "IncomeBracket" in data.columns:
        st.subheader("Employees by Income Bracket")

        income_summary = attrition_summary(data, "IncomeBracket")

        fig = px.bar(
            income_summary,
            x="IncomeBracket",
            y="Attrition_Rate",
            color="Attrition_Rate",
            labels={"Attrition_Rate": "Attrition Rate (%)"},
        )
        st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# PAGE 5: RISK AND SATISFACTION
# --------------------------------------------------

elif selected_page == "Employee Risk & Satisfaction":

    st.header("Employee Risk & Satisfaction Indicators")

    if "RiskTier" in data.columns:
        st.subheader("Attrition Risk Tier Distribution")

        risk_counts = (
            data["RiskTier"]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )
        risk_counts.columns = ["Risk Tier", "Employees"]

        fig = px.bar(
            risk_counts,
            x="Risk Tier",
            y="Employees",
            color="Risk Tier",
            text="Employees",
        )
        st.plotly_chart(fig, use_container_width=True)

    if "AttritionRiskScore" in data.columns:
        st.subheader("Risk Score Distribution")

        fig = px.histogram(
            data,
            x="AttritionRiskScore",
            color="Attrition",
            nbins=25,
            marginal="box",
        )
        st.plotly_chart(fig, use_container_width=True)

    satisfaction_columns = [
        col for col in [
            "EnvironmentSatisfaction",
            "JobSatisfaction",
            "RelationshipSatisfaction",
            "WorkLifeBalance",
            "JobInvolvement",
        ]
        if col in data.columns
    ]

    if satisfaction_columns:
        st.subheader("Satisfaction Indicators")

        satisfaction = (
            data.groupby("Attrition")[satisfaction_columns]
            .mean()
            .reset_index()
            .melt(
                id_vars="Attrition",
                var_name="Indicator",
                value_name="Average Score",
            )
        )

        fig = px.bar(
            satisfaction,
            x="Indicator",
            y="Average Score",
            color="Attrition",
            barmode="group",
            range_y=[0, 5],
        )
        fig.update_xaxes(tickangle=25)
        st.plotly_chart(fig, use_container_width=True)

    st.info(
        "Risk tiers and scores are exploratory indicators derived from this "
        "sample dataset. They should not be used to make decisions about "
        "individual employees."
    )


# --------------------------------------------------
# PAGE 6: DATA EXPLORER
# --------------------------------------------------

elif selected_page == "Data Explorer":

    st.header("Employee Data Explorer")

    st.write(
        "Explore the filtered employee records and download the data "
        "for further analysis."
    )

    search = st.text_input(
        "Search by Employee Number, Department, or Job Role"
    )

    display_data = data.copy()

    if search:
        search_mask = (
            display_data.astype(str)
            .apply(
                lambda column: column.str.contains(
                    search,
                    case=False,
                    na=False,
                )
            )
            .any(axis=1)
        )
        display_data = display_data[search_mask]

    st.caption(f"{len(display_data):,} employee records")

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True,
    )

    csv = display_data.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv,
        file_name="hr_attrition_filtered_data.csv",
        mime="text/csv",
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "HR Employee Attrition & Workforce Analytics | "
    "Built with Python, Pandas, Plotly and Streamlit"
)
st.caption(
    "Dataset: IBM HR Analytics Employee Attrition & Performance "
    "sample dataset. For educational and analytical purposes."
)
