import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="GVSU RSO Funding & Engagement Dashboard (Prototype)",
    page_icon="📊",
    layout="wide",
)

# --- Header ---
st.title("📊 Student Organization Funding & Engagement Dashboard")
st.caption(
    "Interactive prototype built for **GVSU Office of Student Life** workflows: "
    "LakerLink status tracking, officer training (`Ignite/ReIgnite`), and Student Senate Allocations reporting. "
    "*(Uses synthetic/mock data solely for demonstration.)*"
)

# --- Load Data ---
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv("rso_sample_data.csv")
    df["approval_rate_pct"] = (
        (df["funding_approved"] / df["funding_requested"].replace(0, pd.NA)) * 100
    ).round(1).fillna(0)
    return df

df = load_data()

# --- Sidebar Filters ---
st.sidebar.header("Filter Organizations")
categories = sorted(df["category"].unique().tolist())
statuses = sorted(df["lakerlink_status"].unique().tolist())

selected_categories = st.sidebar.multiselect(
    "Category", options=categories, default=categories
)
selected_statuses = st.sidebar.multiselect(
    "LakerLink Status", options=statuses, default=statuses
)
training_filter = st.sidebar.radio(
    "Officer Training Completed?", options=["All", "Yes", "No"], index=0
)

filtered_df = df[
    df["category"].isin(selected_categories)
    & df["lakerlink_status"].isin(selected_statuses)
]
if training_filter != "All":
    filtered_df = filtered_df[filtered_df["officer_training_completed"] == training_filter]

# --- KPI Row ---
total_orgs = len(filtered_df)
active_orgs = int((filtered_df["lakerlink_status"] == "Active").sum())
pending_orgs = int((filtered_df["lakerlink_status"] == "Pending Renewal").sum())
total_requested = int(filtered_df["funding_requested"].sum())
total_approved = int(filtered_df["funding_approved"].sum())
training_pct = (
    (filtered_df["officer_training_completed"] == "Yes").mean() * 100
    if total_orgs > 0
    else 0.0
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Active RSOs", f"{active_orgs} / {total_orgs}")
k2.metric("Pending Renewals", f"{pending_orgs}")
k3.metric(
    "Funding Approved",
    f"${total_approved:,.0f}",
    delta=f"{(total_approved / total_requested * 100):.1f}% of ${total_requested:,.0f} req."
    if total_requested > 0
    else "0%",
)
k4.metric("Officer Training Done", f"{training_pct:.1f}%")

st.divider()

# --- Charts Row 1 ---
c1, c2 = st.columns(2)

with c1:
    st.subheader("Funding Requested vs. Approved by Category")
    cat_summary = (
        filtered_df.groupby("category", as_index=False)[
            ["funding_requested", "funding_approved"]
        ]
        .sum()
        .melt(id_vars="category", var_name="Type", value_name="Amount")
    )
    cat_summary["Type"] = cat_summary["Type"].map(
        {"funding_requested": "Requested", "funding_approved": "Approved"}
    )
    fig_fund = px.bar(
        cat_summary,
        x="category",
        y="Amount",
        color="Type",
        barmode="group",
        color_discrete_map={"Requested": "#6C8EBF", "Approved": "#143773"},
        labels={"category": "Category", "Amount": "Amount (USD)"},
    )
    fig_fund.update_layout(height=360, margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig_fund, use_container_width=True)

with c2:
    st.subheader("Events Held vs. Total Attendance")
    fig_scatter = px.scatter(
        filtered_df,
        x="events_held",
        y="total_attendance",
        size="active_members",
        color="category",
        hover_name="org_name",
        hover_data=["lakerlink_status", "officer_training_completed"],
        labels={
            "events_held": "Events Held (Semester)",
            "total_attendance": "Total Attendance",
            "category": "Category",
        },
    )
    fig_scatter.update_layout(height=360, margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig_scatter, use_container_width=True)

# --- Status Breakdown ---
st.subheader("LakerLink Renewal & Training Overview")
status_counts = (
    filtered_df.groupby(["lakerlink_status", "officer_training_completed"], as_index=False)
    .size()
    .rename(columns={"size": "count"})
)
fig_status = px.bar(
    status_counts,
    y="lakerlink_status",
    x="count",
    color="officer_training_completed",
    orientation="h",
    barmode="stack",
    color_discrete_map={"Yes": "#2E7D32", "No": "#C62828"},
    labels={
        "lakerlink_status": "LakerLink Status",
        "count": "Number of Organizations",
        "officer_training_completed": "Training Done",
    },
)
fig_status.update_layout(height=250, margin=dict(t=20, b=20, l=20, r=20))
st.plotly_chart(fig_status, use_container_width=True)

st.divider()

# --- Actionable Table ---
st.subheader("⚠️ Needs Attention (Pending Renewal, Inactive, or Training Incomplete)")
needs_attention = filtered_df[
    (filtered_df["lakerlink_status"] != "Active")
    | (filtered_df["officer_training_completed"] == "No")
].sort_values(by=["lakerlink_status", "org_name"])

st.dataframe(
    needs_attention[
        [
            "org_id",
            "org_name",
            "category",
            "lakerlink_status",
            "officer_training_completed",
            "active_members",
            "funding_requested",
            "funding_approved",
        ]
    ],
    use_container_width=True,
    hide_index=True,
)

csv_export = needs_attention.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download Outreach List (CSV)",
    data=csv_export,
    file_name="rso_needs_attention_outreach.csv",
    mime="text/csv",
)