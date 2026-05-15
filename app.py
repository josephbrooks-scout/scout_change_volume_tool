import sys
import os
import tempfile

import streamlit as st
import pandas as pd
import plotly.express as px

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from merge_engine import merge_data


# Scout Theme Colors
SCOUT_BLUE = "#003D82"
SCOUT_LIGHT_BLUE = "#0066CC"
SCOUT_DARK = "#1A1A1A"
SCOUT_ACCENT = "#FFA500"

LANGUAGES = {"en": "English", "de": "Deutsch"}

UI = {
    "lang_label": {"en": "Language", "de": "Sprache"},
    "app_title": {"en": "Take-Rate Dashboard", "de": "Take-Rate-Dashboard"},
    "uploads": {"en": "Data Upload", "de": "Datenverwaltung"},
    "upload_tul": {"en": "TUL File (.xlsx)", "de": "TUL-Datei (.xlsx)"},
    "upload_cop": {"en": "COPP File (.xlsx)", "de": "COPP-Datei (.xlsx)"},
    "upload_tip": {"en": "Upload both files to analyze data.",
                   "de": "Beide Dateien hochladen zur Analyse."},

    "filters": {"en": "Filters", "de": "Filter"},
    "mode_select": {"en": "View Mode", "de": "Ansichtsmodus"},
    "mode_sm0": {"en": "SM0 (Traveler)", "de": "SM0 (Traveler)"},
    "mode_sm1": {"en": "SM1 (Terra)", "de": "SM1 (Terra)"},
    "mode_avg": {"en": "Average", "de": "Durchschnitt"},

    "filter_part": {"en": "Part Number", "de": "Teilenummer"},
    "filter_pr": {"en": "PR Code", "de": "PR-Code"},
    "filter_group": {"en": "PR Group", "de": "PR-Gruppe"},
    "filter_nfuai": {"en": "NFUAI", "de": "NFUAI"},
    "filter_bucket": {"en": "Trim Bucket", "de": "Trim-Bucket"},

    "results": {"en": "Analysis Results", "de": "Analyseergebnisse"},
    "rows": {"en": "Records", "de": "Datensätze"},
    "merge_uploaded": {"en": "Processing data...", "de": "Daten werden verarbeitet..."},
    "merge_data_folder": {"en": "Loading data...", "de": "Daten werden geladen..."},
    "no_data": {"en": "No data available.", "de": "Keine Daten verfügbar."},

    "kpi_distinct_pr": {"en": "PR Codes", "de": "PR-Codes"},
    "kpi_avg_take": {"en": "Avg Take Rate", "de": "Ø Take-Rate"},
    "kpi_rows": {"en": "Total Records", "de": "Datensätze"},

    "chart_title": {"en": "Take Rate Distribution", "de": "Take-Rate-Verteilung"},
    "info_adjust": {"en": "Apply filters to display results.", "de": "Wenden Sie Filter an, um Ergebnisse anzuzeigen."},
}

COLUMN_LABELS = {
    "ITEM": {"en": "Item", "de": "Position"},
    "PL": {"en": "PL", "de": "PL"},
    "NFUAI": {"en": "NFUAI", "de": "NFUAI"},
    "Part_No": {"en": "Part number", "de": "Teilenummer"},
    "Point_of_Use": {"en": "Point of use", "de": "Verbauort"},
    "Description": {"en": "Part designation", "de": "Teilebezeichnung"},
    "Node_Name": {"en": "Node name", "de": "Knotenname"},
    "PR_Group": {"en": "PR Group", "de": "PR-Gruppe"},
    "PR_Token": {"en": "PR Code", "de": "PR-Code"},
    "Trim_Bucket": {"en": "Trim bucket", "de": "Trim-Bucket"},
    "Take_Rate_PR_SM0": {"en": "Take rate PR SM0", "de": "Take-Rate PR SM0"},
    "Take_Rate_PR_SM1": {"en": "Take rate PR SM1", "de": "Take-Rate PR SM1"},
    "Trim_Mix_SM0": {"en": "Take rate Trim SM0", "de": "Take-Rate Trim SM0"},
    "Trim_Mix_SM1": {"en": "Take rate Trim SM1", "de": "Take-Rate Trim SM1"},
    "Final_TakeRate_SM0": {"en": "Ponderated take rate SM0", "de": "Ponderierte Take-Rate SM0"},
    "Final_TakeRate_SM1": {"en": "Ponderated take rate SM1", "de": "Ponderierte Take-Rate SM1"},
    "Final_TakeRate": {"en": "Ponderated take rate", "de": "Ponderierte Take-Rate"},
}


def T(lang: str, key: str) -> str:
    return UI.get(key, {}).get(lang, key)


@st.cache_data(show_spinner=False)
def _read_excel(uploaded_file) -> pd.DataFrame:
    return pd.read_excel(uploaded_file)


def _call_merge_data_with_uploads(tul_upload, cop_upload) -> pd.DataFrame:
    try:
        tul_df = _read_excel(tul_upload)
        cop_df = _read_excel(cop_upload)
        return merge_data(tul_df, cop_df)
    except Exception:
        pass

    try:
        with tempfile.TemporaryDirectory() as td:
            tul_path = os.path.join(td, "TUL.xlsx")
            cop_path = os.path.join(td, "COP.xlsx")

            with open(tul_path, "wb") as f:
                f.write(tul_upload.getbuffer())
            with open(cop_path, "wb") as f:
                f.write(cop_upload.getbuffer())

            return merge_data(tul_path, cop_path)
    except Exception:
        pass

    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)

    tul_path = os.path.join(data_dir, "TUL.xlsx")
    cop_path = os.path.join(data_dir, "COP.xlsx")

    with open(tul_path, "wb") as f:
        f.write(tul_upload.getbuffer())
    with open(cop_path, "wb") as f:
        f.write(cop_upload.getbuffer())

    return merge_data()


st.set_page_config(
    page_title="Scout Take-Rate Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Scout Theme CSS
scout_css = f"""
<style>
    /* Main theme colors */
    :root {{
        --scout-blue: {SCOUT_BLUE};
        --scout-light: {SCOUT_LIGHT_BLUE};
        --scout-dark: {SCOUT_DARK};
        --scout-accent: {SCOUT_ACCENT};
    }}

    /* Page background */
    .stApp {{
        background: #ffffff;
    }}

    /* Sidebar styling */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {SCOUT_BLUE} 0%, {SCOUT_DARK} 100%);
    }}
    
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
        padding-top: 2rem;
    }}

    /* Header styling */
    .header-container {{
        display: flex;
        align-items: center;
        gap: 1rem;
        margin-bottom: 2rem;
        padding: 1.5rem;
        background: linear-gradient(135deg, {SCOUT_BLUE} 0%, {SCOUT_LIGHT_BLUE} 100%);
        border-radius: 8px;
        color: white;
    }}

    .header-container h1 {{
        margin: 0;
        font-size: 2em;
        font-weight: 700;
    }}

    /* Radio button styling */
    .stRadio > label {{
        color: white !important;
        font-weight: 500;
    }}

    /* Metric cards */
    [data-testid="metric-container"] {{
        background: #ffffff !important;
        padding: 1.75rem 1.5rem !important;
        border-radius: 8px !important;
        border-left: 5px solid {SCOUT_BLUE} !important;
        border-top: 1px solid #e0e0e0 !important;
        border-right: 1px solid #e0e0e0 !important;
        border-bottom: 1px solid #e0e0e0 !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08) !important;
    }}

    [data-testid="metric-container"] label {{
        color: #1a1a1a !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        letter-spacing: 0.3px !important;
    }}

    [data-testid="metric-container"] [data-testid="stMetricValue"] {{
        color: {SCOUT_BLUE} !important;
        font-size: 2.8rem !important;
        font-weight: 800 !important;
        line-height: 1.2 !important;
    }}

    /* Subheader styling */
    h2 {{
        color: #ffffff !important;
        background: linear-gradient(90deg, {SCOUT_BLUE} 0%, {SCOUT_LIGHT_BLUE} 100%) !important;
        padding: 1.2rem 1.75rem !important;
        border-radius: 6px !important;
        margin: 2rem 0 1.5rem 0 !important;
        font-weight: 700 !important;
        border: none !important;
        font-size: 1.4rem !important;
        letter-spacing: 0.5px !important;
    }}

    /* Table styling */
    .stDataFrame {{
        border: 1px solid #ddd;
        border-radius: 6px;
    }}

    /* Expander styling */
    .streamlit-expanderHeader {{
        background: {SCOUT_LIGHT_BLUE} !important;
        color: white !important;
    }}

    /* Button styling */
    .stButton > button {{
        background: {SCOUT_BLUE} !important;
        color: white !important;
        border: none;
        border-radius: 4px;
        font-weight: 600;
    }}

    .stButton > button:hover {{
        background: {SCOUT_LIGHT_BLUE} !important;
    }}

    /* Text in sidebar */
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p {{
        color: white !important;
        font-weight: 500 !important;
    }}

    [data-testid="stSidebar"] h2 {{
        color: #ffffff !important;
        border-bottom: 2px solid {SCOUT_ACCENT} !important;
        font-weight: 700 !important;
    }}

    /* Info box styling */
    .stInfo {{
        background: #e3f2fd;
        border-left: 4px solid {SCOUT_BLUE};
    }}

    /* Warning box styling */
    .stWarning {{
        background: #fff3e0 !important;
        border-left: 4px solid {SCOUT_ACCENT} !important;
        color: #333333 !important;
    }}

    /* Ensure text is visible */
    .stMetric {{
        background: white !important;
    }}

    /* Text labels - improve visibility */
    .stMetricLabel {{
        color: #333333 !important;
        font-weight: 600 !important;
    }}

    /* General text visibility */
    p, span, label {{
        color: #333333 !important;
    }}

    /* Chart styling */
    .stPlotlyChart {{
        border-radius: 8px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }}

    /* Plotly chart title and text */
    .plotly .xtitle, .plotly .ytitle {{
        color: #1a1a1a !important;
        font-weight: 700 !important;
        font-size: 14px !important;
    }}

    /* Chart text labels */
    .plotly text {{
        color: #333333 !important;
        fill: #333333 !important;
        font-weight: 600 !important;
    }}

    /* Horizontal line styling */
    hr {{
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, {SCOUT_BLUE}, transparent);
        margin: 2rem 0;
    }}
</style>
"""

st.markdown(scout_css, unsafe_allow_html=True)

# Main page title at top-center
st.markdown(
    f"""
    <h1 style="color: {SCOUT_BLUE}; margin: 0.5rem 0 0 0; font-size: 3em; font-weight: 800; letter-spacing: -1px; text-align: center;">Take-Rate Dashboard</h1>
    <p style="color: #333; margin: 0.5rem 0 1.25rem 0; font-size: 1.1em; font-weight: 600; text-align: center;">Advanced Manufacturing Analytics Platform</p>
    """,
    unsafe_allow_html=True,
)

if "lang" not in st.session_state:
    st.session_state["lang"] = "en"

lang = st.sidebar.radio(
    "Language Selection",
    options=list(LANGUAGES.keys()),
    format_func=lambda k: LANGUAGES[k],
    index=list(LANGUAGES.keys()).index(st.session_state["lang"]),
)
st.session_state["lang"] = lang

if os.path.exists("logo_scout.svg"):
    side_left, side_center, side_right = st.sidebar.columns([1, 2, 1])
    with side_center:
        st.image("logo_scout.svg", width=170)

st.sidebar.header(T(lang, 'uploads'))
tul_file = st.sidebar.file_uploader(T(lang, "upload_tul"), type=["xlsx"])
cop_file = st.sidebar.file_uploader(T(lang, "upload_cop"), type=["xlsx"])
st.sidebar.caption(T(lang, "upload_tip"))

use_uploads = tul_file is not None and cop_file is not None

try:
    if use_uploads:
        with st.spinner(T(lang, "merge_uploaded")):
            df = _call_merge_data_with_uploads(tul_file, cop_file)
    else:
        try:
            with st.spinner(T(lang, "merge_data_folder")):
                df = merge_data()
        except FileNotFoundError:
            df = None

    if df is None or df.empty:
        st.info("No data available. Please upload TUL and COPP Excel files using the file uploader on the left.")
        st.stop()

except Exception as e:
    st.error(f"Data merge failed:\n\n{repr(e)}")
    st.stop()

# Check if df is valid before proceeding
if df is None or df.empty:
    st.error("Unable to load data. Please check your files and try again.")
    # Don't call st.stop() - it doesn't prevent code execution, instead just skip all dependent code
else:
    st.sidebar.header(f"🔍 {T(lang, 'filters')}")

    # Recipe explanation
    with st.sidebar.expander("Recipe & Logic", expanded=False):
        st.markdown("""
        **Data Processing Steps:**
        1. Break into SM0/SM1 views
        2. Filter out logistics (L) and special (I) positions
        3. Expand PR groups (e.g., 3LF/3LH → separate rows)
        4. Separate Z-parts from regular parts
        5. Calculate take rates:
           - **Take Rate PR**: Per part release (from COPP)
           - **Take Rate Trim**: Distribution within trim buckets
           - **Ponderated Rate**: Combined weighted result
        6. Final validation of 100% rule for consistency
        """)

    st.sidebar.header(T(lang, 'filters'))

    mode_options = [T(lang, "mode_sm0"), T(lang, "mode_sm1"), T(lang, "mode_avg")]
    mode_choice = st.sidebar.radio(T(lang, "mode_select"), mode_options)

    if mode_choice == T(lang, "mode_sm0"):
        display_mode = "SM0"
    elif mode_choice == T(lang, "mode_sm1"):
        display_mode = "SM1"
    else:
        display_mode = "AVG"

    # Compute filter options safely
    part_options = sorted(df["Part_No"].dropna().astype(str).unique()) if "Part_No" in df.columns else []
    pr_options = sorted(df["PR_Token"].dropna().astype(str).unique()) if "PR_Token" in df.columns else []
    group_options = sorted(df["PR_Group"].dropna().astype(str).unique()) if "PR_Group" in df.columns else []
    nfuai_options = sorted(df["NFUAI"].dropna().astype(str).unique()) if "NFUAI" in df.columns else []
    bucket_options = sorted(df["Trim_Bucket"].dropna().astype(str).unique()) if "Trim_Bucket" in df.columns else []

    parts = st.sidebar.multiselect(T(lang, 'filter_part'), part_options)
    prs = st.sidebar.multiselect(T(lang, 'filter_pr'), pr_options)
    groups = st.sidebar.multiselect(T(lang, 'filter_group'), group_options)
    nfuai_values = st.sidebar.multiselect(T(lang, 'filter_nfuai'), nfuai_options)
    buckets = st.sidebar.multiselect(T(lang, 'filter_bucket'), bucket_options)

    filtered = df.copy()

    if parts and "Part_No" in filtered.columns:
        filtered = filtered[filtered["Part_No"].astype(str).isin(parts)]

    if prs and "PR_Token" in filtered.columns:
        filtered = filtered[filtered["PR_Token"].astype(str).isin(prs)]

    if groups and "PR_Group" in filtered.columns:
        filtered = filtered[filtered["PR_Group"].astype(str).isin(groups)]

    if nfuai_values and "NFUAI" in filtered.columns:
        filtered = filtered[filtered["NFUAI"].astype(str).isin(nfuai_values)]

    if buckets and "Trim_Bucket" in filtered.columns:
        filtered = filtered[filtered["Trim_Bucket"].astype(str).isin(buckets)]

    if display_mode == "SM0":
        take_col = "Final_TakeRate_SM0"
    elif display_mode == "SM1":
        take_col = "Final_TakeRate_SM1"
    else:
        take_col = "Final_TakeRate"

    st.subheader(f"{T(lang, 'results')} — {len(filtered)} {T(lang, 'rows')} ({mode_choice})")

    # Core columns (matching recipe structure)
    display_cols = [
        "ITEM",
        "PL",
        "NFUAI",
        "Part_No",
        "Point_of_Use",
        "Z_Flag",
        "Description",
        "Node_Name",
        "PR_Group",
        "PR_Token",
        "Trim_Bucket",
        "Take_Rate_PR_SM0",
        "Take_Rate_PR_SM1",
        "Trim_Mix_SM0",
        "Trim_Mix_SM1",
        "Final_TakeRate_SM0",
        "Final_TakeRate_SM1",
    ]

    if display_mode == "AVG":
        display_cols.append("Final_TakeRate")

    display_cols = [c for c in display_cols if c in filtered.columns]
    table_df = filtered[display_cols].copy()

    # Rename columns for display
    display_names = {
        "ITEM": "ITEM",
        "PL": "PL",
        "NFUAI": "NFUAI",
        "Part_No": "Part Number",
        "Point_of_Use": "Point of Use",
        "Z_Flag": "Z",
        "Description": "Part Designation",
        "Node_Name": "Node Name",
        "PR_Group": "PART VAL.",
        "PR_Token": "PR Code",
        "Trim_Bucket": "Trim Bucket",
        "Take_Rate_PR_SM0": "Take Rate PR SM0",
        "Take_Rate_PR_SM1": "Take Rate PR SM1",
        "Trim_Mix_SM0": "Take Rate Trim SM0",
        "Trim_Mix_SM1": "Take Rate Trim SM1",
        "Final_TakeRate_SM0": "Ponderated Rate SM0",
        "Final_TakeRate_SM1": "Ponderated Rate SM1",
        "Final_TakeRate": "Ponderated Rate (Avg)",
    }

    table_df.columns = [display_names.get(c, c) for c in display_cols]

    # Format percentage columns
    pct_cols = [col for col in table_df.columns if "Rate" in col or "Take" in col]
    for col in pct_cols:
        if col in table_df.columns:
            table_df[col] = pd.to_numeric(table_df[col], errors="coerce")
            table_df[col] = table_df[col].apply(lambda x: f"{x:.2%}" if pd.notna(x) else "—")

    st.dataframe(table_df, width='stretch')

    distinct_pr = int(filtered["PR_Token"].nunique()) if "PR_Token" in filtered.columns else 0
    avg_take = float(pd.to_numeric(filtered[take_col], errors="coerce").dropna().mean()) if take_col in filtered.columns and filtered[take_col].notna().any() else float("nan")
    row_count = len(filtered)

    c1, c2, c3 = st.columns(3)
    c1.metric(T(lang, "kpi_distinct_pr"), distinct_pr)
    c2.metric(T(lang, "kpi_avg_take"), "—" if pd.isna(avg_take) else f"{avg_take:.2%}")
    c3.metric(T(lang, "kpi_rows"), row_count)

    # Z-parts breakdown (recipe step 6)
    st.markdown("---")
    z_parts = filtered[filtered["Z_Flag"].astype(str).str.upper() == "Z"] if "Z_Flag" in filtered.columns else pd.DataFrame()
    regular_parts = filtered[filtered["Z_Flag"].astype(str).str.upper() != "Z"] if "Z_Flag" in filtered.columns else filtered

    col_z1, col_z2, col_z3 = st.columns(3)
    col_z1.metric("Regular Parts (Non-Z)", len(regular_parts))
    col_z2.metric("Z-Parts (Variant)", len(z_parts))
    if len(z_parts) > 0:
        col_z3.metric("Z-Parts %", f"{len(z_parts) / len(filtered) * 100:.1f}%")

    if not filtered.empty and "PR_Token" in filtered.columns and take_col in filtered.columns:
        plot_df = (
            filtered.groupby("PR_Token", dropna=False)
            .agg({take_col: "mean"})
            .reset_index()
        )

        fig = px.bar(
            plot_df,
            x="PR_Token",
            y=take_col,
            title=f"{T(lang, 'chart_title')} — {mode_choice}",
            text_auto=".2%",
        )
        
        # Customize chart layout for better readability
        fig.update_layout(
            title={
                'text': f"{T(lang, 'chart_title')} — {mode_choice}",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 18, 'color': SCOUT_BLUE, 'family': 'Arial, sans-serif'},
            },
            plot_bgcolor='#f8f9fa',
            paper_bgcolor='#ffffff',
            font={'color': '#333333', 'family': 'Arial, sans-serif'},
            xaxis={'showgrid': True, 'gridwidth': 1, 'gridcolor': '#e0e0e0'},
            yaxis={'showgrid': True, 'gridwidth': 1, 'gridcolor': '#e0e0e0'},
        )
        
        fig.update_traces(
            marker_color=SCOUT_BLUE,
            marker_line_color=SCOUT_LIGHT_BLUE,
            marker_line_width=1.5,
        )
        
        st.plotly_chart(fig, width='stretch')
    else:
        st.info(T(lang, 'info_adjust'))
