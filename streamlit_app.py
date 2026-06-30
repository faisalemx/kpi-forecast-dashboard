"""Nimbus — SaaS Growth Analytics (demo dashboard).

A portfolio demonstration of BI + KPI forecasting on synthetic SaaS data.
Run locally with:

    streamlit run streamlit_app.py

or deploy free on Streamlit Community Cloud (it auto-detects this file).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.data import (
    acquisition_by_channel,
    customers_by_region,
    monthly_metrics,
    mrr_by_plan,
)
from src.forecast import seasonal_forecast

# ----------------------------------------------------------------------------- palette
INDIGO = "#6366f1"
VIOLET = "#a855f7"
TEAL = "#14b8a6"
GREEN = "#22c55e"
RED = "#ef4444"
SLATE = "#64748b"
PLAN_COLORS = {"Starter": "#c7d2fe", "Pro": "#6366f1", "Enterprise": "#4338ca"}
QUAL = ["#6366f1", "#a855f7", "#14b8a6", "#f59e0b", "#ef4444"]

st.set_page_config(page_title="Nimbus · Growth Analytics", page_icon="📈", layout="wide")

# ----------------------------------------------------------------------------- styling
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"], .stMarkdown, .stMetric { font-family: 'Inter', sans-serif; }
    .stApp { background: #f6f8fc; }
    .block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1250px; }
    #MainMenu, footer, header { visibility: hidden; }

    .hero { display:flex; align-items:flex-end; justify-content:space-between;
            margin-bottom: 0.4rem; }
    .hero h1 { font-size: 1.9rem; font-weight: 800; color:#0f172a; margin:0;
               letter-spacing:-0.02em; }
    .hero p { color:#64748b; font-size:0.95rem; margin:0.2rem 0 0 0; }
    .pill { background:#eef2ff; color:#4338ca; font-weight:600; font-size:0.72rem;
            padding:0.32rem 0.7rem; border-radius:999px; letter-spacing:0.03em;
            border:1px solid #e0e7ff; white-space:nowrap; }

    .kpi { background:#ffffff; border:1px solid #e8edf5; border-radius:18px;
           padding:1.1rem 1.2rem; box-shadow:0 1px 2px rgba(16,24,40,.04);
           height:100%; }
    .kpi .label { color:#64748b; font-size:0.78rem; font-weight:600;
                  text-transform:uppercase; letter-spacing:0.04em; }
    .kpi .value { color:#0f172a; font-size:1.85rem; font-weight:800;
                  margin:0.28rem 0 0.15rem 0; letter-spacing:-0.02em; }
    .kpi .delta { font-size:0.82rem; font-weight:600; }
    .kpi .delta.pos { color:#16a34a; }
    .kpi .delta.neg { color:#dc2626; }
    .kpi .delta .muted { color:#94a3b8; font-weight:500; }

    div[data-testid="stVerticalBlockBorderWrapper"] { background:#ffffff;
        border-radius:18px; border:1px solid #e8edf5;
        box-shadow:0 1px 2px rgba(16,24,40,.04); }
    .sect { font-weight:700; color:#0f172a; font-size:1rem; margin:0.1rem 0 0.2rem 0; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load():
    m = monthly_metrics()
    return m, mrr_by_plan(m), customers_by_region(m), acquisition_by_channel(m)


metrics, plan_mrr, region_df, channel_df = load()


# ----------------------------------------------------------------------------- helpers
def money(x: float) -> str:
    if abs(x) >= 1_000_000:
        return f"${x/1_000_000:.2f}M"
    if abs(x) >= 1_000:
        return f"${x/1_000:.1f}k"
    return f"${x:,.0f}"


def kpi_card(col, label, value, delta_pct, *, higher_is_better=True, suffix=" MoM"):
    good = (delta_pct >= 0) if higher_is_better else (delta_pct < 0)
    arrow = "▲" if delta_pct >= 0 else "▼"
    cls = "pos" if good else "neg"
    col.markdown(
        f"""<div class="kpi">
              <div class="label">{label}</div>
              <div class="value">{value}</div>
              <div class="delta {cls}">{arrow} {abs(delta_pct):.1f}%
                  <span class="muted">{suffix}</span></div>
            </div>""",
        unsafe_allow_html=True,
    )


def style_fig(fig, height=300, unified=True):
    fig.update_layout(
        height=height,
        template="plotly_white",
        margin=dict(l=8, r=8, t=10, b=8),
        font=dict(family="Inter, sans-serif", size=12.5, color="#0f172a"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified" if unified else "closest",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=11)),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#eef2f7", zeroline=False)
    return fig


# ----------------------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown("### Controls")
    horizon = st.slider("Forecast horizon (months)", 1, 6, 3)
    show_n = st.slider("History shown (months)", 6, len(metrics), len(metrics))
    st.divider()
    st.caption("Fictional SaaS product. **All data is synthetic** — for demonstration only.")

m = metrics.tail(show_n).reset_index(drop=True)

# ----------------------------------------------------------------------------- header
st.markdown(
    """
    <div class="hero">
      <div>
        <h1>📈 Nimbus — Growth Analytics</h1>
        <p>SaaS revenue, retention & KPI forecasting · live demo</p>
      </div>
      <span class="pill">SYNTHETIC DEMO DATA</span>
    </div>
    """,
    unsafe_allow_html=True,
)
st.write("")

# ----------------------------------------------------------------------------- KPI cards
last, prev = metrics.iloc[-1], metrics.iloc[-2]
c1, c2, c3, c4 = st.columns(4)
kpi_card(c1, "Monthly Recurring Revenue", money(last["mrr"]),
         (last["mrr"] / prev["mrr"] - 1) * 100)
kpi_card(c2, "Active Customers", f"{int(last['active_customers']):,}",
         (last["active_customers"] / prev["active_customers"] - 1) * 100)
kpi_card(c3, "Net Revenue Retention", f"{last['nrr']:.0f}%",
         last["nrr"] - prev["nrr"], suffix=" pts")
kpi_card(c4, "Monthly Churn", f"{last['churn_rate']:.1f}%",
         last["churn_rate"] - prev["churn_rate"], higher_is_better=False, suffix=" pts")

st.write("")

# ----------------------------------------------------------------------------- MRR + forecast
with st.container(border=True):
    st.markdown('<div class="sect">Monthly Recurring Revenue — actuals & forecast</div>',
                unsafe_allow_html=True)
    fc = seasonal_forecast(m["mrr"].to_numpy(), periods=horizon)
    future = pd.date_range(m["month"].max() + pd.DateOffset(months=1),
                           periods=horizon, freq="MS")
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=m["month"], y=m["mrr"], name="Actual MRR", mode="lines",
        line=dict(color=INDIGO, width=3), fill="tozeroy",
        fillcolor="rgba(99,102,241,0.10)"))
    # connect the last actual point to the forecast for a continuous line
    bridge_x = [m["month"].iloc[-1], *future]
    bridge_y = [m["mrr"].iloc[-1], *fc]
    fig.add_trace(go.Scatter(
        x=bridge_x, y=bridge_y, name=f"Forecast (+{horizon}m)", mode="lines+markers",
        line=dict(color=VIOLET, width=3, dash="dot"), marker=dict(size=6)))
    style_fig(fig, height=330)
    fig.update_yaxes(tickprefix="$", tickformat="~s")
    st.plotly_chart(fig, width="stretch")

# ----------------------------------------------------------------------------- row 1
a, b = st.columns(2)
with a:
    with st.container(border=True):
        st.markdown('<div class="sect">New vs churned customers</div>',
                    unsafe_allow_html=True)
        fig1 = go.Figure()
        fig1.add_trace(go.Bar(x=m["month"], y=m["new_customers"], name="New",
                              marker_color=GREEN))
        fig1.add_trace(go.Bar(x=m["month"], y=-m["churned_customers"], name="Churned",
                              marker_color=RED))
        style_fig(fig1, height=300)
        fig1.update_layout(barmode="relative")
        st.plotly_chart(fig1, width="stretch")

with b:
    with st.container(border=True):
        st.markdown('<div class="sect">Net Revenue Retention</div>',
                    unsafe_allow_html=True)
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=m["month"], y=m["nrr"], mode="lines",
                                  line=dict(color=TEAL, width=3), name="NRR"))
        fig2.add_hline(y=100, line_dash="dash", line_color=SLATE,
                       annotation_text="100% (break-even)", annotation_position="bottom right")
        style_fig(fig2, height=300)
        fig2.update_yaxes(ticksuffix="%")
        st.plotly_chart(fig2, width="stretch")

# ----------------------------------------------------------------------------- row 2
c, d = st.columns(2)
with c:
    with st.container(border=True):
        st.markdown('<div class="sect">MRR by plan</div>', unsafe_allow_html=True)
        pm = plan_mrr[plan_mrr["month"].isin(m["month"])]
        fig3 = px.area(pm, x="month", y="mrr", color="plan",
                       color_discrete_map=PLAN_COLORS,
                       category_orders={"plan": ["Enterprise", "Pro", "Starter"]})
        style_fig(fig3, height=300)
        fig3.update_yaxes(tickprefix="$", tickformat="~s")
        fig3.update_layout(legend_title_text="")
        st.plotly_chart(fig3, width="stretch")

with d:
    with st.container(border=True):
        st.markdown('<div class="sect">New customers by channel (last 3m)</div>',
                    unsafe_allow_html=True)
        fig4 = px.pie(channel_df, names="channel", values="new_customers", hole=0.58,
                      color_discrete_sequence=QUAL)
        fig4.update_traces(textposition="outside", textinfo="percent+label")
        style_fig(fig4, height=300, unified=False)
        fig4.update_layout(showlegend=False)
        st.plotly_chart(fig4, width="stretch")

# ----------------------------------------------------------------------------- row 3
with st.container(border=True):
    st.markdown('<div class="sect">Customers by region</div>', unsafe_allow_html=True)
    rdf = region_df.sort_values("customers")
    fig5 = px.bar(rdf, x="customers", y="region", orientation="h",
                  color="customers", color_continuous_scale="Purples")
    style_fig(fig5, height=260, unified=False)
    fig5.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="")
    st.plotly_chart(fig5, width="stretch")

st.caption(
    "Built with Streamlit + Plotly · forecasting: linear trend + seasonal adjustment · "
    "synthetic data, no real company represented."
)
