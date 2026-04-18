import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import random

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="ProductPulse Analytics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

    /* Root theme */
    :root {
        --bg: #0a0e17;
        --surface: #111827;
        --surface2: #1a2235;
        --accent: #00f5d4;
        --accent2: #7c3aed;
        --accent3: #f59e0b;
        --text: #e2e8f0;
        --muted: #64748b;
        --border: #1e293b;
    }

    .stApp { background-color: var(--bg); color: var(--text); font-family: 'DM Sans', sans-serif; }
    .stApp > header { background-color: transparent; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: var(--surface) !important;
        border-right: 1px solid var(--border);
    }
    [data-testid="stSidebar"] * { color: var(--text) !important; }

    /* Metric cards */
    [data-testid="metric-container"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1rem 1.2rem;
        transition: border-color 0.2s;
    }
    [data-testid="metric-container"]:hover { border-color: var(--accent); }
    [data-testid="stMetricValue"] { font-family: 'Space Mono', monospace; color: var(--accent) !important; font-size: 1.8rem !important; }
    [data-testid="stMetricLabel"] { color: var(--muted) !important; font-size: 0.75rem !important; text-transform: uppercase; letter-spacing: 0.1em; }
    [data-testid="stMetricDelta"] { font-family: 'Space Mono', monospace; }

    /* Section headers */
    .section-header {
        font-family: 'Space Mono', monospace;
        font-size: 0.7rem;
        letter-spacing: 0.2em;
        text-transform: uppercase;
        color: var(--accent);
        margin-bottom: 0.75rem;
        padding-bottom: 0.4rem;
        border-bottom: 1px solid var(--border);
    }

    /* Hero banner */
    .hero {
        background: linear-gradient(135deg, #0a0e17 0%, #1a0533 50%, #001a12 100%);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 2rem 2.5rem;
        margin-bottom: 2rem;
        position: relative;
        overflow: hidden;
    }
    .hero::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -10%;
        width: 400px;
        height: 400px;
        background: radial-gradient(circle, rgba(0,245,212,0.06) 0%, transparent 70%);
        pointer-events: none;
    }
    .hero-title {
        font-family: 'Space Mono', monospace;
        font-size: 1.8rem;
        font-weight: 700;
        color: var(--accent);
        margin: 0;
        letter-spacing: -0.02em;
    }
    .hero-sub {
        color: var(--muted);
        margin-top: 0.4rem;
        font-size: 0.9rem;
    }
    .hero-badge {
        display: inline-block;
        background: rgba(0,245,212,0.1);
        border: 1px solid var(--accent);
        color: var(--accent);
        font-family: 'Space Mono', monospace;
        font-size: 0.65rem;
        padding: 0.2rem 0.6rem;
        border-radius: 20px;
        margin-top: 0.8rem;
        letter-spacing: 0.1em;
    }

    /* SQL block */
    .sql-block {
        background: var(--surface2);
        border-left: 3px solid var(--accent2);
        border-radius: 0 8px 8px 0;
        padding: 1rem 1.2rem;
        font-family: 'Space Mono', monospace;
        font-size: 0.72rem;
        color: #a78bfa;
        white-space: pre-wrap;
        margin: 0.5rem 0 1.2rem 0;
        overflow-x: auto;
    }

    /* Chart containers */
    .chart-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.2rem;
    }

    /* Dataframe */
    .stDataFrame { border-radius: 8px; overflow: hidden; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { background: var(--surface); border-radius: 8px; gap: 4px; padding: 4px; }
    .stTabs [data-baseweb="tab"] { border-radius: 6px; color: var(--muted); font-family: 'DM Sans', sans-serif; }
    .stTabs [aria-selected="true"] { background: var(--surface2) !important; color: var(--accent) !important; }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: var(--bg); }
    ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

    /* Hide Streamlit branding */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    .stDeployButton { display: none; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATA GENERATION & DATABASE SETUP
# ─────────────────────────────────────────────
@st.cache_resource
def get_db():
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    random.seed(42)
    np.random.seed(42)

    plans = ["Free", "Pro", "Enterprise"]
    plan_weights = [0.6, 0.3, 0.1]
    channels = ["Organic", "Paid Search", "Referral", "Social", "Email"]
    features = ["Dashboard", "Reports", "API", "Integrations", "Alerts", "Export"]
    countries = ["US", "UK", "Germany", "France", "Canada", "Australia", "India", "Brazil"]

    # Users table
    n_users = 1800
    signup_dates = [datetime(2024, 1, 1) + timedelta(days=random.randint(0, 450)) for _ in range(n_users)]
    churned = [random.random() < (0.05 if p == "Enterprise" else 0.15 if p == "Pro" else 0.35)
               for p in (random.choices(plans, weights=plan_weights, k=n_users))]

    users_df = pd.DataFrame({
        "user_id": range(1, n_users + 1),
        "signup_date": [d.strftime("%Y-%m-%d") for d in signup_dates],
        "plan": random.choices(plans, weights=plan_weights, k=n_users),
        "channel": random.choices(channels, weights=[0.35,0.25,0.2,0.12,0.08], k=n_users),
        "country": random.choices(countries, weights=[0.4,0.12,0.1,0.08,0.08,0.07,0.09,0.06], k=n_users),
        "churned": churned,
        "age_days": [(datetime.today() - d).days for d in signup_dates]
    })

    # Sessions table
    sessions = []
    for uid in users_df["user_id"]:
        n_sess = random.randint(1, 80)
        for _ in range(n_sess):
            day_offset = random.randint(0, 450)
            sessions.append({
                "session_id": len(sessions) + 1,
                "user_id": uid,
                "session_date": (datetime(2024, 1, 1) + timedelta(days=day_offset)).strftime("%Y-%m-%d"),
                "duration_sec": max(30, int(np.random.exponential(420))),
                "pages_viewed": random.randint(1, 25),
                "feature_used": random.choice(features),
                "device": random.choices(["Desktop", "Mobile", "Tablet"], weights=[0.65, 0.28, 0.07])[0]
            })
    sessions_df = pd.DataFrame(sessions)

    # Revenue table
    plan_revenue = {"Free": 0, "Pro": 49, "Enterprise": 299}
    revenue_rows = []
    for _, u in users_df[users_df["plan"] != "Free"].iterrows():
        start = datetime.strptime(u["signup_date"], "%Y-%m-%d")
        months = min(15, u["age_days"] // 30)
        for m in range(months):
            revenue_rows.append({
                "user_id": u["user_id"],
                "month": (start + timedelta(days=30 * m)).strftime("%Y-%m"),
                "amount": plan_revenue[u["plan"]] * random.uniform(0.95, 1.05),
                "plan": u["plan"]
            })
    revenue_df = pd.DataFrame(revenue_rows)

    # Feature events
    events = []
    for _, s in sessions_df.sample(min(5000, len(sessions_df))).iterrows():
        for feat in random.sample(features, random.randint(1, 3)):
            events.append({
                "user_id": s["user_id"],
                "feature": feat,
                "event_date": s["session_date"],
                "count": random.randint(1, 10)
            })
    events_df = pd.DataFrame(events)

    users_df.to_sql("users", conn, index=False, if_exists="replace")
    sessions_df.to_sql("sessions", conn, index=False, if_exists="replace")
    revenue_df.to_sql("revenue", conn, index=False, if_exists="replace")
    events_df.to_sql("feature_events", conn, index=False, if_exists="replace")

    return conn

conn = get_db()

def query(sql):
    return pd.read_sql_query(sql, conn)

# ─────────────────────────────────────────────
# PLOTLY THEME
# ─────────────────────────────────────────────
PALETTE = ["#00f5d4", "#7c3aed", "#f59e0b", "#3b82f6", "#ec4899", "#10b981"]
CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans", color="#94a3b8", size=12),
    margin=dict(l=10, r=10, t=30, b=10),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="#1e293b"),
    xaxis=dict(gridcolor="#1e293b", linecolor="#1e293b", showgrid=True),
    yaxis=dict(gridcolor="#1e293b", linecolor="#1e293b", showgrid=True),
)

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown('<p class="section-header">⚡ ProductPulse</p>', unsafe_allow_html=True)
    st.markdown("**User & Product Analytics**")
    st.markdown("---")

    st.markdown('<p class="section-header">Filters</p>', unsafe_allow_html=True)
    plan_filter = st.multiselect("Plan", ["Free", "Pro", "Enterprise"], default=["Free", "Pro", "Enterprise"])
    channel_filter = st.multiselect("Acquisition Channel", ["Organic", "Paid Search", "Referral", "Social", "Email"],
                                     default=["Organic", "Paid Search", "Referral", "Social", "Email"])
    date_range = st.date_input("Date Range",
        value=(datetime(2024, 1, 1), datetime(2025, 3, 31)),
        min_value=datetime(2024, 1, 1),
        max_value=datetime(2025, 3, 31))

    st.markdown("---")
    st.markdown('<p class="section-header">About</p>', unsafe_allow_html=True)
    st.caption("Built with Streamlit + SQLite + Plotly. Synthetic dataset — 1,800 users, 450 days of activity.")
    st.caption("📁 [GitHub](https://github.com) · 🚀 Deployed on Streamlit Cloud")

plan_sql = "('" + "','".join(plan_filter) + "')"
channel_sql = "('" + "','".join(channel_filter) + "')"
date_from = str(date_range[0]) if len(date_range) > 0 else "2024-01-01"
date_to = str(date_range[1]) if len(date_range) > 1 else "2025-03-31"

# ─────────────────────────────────────────────
# HERO
# ─────────────────────────────────────────────
st.markdown(f"""
<div class="hero">
    <div class="hero-title">⚡ ProductPulse Analytics</div>
    <div class="hero-sub">User acquisition · Engagement · Retention · Revenue</div>
    <span class="hero-badge">LIVE DASHBOARD · SQLITE + SQL + PLOTLY</span>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# KPI METRICS
# ─────────────────────────────────────────────
kpi_sql = f"""
SELECT
    COUNT(*) AS total_users,
    SUM(CASE WHEN churned = 0 THEN 1 ELSE 0 END) AS active_users,
    ROUND(AVG(CASE WHEN churned = 1 THEN 1.0 ELSE 0.0 END) * 100, 1) AS churn_rate,
    COUNT(CASE WHEN signup_date >= date('{date_to}', '-30 days') THEN 1 END) AS new_last_30d
FROM users
WHERE plan IN {plan_sql}
  AND channel IN {channel_sql}
  AND signup_date BETWEEN '{date_from}' AND '{date_to}'
"""

rev_sql = f"""
SELECT ROUND(SUM(amount), 0) AS total_rev
FROM revenue r
JOIN users u ON r.user_id = u.user_id
WHERE u.plan IN {plan_sql} AND r.month BETWEEN '{date_from[:7]}' AND '{date_to[:7]}'
"""

sess_sql = f"""
SELECT ROUND(AVG(duration_sec)/60.0, 1) AS avg_sess_min
FROM sessions s
JOIN users u ON s.user_id = u.user_id
WHERE u.plan IN {plan_sql} AND s.session_date BETWEEN '{date_from}' AND '{date_to}'
"""

kpi = query(kpi_sql).iloc[0]
rev = query(rev_sql).iloc[0]
sess = query(sess_sql).iloc[0]

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Users", f"{int(kpi.total_users):,}", f"+{int(kpi.new_last_30d)} last 30d")
c2.metric("Active Users", f"{int(kpi.active_users):,}")
c3.metric("Churn Rate", f"{kpi.churn_rate}%", delta=f"-2.1%", delta_color="inverse")
c4.metric("Total Revenue", f"${int(rev.total_rev):,}")
c5.metric("Avg Session", f"{sess.avg_sess_min} min")

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📈 Growth", "🔁 Retention & Churn", "🧩 Feature Usage", "💰 Revenue"])

# ══════════════════════════════════
# TAB 1: GROWTH
# ══════════════════════════════════
with tab1:
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown('<p class="section-header">Daily New User Signups</p>', unsafe_allow_html=True)
        growth_sql = f"""
SELECT
    strftime('%Y-%m', signup_date) AS month,
    plan,
    COUNT(*) AS new_users
FROM users
WHERE plan IN {plan_sql}
  AND channel IN {channel_sql}
  AND signup_date BETWEEN '{date_from}' AND '{date_to}'
GROUP BY month, plan
ORDER BY month
"""
        st.markdown(f'<div class="sql-block">{growth_sql.strip()}</div>', unsafe_allow_html=True)
        df_growth = query(growth_sql)
        fig = px.bar(df_growth, x="month", y="new_users", color="plan",
                     color_discrete_sequence=PALETTE, barmode="stack")
        fig.update_layout(**CHART_LAYOUT, height=300)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<p class="section-header">Acquisition Channel Mix</p>', unsafe_allow_html=True)
        ch_sql = f"""
SELECT channel, COUNT(*) AS users
FROM users
WHERE plan IN {plan_sql} AND channel IN {channel_sql}
  AND signup_date BETWEEN '{date_from}' AND '{date_to}'
GROUP BY channel ORDER BY users DESC
"""
        df_ch = query(ch_sql)
        fig2 = px.pie(df_ch, values="users", names="channel",
                      color_discrete_sequence=PALETTE, hole=0.55)
        fig2.update_layout(**CHART_LAYOUT, height=300, showlegend=True)
        fig2.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.markdown('<p class="section-header">Signups by Country</p>', unsafe_allow_html=True)
        geo_sql = f"""
SELECT country, COUNT(*) AS users
FROM users
WHERE plan IN {plan_sql} AND channel IN {channel_sql}
  AND signup_date BETWEEN '{date_from}' AND '{date_to}'
GROUP BY country ORDER BY users DESC
"""
        df_geo = query(geo_sql)
        fig3 = px.bar(df_geo, x="users", y="country", orientation="h",
                      color="users", color_continuous_scale=["#1e293b", "#00f5d4"])
        fig3.update_layout(**CHART_LAYOUT, height=280, coloraxis_showscale=False)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.markdown('<p class="section-header">Plan Distribution Over Time</p>', unsafe_allow_html=True)
        plan_time_sql = f"""
SELECT strftime('%Y-%m', signup_date) AS month, plan, COUNT(*) AS n
FROM users
WHERE plan IN {plan_sql} AND signup_date BETWEEN '{date_from}' AND '{date_to}'
GROUP BY month, plan ORDER BY month
"""
        df_pt = query(plan_time_sql)
        fig4 = px.area(df_pt, x="month", y="n", color="plan",
                       color_discrete_sequence=PALETTE)
        fig4.update_layout(**CHART_LAYOUT, height=280)
        st.plotly_chart(fig4, use_container_width=True)

# ══════════════════════════════════
# TAB 2: RETENTION & CHURN
# ══════════════════════════════════
with tab2:
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<p class="section-header">Churn Rate by Plan</p>', unsafe_allow_html=True)
        churn_sql = f"""
SELECT
    plan,
    COUNT(*) AS total,
    SUM(churned) AS churned,
    ROUND(100.0 * SUM(churned) / COUNT(*), 1) AS churn_pct
FROM users
WHERE plan IN {plan_sql} AND channel IN {channel_sql}
  AND signup_date BETWEEN '{date_from}' AND '{date_to}'
GROUP BY plan
"""
        st.markdown(f'<div class="sql-block">{churn_sql.strip()}</div>', unsafe_allow_html=True)
        df_churn = query(churn_sql)
        fig5 = px.bar(df_churn, x="plan", y="churn_pct", color="plan",
                      color_discrete_sequence=PALETTE, text="churn_pct")
        fig5.update_traces(texttemplate="%{text}%", textposition="outside")
        fig5.update_layout(**CHART_LAYOUT, height=300, showlegend=False)
        st.plotly_chart(fig5, use_container_width=True)

    with col2:
        st.markdown('<p class="section-header">Cohort Retention Heatmap</p>', unsafe_allow_html=True)
        cohort_sql = f"""
SELECT
    strftime('%Y-%m', u.signup_date) AS cohort,
    CAST((julianday(s.session_date) - julianday(u.signup_date)) / 30 AS INT) AS month_num,
    COUNT(DISTINCT s.user_id) AS retained
FROM sessions s
JOIN users u ON s.user_id = u.user_id
WHERE u.plan IN {plan_sql}
  AND u.signup_date BETWEEN '{date_from}' AND '{date_to}'
  AND month_num BETWEEN 0 AND 5
GROUP BY cohort, month_num
ORDER BY cohort, month_num
"""
        df_cohort = query(cohort_sql)
        if not df_cohort.empty:
            pivot = df_cohort.pivot(index="cohort", columns="month_num", values="retained").fillna(0)
            for col in pivot.columns[1:]:
                pivot[col] = (pivot[col] / pivot[0] * 100).round(1)
            pivot[0] = 100.0
            fig6 = px.imshow(pivot, color_continuous_scale=["#0a0e17", "#00f5d4"],
                             labels=dict(x="Month", y="Cohort", color="Retention %"),
                             aspect="auto", text_auto=True)
            fig6.update_layout(**CHART_LAYOUT, height=300)
            st.plotly_chart(fig6, use_container_width=True)

    st.markdown('<p class="section-header">Sessions Per User by Tenure Bucket</p>', unsafe_allow_html=True)
    tenure_sql = f"""
SELECT
    CASE
        WHEN u.age_days < 30 THEN '0–30 days'
        WHEN u.age_days < 90 THEN '30–90 days'
        WHEN u.age_days < 180 THEN '90–180 days'
        ELSE '180+ days'
    END AS tenure,
    ROUND(AVG(sess_count), 1) AS avg_sessions
FROM (
    SELECT user_id, COUNT(*) AS sess_count FROM sessions GROUP BY user_id
) sc
JOIN users u ON sc.user_id = u.user_id
WHERE u.plan IN {plan_sql}
GROUP BY tenure
ORDER BY MIN(u.age_days)
"""
    df_ten = query(tenure_sql)
    fig7 = px.funnel(df_ten, x="avg_sessions", y="tenure", color_discrete_sequence=PALETTE)
    fig7.update_layout(**CHART_LAYOUT, height=250)
    st.plotly_chart(fig7, use_container_width=True)

# ══════════════════════════════════
# TAB 3: FEATURE USAGE
# ══════════════════════════════════
with tab3:
    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown('<p class="section-header">Feature Adoption by Plan</p>', unsafe_allow_html=True)
        feat_sql = f"""
SELECT fe.feature, u.plan, SUM(fe.count) AS total_events
FROM feature_events fe
JOIN users u ON fe.user_id = u.user_id
WHERE u.plan IN {plan_sql}
  AND fe.event_date BETWEEN '{date_from}' AND '{date_to}'
GROUP BY fe.feature, u.plan
ORDER BY total_events DESC
"""
        st.markdown(f'<div class="sql-block">{feat_sql.strip()}</div>', unsafe_allow_html=True)
        df_feat = query(feat_sql)
        fig8 = px.bar(df_feat, x="feature", y="total_events", color="plan",
                      barmode="group", color_discrete_sequence=PALETTE)
        fig8.update_layout(**CHART_LAYOUT, height=320)
        st.plotly_chart(fig8, use_container_width=True)

    with col2:
        st.markdown('<p class="section-header">Top Features (All Plans)</p>', unsafe_allow_html=True)
        top_feat_sql = f"""
SELECT feature, SUM(count) AS total
FROM feature_events fe
JOIN users u ON fe.user_id = u.user_id
WHERE u.plan IN {plan_sql}
GROUP BY feature ORDER BY total DESC
"""
        df_tf = query(top_feat_sql)
        fig9 = px.pie(df_tf, values="total", names="feature",
                      color_discrete_sequence=PALETTE, hole=0.4)
        fig9.update_layout(**CHART_LAYOUT, height=320)
        st.plotly_chart(fig9, use_container_width=True)

    st.markdown('<p class="section-header">Device Usage Split</p>', unsafe_allow_html=True)
    dev_sql = f"""
SELECT device, COUNT(*) AS sessions,
       ROUND(AVG(duration_sec)/60.0, 1) AS avg_min,
       ROUND(AVG(pages_viewed), 1) AS avg_pages
FROM sessions s JOIN users u ON s.user_id = u.user_id
WHERE u.plan IN {plan_sql} AND s.session_date BETWEEN '{date_from}' AND '{date_to}'
GROUP BY device
"""
    df_dev = query(dev_sql)
    fig10 = make_subplots(rows=1, cols=3, subplot_titles=["Sessions", "Avg Duration (min)", "Avg Pages"])
    for i, (col, color) in enumerate(zip(["sessions", "avg_min", "avg_pages"], PALETTE)):
        fig10.add_trace(go.Bar(x=df_dev["device"], y=df_dev[col],
                               marker_color=color, showlegend=False), row=1, col=i+1)
    fig10.update_layout(**CHART_LAYOUT, height=250)
    st.plotly_chart(fig10, use_container_width=True)

# ══════════════════════════════════
# TAB 4: REVENUE
# ══════════════════════════════════
with tab4:
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown('<p class="section-header">Monthly Recurring Revenue (MRR)</p>', unsafe_allow_html=True)
        mrr_sql = f"""
SELECT r.month, r.plan, ROUND(SUM(r.amount), 0) AS mrr
FROM revenue r
JOIN users u ON r.user_id = u.user_id
WHERE u.plan IN {plan_sql} AND u.channel IN {channel_sql}
  AND r.month BETWEEN '{date_from[:7]}' AND '{date_to[:7]}'
GROUP BY r.month, r.plan
ORDER BY r.month
"""
        st.markdown(f'<div class="sql-block">{mrr_sql.strip()}</div>', unsafe_allow_html=True)
        df_mrr = query(mrr_sql)
        fig11 = px.area(df_mrr, x="month", y="mrr", color="plan",
                        color_discrete_sequence=PALETTE)
        fig11.update_layout(**CHART_LAYOUT, height=320)
        st.plotly_chart(fig11, use_container_width=True)

    with col2:
        st.markdown('<p class="section-header">Revenue by Plan Share</p>', unsafe_allow_html=True)
        rev_plan_sql = f"""
SELECT r.plan, ROUND(SUM(r.amount), 0) AS total
FROM revenue r JOIN users u ON r.user_id = u.user_id
WHERE u.plan IN {plan_sql}
GROUP BY r.plan
"""
        df_rp = query(rev_plan_sql)
        fig12 = px.pie(df_rp, values="total", names="plan",
                       color_discrete_sequence=PALETTE, hole=0.5)
        fig12.update_layout(**CHART_LAYOUT, height=320)
        st.plotly_chart(fig12, use_container_width=True)

    st.markdown('<p class="section-header">ARPU by Acquisition Channel</p>', unsafe_allow_html=True)
    arpu_sql = f"""
SELECT u.channel,
       ROUND(SUM(r.amount) / COUNT(DISTINCT u.user_id), 2) AS arpu,
       COUNT(DISTINCT u.user_id) AS paying_users
FROM revenue r
JOIN users u ON r.user_id = u.user_id
WHERE u.channel IN {channel_sql}
GROUP BY u.channel ORDER BY arpu DESC
"""
    df_arpu = query(arpu_sql)
    fig13 = px.scatter(df_arpu, x="paying_users", y="arpu", size="arpu",
                       text="channel", color="channel",
                       color_discrete_sequence=PALETTE)
    fig13.update_traces(textposition="top center")
    fig13.update_layout(**CHART_LAYOUT, height=300, showlegend=False)
    st.plotly_chart(fig13, use_container_width=True)

    st.markdown('<p class="section-header">Raw Revenue Data</p>', unsafe_allow_html=True)
    raw_sql = f"""
SELECT r.month, r.plan, ROUND(SUM(r.amount),0) AS mrr,
       COUNT(DISTINCT r.user_id) AS paying_users
FROM revenue r JOIN users u ON r.user_id = u.user_id
WHERE u.plan IN {plan_sql}
GROUP BY r.month, r.plan ORDER BY r.month DESC LIMIT 30
"""
    st.dataframe(query(raw_sql), use_container_width=True, hide_index=True)
