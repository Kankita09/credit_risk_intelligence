import os
import json
from pathlib import Path
from io import BytesIO

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st


# -------------------------------------------------------------------
# Page configuration
# -------------------------------------------------------------------
st.set_page_config(  
    page_title="Credit Risk Intelligence",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)


# -------------------------------------------------------------------
# Styling
# -------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    }
    [data-testid="stSidebar"] * { color: #e2e8f0 !important; }
    .main { background-color: #f8fafc; }
    .kpi-card {
        background: white; border-radius: 12px; padding: 18px 20px;
        border-left: 4px solid #3b82f6;
        box-shadow: 0 1px 3px rgba(0,0,0,.08); margin-bottom: 8px;
    }
    .kpi-card.red { border-left-color: #ef4444; }
    .kpi-card.green { border-left-color: #10b981; }
    .kpi-card.amber { border-left-color: #f59e0b; }
    .kpi-card.purple { border-left-color: #8b5cf6; }
    .kpi-label {
        font-size: .75rem; font-weight: 600; text-transform: uppercase;
        letter-spacing: .08em; color: #64748b; margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 1.7rem; font-weight: 700; color: #0f172a;
        line-height: 1.15; font-family: 'JetBrains Mono', monospace;
    }
    .kpi-sub { font-size: .78rem; color: #94a3b8; margin-top: 4px; }
    .section-title {
        font-size: 1.05rem; font-weight: 700; color: #0f172a;
        margin: 20px 0 12px; padding-bottom: 8px;
        border-bottom: 2px solid #e2e8f0;
    }
    .insight-card {
        background: white; border-radius: 10px; padding: 15px 18px;
        margin: 8px 0; box-shadow: 0 1px 3px rgba(0,0,0,.07);
        border-left: 3px solid #3b82f6; font-size: .9rem;
        color: #334155; line-height: 1.5;
    }
    .insight-card.warning { border-left-color: #f59e0b; }
    .insight-card.danger { border-left-color: #ef4444; }
    .insight-card.success { border-left-color: #10b981; }
    .page-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e40af 100%);
        color: white; padding: 26px 30px; border-radius: 14px;
        margin-bottom: 22px;
    }
    .page-header h1 { font-size: 1.55rem; margin: 0 0 5px; color: white; }
    .page-header p { font-size: .88rem; color: #bfdbfe; margin: 0; }
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 1.5rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


# -------------------------------------------------------------------
# Dataset loading
# -------------------------------------------------------------------
DATA_FILE = "app_final.csv"
GOOGLE_DRIVE_FILE_ID = "1eDMpEgq-zmgNnagODRn5VDZnQEqi1K6j"


def _read_csv_bytes(content: bytes, source: str) -> pd.DataFrame:
    """Read CSV bytes and raise a useful error for HTML/error responses."""
    if not content:
        raise ValueError(f"{source} returned an empty response.")
    preview = content[:500].lstrip().lower()
    if preview.startswith(b"<!doctype html") or preview.startswith(b"<html"):
        raise ValueError(
            f"{source} returned an HTML page instead of a CSV. "
            "Check the Google Drive sharing permissions and file ID."
        )
    try:
        return pd.read_csv(BytesIO(content), low_memory=False)
    except Exception as exc:
        raise ValueError(f"Could not parse CSV from {source}: {exc}") from exc


def _download_google_drive(file_id: str) -> pd.DataFrame:
    """Download a public Google Drive CSV, including its large-file confirmation flow."""
    session = requests.Session()
    url = "https://drive.google.com/uc"
    response = session.get(
        url,
        params={"export": "download", "id": file_id},
        timeout=90,
    )
    response.raise_for_status()

    # Google Drive may require a confirmation token for larger files.
    token = None
    for key, value in response.cookies.items():
        if key.startswith("download_warning"):
            token = value
            break

    if token:
        response = session.get(
            url,
            params={"export": "download", "id": file_id, "confirm": token},
            timeout=90,
        )
        response.raise_for_status()

    return _read_csv_bytes(response.content, "Google Drive")


@st.cache_data(show_spinner=False)
def load_data() -> tuple[pd.DataFrame, str]:
    """
    Loading priority:
    1. app_final.csv beside app.py (recommended for Streamlit Cloud)
    2. CSV_URL environment variable / Streamlit secret
    3. Google Drive file ID configured below
    """
    local_candidates = [
        Path(__file__).resolve().parent / DATA_FILE,
        Path.cwd() / DATA_FILE,
    ]

    for path in local_candidates:
        if path.is_file():
            try:
                return pd.read_csv(path, low_memory=False), f"Local file: {path.name}"
            except Exception as exc:
                raise RuntimeError(f"Found {path.name}, but could not read it: {exc}") from exc

    csv_url = os.getenv("CSV_URL", "").strip()
    try:
        csv_url = st.secrets.get("CSV_URL", csv_url).strip()
    except Exception:
        pass

    if csv_url:
        response = requests.get(csv_url, timeout=90)
        response.raise_for_status()
        return _read_csv_bytes(response.content, "CSV_URL"), "CSV_URL"

    drive_id = os.getenv("GOOGLE_DRIVE_FILE_ID", GOOGLE_DRIVE_FILE_ID).strip()
    try:
        drive_id = st.secrets.get("GOOGLE_DRIVE_FILE_ID", drive_id).strip()
    except Exception:
        pass

    if drive_id:
        return _download_google_drive(drive_id), "Google Drive"

    raise FileNotFoundError(
        "app_final.csv was not found. Put it in the same folder as app.py "
        "or configure CSV_URL / GOOGLE_DRIVE_FILE_ID."
    )


@st.cache_data(show_spinner=False)
def load_summary() -> dict:
    candidates = [
        Path(__file__).resolve().parent / "summary_stats.json",
        Path.cwd() / "summary_stats.json",
    ]
    for path in candidates:
        if path.is_file():
            try:
                with path.open("r", encoding="utf-8") as file:
                    return json.load(file)
            except Exception:
                return {}
    return {}


def prepare_data(data: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names and create the derived fields used by the dashboard."""
    data = data.copy()
    data.columns = data.columns.astype(str).str.strip()
    data = data.loc[:, ~data.columns.duplicated()]

    # Numeric conversion for fields used in calculations/charts.
    numeric_columns = [
        "TARGET", "AMT_CREDIT", "AMT_INCOME_TOTAL", "AMT_ANNUITY",
        "AGE_YEARS", "DAYS_BIRTH", "BUREAU_LOAN_COUNT",
        "EXT_SOURCE_2", "EXT_SOURCE_3",
    ]
    for col in numeric_columns:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    # Home Credit DAYS_BIRTH values are negative days before the application.
    if "AGE_YEARS" not in data.columns and "DAYS_BIRTH" in data.columns:
        data["AGE_YEARS"] = data["DAYS_BIRTH"].abs() / 365.25

    if "AGE_GROUP" not in data.columns and "AGE_YEARS" in data.columns:
        data["AGE_GROUP"] = pd.cut(
            data["AGE_YEARS"],
            bins=[0, 30, 40, 50, 60, 70, np.inf],
            labels=["Under 30", "30-40", "40-50", "50-60", "60-70", "70+"],
            right=False,
        )

    if (
        "CREDIT_INCOME_RATIO" not in data.columns
        and {"AMT_CREDIT", "AMT_INCOME_TOTAL"}.issubset(data.columns)
    ):
        income = data["AMT_INCOME_TOTAL"].replace(0, np.nan)
        data["CREDIT_INCOME_RATIO"] = data["AMT_CREDIT"] / income

    if (
        "ANNUITY_INCOME_RATIO" not in data.columns
        and {"AMT_ANNUITY", "AMT_INCOME_TOTAL"}.issubset(data.columns)
    ):
        income = data["AMT_INCOME_TOTAL"].replace(0, np.nan)
        data["ANNUITY_INCOME_RATIO"] = data["AMT_ANNUITY"] / income

    return data


def has_columns(data: pd.DataFrame, columns: list[str]) -> bool:
    return all(col in data.columns for col in columns)


def section(title: str) -> None:
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


def header(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="page-header"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def show_missing(columns: list[str]) -> None:
    st.info("This chart needs columns that are not present in the loaded CSV: " + ", ".join(columns))


# Load data with a visible, actionable error instead of a raw traceback.
try:
    with st.spinner("Loading credit risk dataset..."):
        raw_df, data_source = load_data()
        df = prepare_data(raw_df)
        summary = load_summary()
except Exception as exc:
    st.error("The credit-risk dataset could not be loaded.")
    st.markdown(
        """
        **Recommended fix**
        1. Place `app_final.csv` in the same folder as `app.py`.
        2. Ensure the filename is exactly `app_final.csv` (including capitalization).
        3. If deploying on Streamlit Community Cloud, commit both files to the
           GitHub repository, or configure a valid `CSV_URL` / Google Drive ID.
        """
    )
    st.code(str(exc))
    st.stop()


# Minimum fields required for the core dashboard.
required = ["TARGET"]
missing_required = [col for col in required if col not in df.columns]
if missing_required:
    st.error(
        "The CSV loaded, but it is not the expected application-level dataset. "
        f"Missing required column(s): {', '.join(missing_required)}"
    )
    st.write("Columns found in this CSV:", df.columns.tolist())
    st.stop()

# Ensure TARGET is clean and usable.
df["TARGET"] = pd.to_numeric(df["TARGET"], errors="coerce")
df = df[df["TARGET"].isin([0, 1])].copy()
if df.empty:
    st.error("No usable TARGET values (0/1) were found in the CSV.")
    st.stop()


# -------------------------------------------------------------------
# Sidebar and global filters
# -------------------------------------------------------------------
pages = [
    "📊 Executive Overview",
    "🔍 Risk Segmentation",
    "📈 Credit Behavior",
    "🤖 AI Assistant",
]
with st.sidebar:
    st.markdown("### 🏦 Credit Risk Intelligence")
    st.markdown("*Home Credit Default Analysis*")
    st.markdown("---")
    page = st.radio("Navigate", pages, label_visibility="collapsed")
    st.markdown("---")
    st.markdown("**Dataset**")
    st.markdown(f"- {len(df):,} applicants")
    st.markdown(f"- {df.shape[1]} features")
    st.caption(f"Loaded from: {data_source}")
    st.markdown("---")
    st.markdown("**Global Filters**")

    if "CODE_GENDER" in df.columns:
        gender_options = sorted(df["CODE_GENDER"].dropna().astype(str).unique().tolist())
        gender_filter = st.multiselect("Gender", gender_options, default=gender_options)
    else:
        gender_filter = None

    if "NAME_CONTRACT_TYPE" in df.columns:
        loan_options = sorted(df["NAME_CONTRACT_TYPE"].dropna().astype(str).unique().tolist())
        loan_type_filter = st.multiselect("Loan Type", loan_options, default=loan_options)
    else:
        loan_type_filter = None

    if "AGE_YEARS" in df.columns and df["AGE_YEARS"].notna().any():
        min_age = max(0, int(np.floor(df["AGE_YEARS"].min())))
        max_age = int(np.ceil(df["AGE_YEARS"].max()))
        age_range = st.slider(
            "Age Range",
            min_value=min_age,
            max_value=max_age,
            value=(min_age, max_age),
        )
    else:
        age_range = None


filtered = df.copy()
if gender_filter is not None:
    filtered = filtered[filtered["CODE_GENDER"].astype(str).isin(gender_filter)]
if loan_type_filter is not None:
    filtered = filtered[filtered["NAME_CONTRACT_TYPE"].astype(str).isin(loan_type_filter)]
if age_range is not None:
    filtered = filtered[filtered["AGE_YEARS"].between(age_range[0], age_range[1])]

total = len(filtered)
defaults = int(filtered["TARGET"].sum()) if total else 0
default_rate = defaults / total * 100 if total else 0.0


# -------------------------------------------------------------------
# PAGE 1 - EXECUTIVE OVERVIEW
# -------------------------------------------------------------------
if page == "📊 Executive Overview":
    header(
        "📊 Executive Overview",
        "Portfolio-level credit risk summary · Home Credit Default Risk dataset",
    )

    kpi_cols = st.columns(5)
    kpis = [
        ("Total Applicants", f"{total:,}", "Filtered selection", "blue"),
        ("Default Rate", f"{default_rate:.1f}%", f"{defaults:,} defaults", "red"),
    ]
    if "AMT_CREDIT" in filtered.columns:
        kpis.append(("Avg Loan Amount", f"{filtered['AMT_CREDIT'].mean():,.0f}", "Per applicant", "green"))
    if "AMT_INCOME_TOTAL" in filtered.columns:
        kpis.append(("Avg Annual Income", f"{filtered['AMT_INCOME_TOTAL'].mean():,.0f}", "Per applicant", "amber"))
    if "AGE_YEARS" in filtered.columns:
        kpis.append(("Avg Applicant Age", f"{filtered['AGE_YEARS'].mean():.1f}", "Years old", "purple"))

    for col, (label, value, sub, color) in zip(kpi_cols, kpis):
        with col:
            st.markdown(
                f'<div class="kpi-card {color}"><div class="kpi-label">{label}</div>'
                f'<div class="kpi-value">{value}</div><div class="kpi-sub">{sub}</div></div>',
                unsafe_allow_html=True,
            )

    left, right = st.columns(2)
    with left:
        section("Loan Default Distribution")
        if total:
            fig = go.Figure(go.Pie(
                labels=["Repaid", "Defaulted"],
                values=[total - defaults, defaults],
                hole=0.6,
                marker_colors=["#10b981", "#ef4444"],
                textinfo="label+percent",
            ))
            fig.update_layout(
                height=300, showlegend=False,
                margin=dict(t=10, b=10, l=10, r=10),
                annotations=[dict(
                    text=f"{default_rate:.1f}%<br>Default",
                    x=.5, y=.5, showarrow=False, font_size=16,
                )],
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No applicants match the selected filters.")

    with right:
        section("Loan Amount Distribution")
        if "AMT_CREDIT" in filtered.columns:
            fig = go.Figure()
            for target, name, color in [(0, "Repaid", "#10b981"), (1, "Defaulted", "#ef4444")]:
                values = filtered.loc[filtered["TARGET"] == target, "AMT_CREDIT"].dropna()
                fig.add_trace(go.Histogram(x=values.clip(0, 1_500_000), name=name,
                                           marker_color=color, opacity=.65, nbinsx=45))
            fig.update_layout(
                barmode="overlay", height=300, xaxis_title="Loan Amount",
                yaxis_title="Applicants", plot_bgcolor="white", paper_bgcolor="white",
                margin=dict(t=10, b=35, l=35, r=10),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            show_missing(["AMT_CREDIT"])

    section("Default Rate by Income Type")
    if has_columns(filtered, ["NAME_INCOME_TYPE", "TARGET"]):
        income_def = (
            filtered.groupby("NAME_INCOME_TYPE", dropna=False)["TARGET"]
            .mean().mul(100).sort_values().reset_index(name="Default Rate")
        )
        fig = px.bar(income_def, x="Default Rate", y="NAME_INCOME_TYPE",
                     orientation="h", text=income_def["Default Rate"].map(lambda x: f"{x:.1f}%"))
        fig.update_traces(textposition="outside", marker_color="#3b82f6")
        fig.update_layout(height=330, yaxis_title="", xaxis_title="Default Rate (%)",
                          plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
    else:
        show_missing(["NAME_INCOME_TYPE", "TARGET"])

    section("Key Portfolio Observations")
    insight_cols = st.columns(3)
    observations = []
    if has_columns(filtered, ["NAME_INCOME_TYPE", "TARGET"]):
        rates = filtered.groupby("NAME_INCOME_TYPE")["TARGET"].mean().dropna() * 100
        if not rates.empty:
            observations.append(("Highest default-rate income segment",
                                 f"{rates.idxmax()} ({rates.max():.1f}%)", "danger"))
    if has_columns(filtered, ["AGE_GROUP", "TARGET"]):
        rates = filtered.groupby("AGE_GROUP", observed=True)["TARGET"].mean().dropna() * 100
        if not rates.empty:
            observations.append(("Highest default-rate age segment",
                                 f"{rates.idxmax()} ({rates.max():.1f}%)", "warning"))
    if has_columns(filtered, ["EXT_SOURCE_2", "TARGET"]):
        corr = filtered[["EXT_SOURCE_2", "TARGET"]].corr().iloc[0, 1]
        if pd.notna(corr):
            observations.append(("EXT_SOURCE_2 correlation with default",
                                 f"{corr:.3f} (negative indicates higher scores associate with lower default)", "success"))
    if not observations:
        observations = [("Dataset loaded", f"{len(filtered):,} rows available for analysis", "success")]
    for col, (label, value, kind) in zip(insight_cols, observations):
        with col:
            st.markdown(
                f'<div class="insight-card {kind}"><strong>{label}</strong><br>{value}</div>',
                unsafe_allow_html=True,
            )


# -------------------------------------------------------------------
# PAGE 2 - RISK SEGMENTATION
# -------------------------------------------------------------------
elif page == "🔍 Risk Segmentation":
    header("🔍 Risk Segmentation",
           "Explore how demographics, education, and family status relate to default risk")

    chart_pairs = [
        ("NAME_EDUCATION_TYPE", "Default Rate by Education"),
        ("NAME_FAMILY_STATUS", "Default Rate by Family Status"),
        ("AGE_GROUP", "Default Rate by Age Group"),
        ("NAME_HOUSING_TYPE", "Default Rate by Housing Type"),
    ]
    for start in (0, 2):
        cols = st.columns(2)
        for col, (field, title) in zip(cols, chart_pairs[start:start + 2]):
            with col:
                section(title)
                if has_columns(filtered, [field, "TARGET"]):
                    group = (
                        filtered.groupby(field, observed=True, dropna=False)["TARGET"]
                        .mean().mul(100).sort_values().reset_index(name="Default Rate")
                    )
                    group[field] = group[field].astype(str)
                    fig = px.bar(group, x="Default Rate", y=field, orientation="h",
                                 text=group["Default Rate"].map(lambda x: f"{x:.1f}%"))
                    fig.update_traces(textposition="outside", marker_color="#3b82f6")
                    fig.update_layout(height=290, yaxis_title="", xaxis_title="Default Rate (%)",
                                      margin=dict(t=10, b=10, l=10, r=55),
                                      plot_bgcolor="white", paper_bgcolor="white")
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    show_missing([field, "TARGET"])

    section("Risk Heatmap — Education × Family Status")
    if has_columns(filtered, ["NAME_EDUCATION_TYPE", "NAME_FAMILY_STATUS", "TARGET"]):
        pivot = filtered.pivot_table(
            values="TARGET", index="NAME_EDUCATION_TYPE",
            columns="NAME_FAMILY_STATUS", aggfunc="mean",
        ) * 100
        if not pivot.empty:
            fig = px.imshow(pivot.round(1), color_continuous_scale="RdYlGn_r",
                            text_auto=True, aspect="auto",
                            labels=dict(color="Default %"))
            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Darker red indicates a higher observed default rate.")
        else:
            st.info("Not enough data for this heatmap under the current filters.")
    else:
        show_missing(["NAME_EDUCATION_TYPE", "NAME_FAMILY_STATUS", "TARGET"])


# -------------------------------------------------------------------
# PAGE 3 - CREDIT BEHAVIOR
# -------------------------------------------------------------------
elif page == "📈 Credit Behavior":
    header("📈 Credit Behavior Analysis",
           "Explore income, loan amounts, external scores, and repayment-related indicators")

    left, right = st.columns(2)
    with left:
        section("Income vs Loan Amount")
        if has_columns(filtered, ["AMT_INCOME_TOTAL", "AMT_CREDIT", "TARGET"]):
            sample = filtered.sample(min(5000, len(filtered)), random_state=42) if len(filtered) else filtered
            sample = sample.copy()
            sample["Status"] = sample["TARGET"].map({0: "Repaid", 1: "Defaulted"})
            fig = px.scatter(sample, x="AMT_INCOME_TOTAL", y="AMT_CREDIT",
                             color="Status",
                             color_discrete_map={"Repaid": "#10b981", "Defaulted": "#ef4444"},
                             opacity=.45)
            fig.update_layout(height=320, plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
        else:
            show_missing(["AMT_INCOME_TOTAL", "AMT_CREDIT", "TARGET"])

    with right:
        section("Credit-to-Income Ratio by Default Status")
        if has_columns(filtered, ["CREDIT_INCOME_RATIO", "TARGET"]):
            fig = go.Figure()
            for target, name, color in [(0, "Repaid", "#10b981"), (1, "Defaulted", "#ef4444")]:
                vals = filtered.loc[filtered["TARGET"] == target, "CREDIT_INCOME_RATIO"].dropna().clip(0, 15)
                if not vals.empty:
                    fig.add_trace(go.Violin(y=vals, name=name, fillcolor=color,
                                            line_color=color, opacity=.7, box_visible=True))
            fig.update_layout(height=320, yaxis_title="Credit / Income Ratio",
                              plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
        else:
            show_missing(["CREDIT_INCOME_RATIO", "TARGET"])

    left, right = st.columns(2)
    with left:
        section("External Credit Scores vs Default")
        sources = [c for c in ["EXT_SOURCE_2", "EXT_SOURCE_3"] if c in filtered.columns]
        if sources:
            fig = go.Figure()
            for source in sources:
                for target, status, color in [(0, "Repaid", "#10b981"), (1, "Defaulted", "#ef4444")]:
                    vals = filtered.loc[filtered["TARGET"] == target, source].dropna()
                    if not vals.empty:
                        fig.add_trace(go.Box(y=vals, name=f"{source} - {status}",
                                             marker_color=color, boxmean=True))
            fig.update_layout(height=320, yaxis_title="External Credit Score",
                              plot_bgcolor="white", paper_bgcolor="white", showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            show_missing(["EXT_SOURCE_2 or EXT_SOURCE_3"])

    with right:
        section("Bureau Loan Count vs Default Rate")
        if has_columns(filtered, ["BUREAU_LOAN_COUNT", "TARGET"]):
            temp = filtered.copy()
            temp["BUREAU_LOAN_BUCKET"] = pd.cut(
                temp["BUREAU_LOAN_COUNT"],
                bins=[-np.inf, 0, 2, 5, 10, np.inf],
                labels=["0 loans", "1-2 loans", "3-5 loans", "6-10 loans", "10+ loans"],
            )
            group = temp.groupby("BUREAU_LOAN_BUCKET", observed=True)["TARGET"].mean().mul(100).reset_index(name="Default Rate")
            fig = px.bar(group, x="BUREAU_LOAN_BUCKET", y="Default Rate", text="Default Rate")
            fig.update_traces(marker_color="#8b5cf6",
                              texttemplate="%{text:.1f}%", textposition="outside")
            fig.update_layout(height=320, xaxis_title="Bureau loan count",
                              yaxis_title="Default Rate (%)",
                              plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("BUREAU_LOAN_COUNT is not present in this CSV; bureau analysis is skipped.")

    section("Monthly Payment Burden (Annuity / Income)")
    if has_columns(filtered, ["ANNUITY_INCOME_RATIO", "TARGET"]):
        fig = go.Figure()
        for target, name, color in [(0, "Repaid", "#10b981"), (1, "Defaulted", "#ef4444")]:
            vals = filtered.loc[filtered["TARGET"] == target, "ANNUITY_INCOME_RATIO"].dropna().clip(0, .5)
            if not vals.empty:
                fig.add_trace(go.Histogram(x=vals, name=name, marker_color=color,
                                           opacity=.65, nbinsx=50, histnorm="percent"))
        fig.update_layout(barmode="overlay", height=300,
                          xaxis_title="Monthly Annuity / Annual Income",
                          yaxis_title="% of applicants",
                          plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
    else:
        show_missing(["ANNUITY_INCOME_RATIO", "TARGET"])


# -------------------------------------------------------------------
# PAGE 4 - AI ASSISTANT
# -------------------------------------------------------------------
elif page == "🤖 AI Assistant":
    header("🤖 AI Financial Data Assistant",
           "Ask questions about the currently filtered dataset in plain English")

    st.markdown(
        '<div class="insight-card success"><strong>Try asking:</strong><br>'
        'Which income type has the highest default rate? · Compare default rates by gender · '
        'What is the average income of defaulted applicants?</div>',
        unsafe_allow_html=True,
    )

    def build_context(data: pd.DataFrame) -> str:
        lines = [
            "You are a data analyst assistant. Answer only from the dataset summary below.",
            f"Applicants in current filtered data: {len(data):,}",
            f"Defaults: {int(data['TARGET'].sum()):,}" if len(data) else "Defaults: 0",
            f"Default rate: {data['TARGET'].mean() * 100:.2f}%" if len(data) else "Default rate: 0%",
        ]
        for col in ["AMT_CREDIT", "AMT_INCOME_TOTAL", "AGE_YEARS"]:
            if col in data.columns:
                lines.append(f"Average {col}: {data[col].mean():,.2f}")
        for col in [
            "NAME_INCOME_TYPE", "NAME_EDUCATION_TYPE", "CODE_GENDER",
            "AGE_GROUP", "NAME_CONTRACT_TYPE", "NAME_HOUSING_TYPE",
            "NAME_FAMILY_STATUS",
        ]:
            if col in data.columns:
                rates = data.groupby(col, observed=True, dropna=False)["TARGET"].mean().mul(100)
                lines.append(f"\nDefault rates by {col} (%):\n{rates.round(2).to_string()}")
        lines.append(
            "\nExplain business meaning briefly. Do not claim causation. "
            "If the data does not contain the requested information, say so."
        )
        return "\n".join(lines)

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! Ask me about default rates, applicant segments, or credit behavior."}
        ]

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_question = st.chat_input("Ask a question about the credit risk data...")
    if user_question:
        st.session_state.messages.append({"role": "user", "content": user_question})
        with st.chat_message("user"):
            st.markdown(user_question)

        # Support both GROQ_API_KEY and the older GROK_API_KEY spelling.
        api_key = os.getenv("GROQ_API_KEY") or os.getenv("GROK_API_KEY")
        try:
            api_key = st.secrets.get("GROQ_API_KEY", api_key) or st.secrets.get("GROK_API_KEY", api_key)
        except Exception:
            pass

        if not api_key:
            answer = (
                "The AI service key is not configured. Add GROQ_API_KEY to your "
                "Streamlit secrets or environment variables. The dashboard charts remain available."
            )
        else:
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a concise credit-risk data analyst. Use only the supplied "
                        "dataset context, give exact figures when available, and distinguish "
                        "correlation from causation."
                    ),
                },
                {"role": "user", "content": build_context(filtered) + f"\n\nQuestion: {user_question}"},
            ]
            try:
                response = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {api_key}",
                             "Content-Type": "application/json"},
                    json={"model": "llama-3.3-70b-versatile",
                          "max_tokens": 900, "messages": messages},
                    timeout=45,
                )
                response.raise_for_status()
                answer = response.json()["choices"][0]["message"]["content"]
            except requests.RequestException as exc:
                answer = f"Could not connect to the AI service: {exc}"
            except (KeyError, IndexError, ValueError) as exc:
                answer = f"The AI service returned an unexpected response: {exc}"

        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.rerun()

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()
