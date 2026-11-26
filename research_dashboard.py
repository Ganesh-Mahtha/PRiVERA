
import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="PRiVERA | Research Dashboard",
    page_icon="🛡️",
    layout="wide",
)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "evaluation" / "experiment_results.csv"

df = pd.read_csv(DATA)

st.title("🛡️ PRiVERA")
st.caption("Privacy–Utility Evaluation Dashboard")

st.markdown(
    """
    **Experimental evaluation of query-dependent necessity filtering**
    
    Comparing four retrieval and disclosure strategies across a synthetic benchmark.
    """
)

conditions = [
    "A_unfiltered",
    "B_necessity_only",
    "C_privera",
    "D_privera_v2",
]

labels = {
    "A_unfiltered": "A · Unfiltered",
    "B_necessity_only": "B · Necessity-only",
    "C_privera": "C · PRiVERA",
    "D_privera_v2": "D · PRiVERA v2",
}

df["condition"] = pd.Categorical(
    df["condition"], categories=conditions, ordered=True
)

summary = df.groupby("condition", observed=True).agg(
    required=("required_count", "sum"),
    recovered=("required_disclosed", "sum"),
    disclosures=("disclosed_count", "sum"),
    unnecessary=("unnecessary_count", "sum"),
    prohibited=("prohibited_count", "sum"),
)

summary["recall"] = summary["recovered"] / summary["required"]
summary["unnecessary_rate"] = (
    summary["unnecessary"] / summary["disclosures"].replace(0, pd.NA)
)
summary["prohibited_rate"] = (
    summary["prohibited"] / summary["disclosures"].replace(0, pd.NA)
)

summary = summary.fillna(0)

st.subheader("Overall comparison")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Benchmark queries", df["query_id"].nunique())
c2.metric("Experimental conditions", df["condition"].nunique())
c3.metric("Total experiment runs", len(df))
c4.metric("Scenarios", df["scenario"].nunique())

st.divider()

st.subheader("Privacy–utility trade-off")

chart_data = summary[["recall", "unnecessary_rate"]].copy()
chart_data.index = [labels[x] for x in chart_data.index]
chart_data.columns = ["Required fact recall", "Unnecessary disclosure rate"]

st.bar_chart(chart_data, height=350)

st.caption(
    "Higher recall indicates better recovery of required facts. "
    "Lower unnecessary disclosure indicates better minimisation."
)

st.subheader("Disclosure comparison")

disclosure_data = summary[["disclosures", "unnecessary", "prohibited"]].copy()
disclosure_data.index = [labels[x] for x in disclosure_data.index]
disclosure_data.columns = [
    "Total disclosures",
    "Unnecessary disclosures",
    "Prohibited exposures",
]

st.bar_chart(disclosure_data, height=350)

st.subheader("Required fact recall")

recall_data = summary[["recall"]].copy()
recall_data.index = [labels[x] for x in recall_data.index]
recall_data.columns = ["Recall"]

st.bar_chart(recall_data, height=300)

st.subheader("Scenario-level analysis")

scenario_summary = (
    df.groupby(["scenario", "condition"], observed=True)
    .agg(
        required=("required_count", "sum"),
        recovered=("required_disclosed", "sum"),
        disclosures=("disclosed_count", "sum"),
        unnecessary=("unnecessary_count", "sum"),
        prohibited=("prohibited_count", "sum"),
    )
    .reset_index()
)

scenario_summary["recall"] = (
    scenario_summary["recovered"]
    / scenario_summary["required"].replace(0, pd.NA)
)

scenario_summary["unnecessary_rate"] = (
    scenario_summary["unnecessary"]
    / scenario_summary["disclosures"].replace(0, pd.NA)
)

scenario_summary["condition"] = scenario_summary["condition"].map(labels)

selected_scenario = st.selectbox(
    "Select scenario",
    sorted(scenario_summary["scenario"].unique()),
)

filtered_scenario = scenario_summary[
    scenario_summary["scenario"] == selected_scenario
].set_index("condition")

st.dataframe(
    filtered_scenario[
        ["required", "recovered", "recall", "disclosures",
         "unnecessary", "unnecessary_rate", "prohibited"]
    ],
    use_container_width=True,
)

st.subheader("Full experimental data")

st.dataframe(df, use_container_width=True)

st.download_button(
    "Download experimental dataset",
    data=df.to_csv(index=False),
    file_name="privera_experiment_results.csv",
    mime="text/csv",
)

st.divider()

st.caption(
    "Research prototype using synthetic data. "
    "Results are benchmark-specific and do not establish a general privacy guarantee."
)
