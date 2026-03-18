from db import engine
import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import text

st.set_page_config(layout="wide")
st.title("Lab Intelligence Dashboard")


# -----------------------------
# Helper: Load Data
# -----------------------------
def load_data(query):
    return pd.read_sql(query, engine)


# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.header("Filters")

test_type = st.sidebar.selectbox(
    "Test Type",
    ["All", "CBC", "PCR", "Blood", "Urine"]
)

shift = st.sidebar.selectbox(
    "Shift",
    ["All", "DAY", "EVENING", "NIGHT"]
)

priority = st.sidebar.selectbox(
    "Priority",
    ["All", "STAT", "URGENT", "ROUTINE"]
)

date_range = st.sidebar.date_input("Date Range")


# -----------------------------
# Dynamic Query Builder
# -----------------------------
def build_conditions():
    conditions = []

    if test_type != "All":
        conditions.append(f"l.test_type = '{test_type}'")

    if shift != "All":
        conditions.append(f"l.shift_code = '{shift}'")

    if priority != "All":
        conditions.append(f"l.priority = '{priority}'")

    if len(date_range) == 2:
        start, end = date_range
        conditions.append(
            f"l.order_placed_ts BETWEEN '{start}' AND '{end}'"
        )

    return conditions


def apply_filters(base_query):
    conditions = build_conditions()

    if conditions:
        return base_query + " WHERE " + " AND ".join(conditions)

    return base_query


# -----------------------------
# KPI Section
# -----------------------------
col1, col2, col3, col4 = st.columns(4)

kpi_query = """
SELECT
COUNT(*) AS total_orders,
ROUND(AVG(s.total_tat_minutes),1) AS avg_tat,
ROUND(
COUNT(*) FILTER (
    WHERE s.total_tat_minutes > t.p85_tat_minutes
) * 100.0 / COUNT(*),1
) AS breach_percentage
FROM lab_intelligence.lab_orders l
JOIN lab_intelligence.order_segments s
ON l.order_id = s.order_id
JOIN lab_intelligence.tat_thresholds t
ON l.test_type = t.test_type
AND l.priority = t.priority
AND l.shift_code = t.shift_code
"""

kpi_query = apply_filters(kpi_query)

kpi_data = load_data(kpi_query)

total_orders = kpi_data.iloc[0, 0]
avg_tat = kpi_data.iloc[0, 1]
sla_breach = kpi_data.iloc[0, 2]

# High risk KPI (separate query)
risk_query = """
SELECT COUNT(*) AS high_risk
FROM lab_intelligence.risk_inference_logs
WHERE risk_band = 'HIGH'
"""

high_risk = load_data(risk_query).iloc[0, 0]

col1.metric("Total Orders", total_orders)
col2.metric("Avg TAT (min)", avg_tat)
col3.metric("SLA Breach %", sla_breach)
col4.metric("High Risk Orders", high_risk)


# -----------------------------
# TAT Distribution
# -----------------------------
tat_query = """
SELECT s.total_tat_minutes
FROM lab_intelligence.lab_orders l
JOIN lab_intelligence.order_segments s
ON l.order_id = s.order_id
"""

tat_query = apply_filters(tat_query)

tat_data = load_data(tat_query)

fig1 = px.histogram(
    tat_data,
    x="total_tat_minutes",
    nbins=30,
    title="TAT Distribution"
)

st.plotly_chart(fig1, use_container_width=True)


# -----------------------------
# Avg TAT by Test
# -----------------------------
test_query = """
SELECT
l.test_type,
ROUND(AVG(s.total_tat_minutes),1) AS avg_tat
FROM lab_intelligence.lab_orders l
JOIN lab_intelligence.order_segments s
ON l.order_id = s.order_id
"""

test_query = apply_filters(test_query) + " GROUP BY l.test_type"

test_data = load_data(test_query)

fig2 = px.bar(
    test_data,
    x="test_type",
    y="avg_tat",
    title="Avg TAT by Test Type"
)

st.plotly_chart(fig2, use_container_width=True)


# -----------------------------
# Shift Performance
# -----------------------------
shift_query = """
SELECT
l.shift_code,
ROUND(AVG(s.total_tat_minutes),1) AS avg_tat
FROM lab_intelligence.lab_orders l
JOIN lab_intelligence.order_segments s
ON l.order_id = s.order_id
"""

shift_query = apply_filters(shift_query) + " GROUP BY l.shift_code"

shift_data = load_data(shift_query)

fig3 = px.bar(
    shift_data,
    x="shift_code",
    y="avg_tat",
    title="Shift Performance"
)

st.plotly_chart(fig3, use_container_width=True)


# -----------------------------
# Risk Distribution
# -----------------------------
risk_dist_query = """
SELECT risk_band, COUNT(*) AS orders
FROM lab_intelligence.risk_inference_logs
GROUP BY risk_band
"""

risk_dist = load_data(risk_dist_query)

fig4 = px.pie(
    risk_dist,
    values="orders",
    names="risk_band",
    title="Risk Distribution"
)

st.plotly_chart(fig4, use_container_width=True)


# -----------------------------
# Top Delayed Orders
# -----------------------------
st.subheader("Top Delayed Orders")

top_delay_query = """
SELECT
l.order_id,
l.test_type,
s.total_tat_minutes
FROM lab_intelligence.lab_orders l
JOIN lab_intelligence.order_segments s
ON l.order_id = s.order_id
"""

top_delay_query = apply_filters(top_delay_query) + " ORDER BY s.total_tat_minutes DESC LIMIT 10"

st.dataframe(load_data(top_delay_query))


# -----------------------------
# High Risk Orders Table
# -----------------------------
st.subheader("High Risk Orders")

high_risk_query = """
SELECT
order_id,
risk_band,
predicted_tat_minutes
FROM lab_intelligence.risk_inference_logs
WHERE risk_band = 'HIGH'
LIMIT 20
"""

st.dataframe(load_data(high_risk_query))