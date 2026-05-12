import sys
import os
import tempfile

import streamlit as st
import pandas as pd
import plotly.express as px

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from merge_engine import merge_data


LANGUAGES = {"en": "English 🇺🇸", "de": "Deutsch 🇩🇪"}

UI = {
    "lang_label": {"en": "Language / Sprache", "de": "Language / Sprache"},
    "app_title": {"en": "Scout Take-Rate Dashboard", "de": "Scout Take-Rate-Dashboard"},
    "uploads": {"en": "Upload Excel Files", "de": "Excel-Dateien hochladen"},
    "upload_tul": {"en": "Upload TUL (.xlsx)", "de": "TUL hochladen (.xlsx)"},
    "upload_cop": {"en": "Upload COPP (.xlsx)", "de": "COPP hochladen (.xlsx)"},
    "upload_tip": {"en": "Upload both files to override ./data inputs.",
                   "de": "Beide Dateien hochladen, um ./data zu überschreiben."},

    "filters": {"en": "Filter Options", "de": "Filteroptionen"},
    "mode_select": {"en": "Select View", "de": "Ansicht wählen"},
    "mode_sm0": {"en": "SM0 (Traveler)", "de": "SM0 (Traveler)"},
    "mode_sm1": {"en": "SM1 (Terra)", "de": "SM1 (Terra)"},
    "mode_avg": {"en": "Average", "de": "Durchschnitt"},

    "filter_part": {"en": "Filter by Part Number", "de": "Nach Teilenummer filtern"},
    "filter_pr": {"en": "Filter by PR Code", "de": "Nach PR-Code filtern"},
    "filter_group": {"en": "Filter by PR Group", "de": "Nach PR-Gruppe filtern"},
    "filter_nfuai": {"en": "Filter by NFUAI", "de": "Nach NFUAI filtern"},
    "filter_bucket": {"en": "Filter by Trim Bucket", "de": "Nach Trim-Bucket filtern"},

    "results": {"en": "Results Table", "de": "Ergebnistabelle"},
    "rows": {"en": "Rows", "de": "Zeilen"},
    "merge_uploaded": {"en": "Merging uploaded Excel files...", "de": "Excel-Dateien werden zusammengeführt..."},
    "merge_data_folder": {"en": "Merging Excel files from ./data folder...", "de": "Excel-Dateien aus ./data werden zusammengeführt..."},
    "no_data": {"en": "No merged data returned.", "de": "Keine Daten zurückgegeben."},

    "kpi_distinct_pr": {"en": "Distinct PR Codes", "de": "Eindeutige PR-Codes"},
    "kpi_avg_take": {"en": "Average Take Rate", "de": "Durchschnittliche Take-Rate"},
    "kpi_rows": {"en": "Visible Rows", "de": "Sichtbare Zeilen"},

    "chart_title": {"en": "Take Rate by PR Code", "de": "Take-Rate nach PR-Code"},
    "info_adjust": {"en": "Adjust filters to show results.", "de": "Filter anpassen, um Ergebnisse zu sehen."},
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


st.set_page_config(page_title="Scout Take-Rate Dashboard", layout="wide")

if "lang" not in st.session_state:
    st.session_state["lang"] = "en"

lang = st.sidebar.radio(
    UI["lang_label"]["en"],
    options=list(LANGUAGES.keys()),
    format_func=lambda k: LANGUAGES[k],
    index=list(LANGUAGES.keys()).index(st.session_state["lang"]),
)
st.session_state["lang"] = lang

st.title(f"🔧 {T(lang, 'app_title')}")

st.sidebar.header(f"📤 {T(lang, 'uploads')}")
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
        st.info("📁 **No data available.** Please upload TUL and COPP Excel files using the file uploader on the left.")
        st.stop()

except Exception as e:
    st.error(f"🚫 Data merge failed:\n\n{repr(e)}")
    raise

st.sidebar.header(f"🔍 {T(lang, 'filters')}")

# Recipe explanation
with st.sidebar.expander("📋 Recipe & Logic", expanded=False):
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

st.sidebar.header(f"🔍 {T(lang, 'filters')}")

mode_options = [T(lang, "mode_sm0"), T(lang, "mode_sm1"), T(lang, "mode_avg")]
mode_choice = st.sidebar.radio(T(lang, "mode_select"), mode_options)

if mode_choice == T(lang, "mode_sm0"):
    display_mode = "SM0"
elif mode_choice == T(lang, "mode_sm1"):
    display_mode = "SM1"
else:
    display_mode = "AVG"

parts = st.sidebar.multiselect(
    f"🔩 {T(lang, 'filter_part')}",
    sorted(df["Part_No"].dropna().astype(str).unique()) if "Part_No" in df.columns else []
)
prs = st.sidebar.multiselect(
    f"🏷️ {T(lang, 'filter_pr')}",
    sorted(df["PR_Token"].dropna().astype(str).unique()) if "PR_Token" in df.columns else []
)
groups = st.sidebar.multiselect(
    f"🧩 {T(lang, 'filter_group')}",
    sorted(df["PR_Group"].dropna().astype(str).unique()) if "PR_Group" in df.columns else []
)
nfuai_values = st.sidebar.multiselect(
    f"🧪 {T(lang, 'filter_nfuai')}",
    sorted(df["NFUAI"].dropna().astype(str).unique()) if "NFUAI" in df.columns else []
)
buckets = st.sidebar.multiselect(
    f"🎚️ {T(lang, 'filter_bucket')}",
    sorted(df["Trim_Bucket"].dropna().astype(str).unique()) if "Trim_Bucket" in df.columns else []
)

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

st.subheader(f"📄 {T(lang, 'results')} — {len(filtered)} {T(lang, 'rows')} ({mode_choice})")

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

st.dataframe(table_df, use_container_width=True)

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
        title=f"📊 {T(lang, 'chart_title')} — {mode_choice}",
        text_auto=".2%",
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info(f"ℹ️ {T(lang, 'info_adjust')}")