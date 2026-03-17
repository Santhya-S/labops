import streamlit as st
import pandas as pd
import plotly.express as px
from db import engine
import queries


st.title("Lab Intelligence Dashboard")


def load_data(query):
    return pd.read_sql(query, engine)


# 1️⃣ TAT distribution
tat_data = load_data(queries.TAT_DISTRIBUTION)

fig = px.histogram(
    tat_data,
    x="total_tat_minutes",
    nbins=30,
    title="Turnaround Time Distribution"
)

st.plotly_chart(fig)


# 2️⃣ Average TAT by test
test_data = load_data(queries.AVG_TAT_BY_TEST)

fig2 = px.bar(
    test_data,
    x="test_type",
    y="avg_tat",
    title="Average TAT by Test Type"
)

st.plotly_chart(fig2)


# 3️⃣ Shift performance
shift_data = load_data(queries.SHIFT_PERFORMANCE)

fig3 = px.bar(
    shift_data,
    x="shift_code",
    y="avg_tat",
    title="Shift Performance"
)

st.plotly_chart(fig3)


# 4️⃣ Risk distribution
risk_data = load_data(queries.RISK_DISTRIBUTION)

fig4 = px.pie(
    risk_data,
    values="orders",
    names="risk_band",
    title="Risk Distribution"
)

st.plotly_chart(fig4)

# KPI section
col1, col2, col3, col4 = st.columns(4)

total_orders = load_data(queries.TOTAL_ORDERS).iloc[0,0]
avg_tat = load_data(queries.AVG_TAT).iloc[0,0]
sla_breach = load_data(queries.SLA_BREACH).iloc[0,0]
high_risk = load_data(queries.HIGH_RISK_ORDERS).iloc[0,0]

col1.metric("Total Orders", total_orders)
col2.metric("Average TAT (min)", avg_tat)
col3.metric("SLA Breach %", sla_breach)
col4.metric("High Risk Orders", high_risk)
