# app_inline_credentials.py
import warnings
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
import streamlit as st
from sqlalchemy import create_engine
warnings.filterwarnings("ignore")

# =========================================================
# Page & Global Config
# =========================================================
st.set_page_config(
    page_title="Advanced Stock Analytics Hub",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------
# Inline DB credentials (per your request; Public code)
# ---------------------------
DB_USER = "read-only-user"
DB_PASSWORD = "75qN5Oqyx2s7Ozc"
DB_HOST = "34.100.233.227"
DB_PORT = "3306"
DB_NAME = "nova_prod"

@st.cache_resource(show_spinner=False)
def get_engine():
    """Create SQLAlchemy engine using inline credentials."""
    # Note: engine is a resource (reused across reruns)
    conn_str = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(conn_str, pool_pre_ping=True, pool_recycle=300, echo=False)
    return engine

# =========================================================
# Theme / Styles
# =========================================================
def load_theme_css() -> str:
    """Return CSS string for the application."""
    return """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');
    
    .stApp {
        background: linear-gradient(135deg, #0c0c0c 0%, #1a1a2e 25%, #16213e 50%, #0f3460 75%, #0c0c0c 100%);
        color: #ffffff;
    }
    
    .main-header {
        font-family: 'Inter', sans-serif;
        font-size: 3.5rem;
        font-weight: 800;
        color: #ffffff;
        text-align: center;
        margin-bottom: 2rem;
        padding: 1rem;
        text-shadow: 0 0 20px rgba(255, 255, 255, 0.3);
    }
    
    .metric-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(15px);
        padding: 2rem;
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
        margin-bottom: 1rem;
        position: relative;
        overflow: hidden;
    }
    
    .metric-card:hover {
        transform: translateY(-10px) scale(1.02);
        box-shadow: 0 20px 60px rgba(102, 126, 234, 0.4);
        border: 1px solid rgba(102, 126, 234, 0.5);
    }
    
    .metric-card::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(45deg, transparent, rgba(102, 126, 234, 0.1), transparent);
        transform: rotate(45deg);
        transition: all 0.5s ease;
        opacity: 0;
    }
    
    .metric-card:hover::before {
        opacity: 1;
        animation: shimmer 1s ease-in-out;
    }
    
    @keyframes shimmer {
        0% { transform: rotate(45deg) translate(-100%, -100%); }
        100% { transform: rotate(45deg) translate(100%, 100%); }
    }
    
    .chart-container {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 1.5rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.1);
        margin-bottom: 2rem;
        transition: all 0.3s ease;
    }
    
    .chart-container:hover {
        box-shadow: 0 12px 40px rgba(102, 126, 234, 0.3);
        border: 1px solid rgba(102, 126, 234, 0.3);
    }
    
    .insight-box {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.2), rgba(118, 75, 162, 0.2));
        backdrop-filter: blur(15px);
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        border-left: 5px solid #667eea;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2);
        animation: fadeInUp 0.8s ease-out;
        color: #ffffff;
    }
    
    .status-badge {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        padding: 0.7rem 1.5rem;
        border-radius: 25px;
        font-weight: 600;
        font-size: 0.9rem;
        margin: 0.3rem;
        display: inline-block;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        transition: all 0.3s ease;
    }
    
    .status-badge:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.5);
    }
    
    .prediction-card {
        background: linear-gradient(135deg, rgba(168, 237, 234, 0.2), rgba(254, 214, 227, 0.2));
        backdrop-filter: blur(15px);
        padding: 2rem;
        border-radius: 20px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
        border: 1px solid rgba(168, 237, 234, 0.3);
        margin: 1rem 0;
    }
    
    .analysis-section {
        background: rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(20px);
        border-radius: 25px;
        padding: 2rem;
        margin: 2rem 0;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .stSelectbox > div > div {
        background: rgba(255, 255, 255, 0.1) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 10px;
        color: white !important;
    }
    
    .stMultiSelect > div > div {
        background: rgba(255, 255, 255, 0.1) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 10px;
    }
    
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(30px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    .pulse-animation {
        animation: pulse 2s ease-in-out infinite;
    }
    
    .floating-card {
        animation: float 3s ease-in-out infinite;
    }
    
    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
        100% { transform: translateY(0px); }
    }
    
    .soft { opacity:0.85; }
    .kpi-label { font-size:0.85rem; opacity:0.85; margin-bottom:0.25rem; }
    .kpi-value { font-size:1.6rem; font-weight:800; margin-bottom:0.25rem; }
    .kpi-note { font-size:0.8rem; opacity:0.7; }
    .section-title { font-weight:700; font-size:1.1rem; margin:0.25rem 0 0.75rem; }
    </style>
    """

# =========================================================
# Data Loader
# =========================================================
@st.cache_data(ttl=30, show_spinner=True)
def load_data_from_db():
    query = """
        SELECT dates, symbol, operating_system, country, total_count, user_id
        FROM nova_prod.daily_stock_view;
    """
    engine = get_engine()
    df = pd.read_sql(query, engine)
    if "dates" in df.columns:
        df["dates"] = pd.to_datetime(df["dates"])
    return df

# =========================================================
# Analytics Helpers (cached)
# =========================================================
@st.cache_data(ttl=600, show_spinner=False)
def perform_pca_analysis(df):
    user_metrics = df.groupby("user_id").agg(
        total_activity=("total_count", "sum"),
        avg_activity=("total_count", "mean"),
        activity_std=("total_count", "std"),
        session_count=("total_count", "count"),
        unique_symbols=("symbol", "nunique"),
        active_days=("dates", "nunique"),
        countries=("country", lambda x: x.nunique()),
        os_types=("operating_system", lambda x: x.nunique()),
    ).fillna(0)
    numeric = user_metrics.select_dtypes(include=[np.number])
    if numeric.shape[0] < 2:
        raise ValueError("Not enough users for PCA.")
    scaler = StandardScaler()
    scaled = scaler.fit_transform(numeric)
    pca = PCA(n_components=min(3, scaled.shape[1]))
    res = pca.fit_transform(scaled)
    return res, pca.explained_variance_ratio_, user_metrics

@st.cache_data(ttl=600, show_spinner=False)
def create_advanced_time_series(df):
    daily = df.groupby("dates").agg(
        total_count=("total_count", "sum"),
        unique_users=("user_id", "nunique"),
        unique_symbols=("symbol", "nunique"),
    ).reset_index()
    daily["day_of_week"] = daily["dates"].dt.day_name()
    daily["ma_7"] = daily["total_count"].rolling(7, min_periods=1).mean()
    daily["ma_30"] = daily["total_count"].rolling(30, min_periods=1).mean()
    daily["volatility"] = daily["total_count"].rolling(7, min_periods=1).std().fillna(0)
    return daily

@st.cache_data(ttl=600, show_spinner=False)
def create_clustering_analysis(df):
    user_features = df.groupby("user_id").agg(
        total_activity=("total_count", "sum"),
        avg_activity=("total_count", "mean"),
        activity_variance=("total_count", "var"),
        symbol_diversity=("symbol", "nunique"),
        active_days=("dates", "nunique"),
        primary_country=("country", lambda x: x.mode().iloc[0] if len(x.mode()) > 0 else "Unknown"),
    ).fillna(0)
    numeric = user_features[["total_activity", "avg_activity", "activity_variance", "symbol_diversity", "active_days"]]
    if len(numeric) < 2:
        user_features["cluster"] = 0
        return user_features
    scaler = StandardScaler()
    scaled = scaler.fit_transform(numeric)
    n_clusters = min(5, max(2, len(scaled) // 10))
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init="auto")
    user_features["cluster"] = kmeans.fit_predict(scaled)
    return user_features

@st.cache_data(ttl=600, show_spinner=False)
def create_sentiment_like_analysis(df):
    daily = df.groupby("dates")["total_count"].sum()
    returns = daily.pct_change().fillna(0)
    def bucket(r):
        if r > 0.1: return "Very Positive"
        if r > 0.05: return "Positive"
        if r > -0.05: return "Neutral"
        if r > -0.1: return "Negative"
        return "Very Negative"
    sentiment = [bucket(r) for r in returns]
    return pd.DataFrame({"dates": daily.index, "activity": daily.values, "sentiment": sentiment, "returns": returns.values})

# -------- New: Forecast, Anomaly, Correlation, Geo --------
@st.cache_data(ttl=600, show_spinner=False)
def simple_forecast_series(daily_df, horizon=14):
    """Fast, dependency-light forecast: EWMA trend + seasonal weekday effect."""
    s = daily_df.set_index("dates")["total_count"].asfreq("D").interpolate().copy()
    trend = s.ewm(span=14, adjust=False).mean()
    # weekday seasonal effect
    weekday = s.groupby(s.index.dayofweek).mean()
    future_idx = pd.date_range(s.index.max() + pd.Timedelta(days=1), periods=horizon, freq="D")
    future_weekday = future_idx.dayofweek
    seasonal = pd.Series([weekday.get(w, weekday.mean()) for w in future_weekday], index=future_idx)
    # scale seasonal to current trend level
    seasonal = seasonal / seasonal.mean()
    last_trend = trend.iloc[-1]
    # assume flat trend continuation
    forecast = pd.Series(last_trend * seasonal.values, index=future_idx)
    conf_low = forecast * 0.9
    conf_high = forecast * 1.1
    return forecast, conf_low, conf_high

@st.cache_data(ttl=600, show_spinner=False)
def detect_anomalies(daily_df, z_thresh=2.5):
    """Z-score based anomaly detection on total_count."""
    s = daily_df["total_count"].astype(float)
    mu, sd = s.mean(), s.std(ddof=0)
    if sd == 0:
        return pd.DataFrame(columns=["dates", "total_count", "z", "anomaly"])
    z = (s - mu) / (sd if sd else 1.0)
    out = daily_df.copy()
    out["z"] = z.values
    out["anomaly"] = np.where(np.abs(z) >= z_thresh, "Anomaly", "Normal")
    return out

@st.cache_data(ttl=600, show_spinner=False)
def build_corr_matrix(df):
    feats = df.groupby("user_id").agg(
        total_activity=("total_count", "sum"),
        avg_activity=("total_count", "mean"),
        symbol_diversity=("symbol", "nunique"),
        active_days=("dates", "nunique"),
        country_diversity=("country", lambda x: x.nunique()),
        os_diversity=("operating_system", lambda x: x.nunique()),
    ).fillna(0)
    corr = feats.corr(numeric_only=True)
    return corr

@st.cache_data(ttl=600, show_spinner=False)
def country_agg(df):
    return (df.groupby("country", dropna=False)["total_count"]
              .sum()
              .reset_index()
              .rename(columns={"total_count": "activity"}))

# =========================================================
# Plotly Builders
# =========================================================
def create_animated_plotly_charts(df):
    bg_color = "rgba(12,12,12,0.0)"
    paper_bg = "rgba(12,12,12,0.85)"
    font_color = "white"
    charts = {}

    # Time series
    daily = create_advanced_time_series(df)
    fig_time = go.Figure()
    fig_time.add_trace(go.Scatter(x=daily["dates"], y=daily["total_count"], mode="lines+markers", name="Daily Activity"))
    fig_time.add_trace(go.Scatter(x=daily["dates"], y=daily["ma_7"], mode="lines", name="7D MA", line=dict(dash="dot")))
    fig_time.add_trace(go.Scatter(x=daily["dates"], y=daily["ma_30"], mode="lines", name="30D MA", line=dict(dash="dash")))
    fig_time.update_layout(
        title="Trend Over Time",
        xaxis_title="Date",
        yaxis_title="Activity Count",
        plot_bgcolor=bg_color, paper_bgcolor=paper_bg, font_color=font_color,
        margin=dict(l=10, r=10, t=40, b=10)
    )
    charts["time_series"] = fig_time

    # Forecast overlay
    try:
        fc, lo, hi = simple_forecast_series(daily, horizon=14)
        fig_fc = go.Figure()
        fig_fc.add_trace(go.Scatter(x=daily["dates"], y=daily["total_count"], mode="lines", name="History"))
        fig_fc.add_trace(go.Scatter(x=fc.index, y=fc.values, mode="lines+markers", name="Forecast"))
        fig_fc.add_trace(go.Scatter(x=fc.index, y=hi.values, mode="lines", name="High (10%)", line=dict(width=0.5, dash="dot")))
        fig_fc.add_trace(go.Scatter(x=fc.index, y=lo.values, mode="lines", name="Low (10%)", line=dict(width=0.5, dash="dot"), fill="tonexty"))
        fig_fc.update_layout(
            title="Short-term Forecast (EWMA + Seasonality)",
            xaxis_title="Date", yaxis_title="Projected Activity",
            plot_bgcolor=bg_color, paper_bgcolor=paper_bg, font_color=font_color,
            margin=dict(l=10, r=10, t=40, b=10)
        )
        charts["forecast"] = fig_fc
    except Exception:
        pass

    # PCA 3D
    try:
        pca_res, var_ratio, user_metrics = perform_pca_analysis(df)
        z_vals = pca_res[:, 2] if pca_res.shape[1] > 2 else np.zeros(len(pca_res))
        fig_pca = go.Figure(data=[go.Scatter3d(
            x=pca_res[:, 0], y=pca_res[:, 1], z=z_vals,
            mode="markers",
            marker=dict(size=6, color=user_metrics["total_activity"], showscale=True),
            text=[f"User {u}" for u in user_metrics.index]
        )])
        fig_pca.update_layout(
            title=f"PCA (Explained: {var_ratio.sum():.1%})",
            paper_bgcolor=paper_bg, font_color=font_color,
            margin=dict(l=10, r=10, t=40, b=10)
        )
        charts["pca_3d"] = fig_pca
    except Exception:
        pass

    # Calendar heatmap
    df_copy = df.copy()
    df_copy["week"] = df_copy["dates"].dt.isocalendar().week.astype(int)
    df_copy["weekday"] = df_copy["dates"].dt.day_name()
    cal = df_copy.groupby(["week", "weekday"])["total_count"].sum().reset_index()
    pivot = cal.pivot(index="weekday", columns="week", values="total_count").fillna(0)
    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    pivot = pivot.reindex(weekday_order)
    fig_calendar = px.imshow(pivot.values, x=pivot.columns, y=pivot.index, aspect="auto",
                             labels={"x":"Week","y":"Day"})
    fig_calendar.update_layout(
        title="Activity Calendar Heatmap",
        paper_bgcolor=paper_bg, font_color=font_color,
        margin=dict(l=10, r=10, t=40, b=10)
    )
    charts["calendar"] = fig_calendar

    # Clustering chart
    try:
        cluster_df = create_clustering_analysis(df)
        if "cluster" in cluster_df.columns:
            scatter = px.scatter(
                cluster_df.reset_index(),
                x="total_activity", y="symbol_diversity",
                color="cluster", size="active_days",
                hover_data=["primary_country"], title="User Clusters"
            )
            scatter.update_layout(paper_bgcolor=paper_bg, font_color=font_color, margin=dict(l=10, r=10, t=40, b=10))
            charts["clustering"] = scatter
    except Exception:
        pass

    # Sentiment-like bar
    sent = create_sentiment_like_analysis(df)
    if not sent.empty:
        fig_sent = px.bar(sent, x="dates", y="activity", color="sentiment", title="Activity-Based Sentiment")
        fig_sent.update_layout(paper_bgcolor=paper_bg, font_color=font_color, margin=dict(l=10, r=10, t=40, b=10))
        charts["sentiment"] = fig_sent

    return charts

# =========================================================
# Main App
# =========================================================
def main():
    st.markdown(load_theme_css(), unsafe_allow_html=True)
    
    # Header
    st.markdown('<div class="main-header"> Advanced Stock Analytics Universe</div>', unsafe_allow_html=True)

    # Load
    df = load_data_from_db()
    if df.empty:
        st.error("No rows returned from DB.")
        st.stop()

    # Clean
    df["symbol"] = df["symbol"].fillna("UNKNOWN")
    df["operating_system"] = df["operating_system"].fillna("Unknown OS")
    df["country"] = df["country"].fillna("Unknown Country")
    df = df.dropna(subset=["dates", "user_id", "total_count"])

    # Sidebar controls
    st.sidebar.header(" Advanced Analytics Panel")
    
    # 1. Quick Time Selection
    date_preset = st.sidebar.selectbox("Quick Time Selection",
        ["All Time", "Last 7 Days", "Last 30 Days", "Last 90 Days", "Custom Range"])
    
    max_date = df["dates"].max().date()
    if date_preset == "Last 7 Days":
        start_date = max_date - timedelta(days=7)
        end_date = max_date
    elif date_preset == "Last 30 Days":
        start_date = max_date - timedelta(days=30)
        end_date = max_date
    elif date_preset == "Last 90 Days":
        start_date = max_date - timedelta(days=90)
        end_date = max_date
    elif date_preset == "Custom Range":
        # 2. Custom Date Range
        dr = st.sidebar.date_input(
            "Custom Date Range",
            value=(df["dates"].min().date(), max_date),
            min_value=df["dates"].min().date(),
            max_value=max_date
        )
        start_date, end_date = (dr if isinstance(dr, tuple) and len(dr) == 2 else (df["dates"].min().date(), max_date))
    else:  # All Time - CHANGED: Default to all time, no filtering
        start_date = df["dates"].min().date()
        end_date = max_date

    # CHANGED: Remove data filtering - use all data by default
    filtered_df = df.copy()
    
    # Only apply date filtering if not "All Time"
    if date_preset != "All Time":
        mask = (df["dates"].dt.date >= start_date) & (df["dates"].dt.date <= end_date)
        filtered_df = df.loc[mask].copy()

    # 3. Top Performing Symbols (empty by default)
    all_symbols = sorted(filtered_df["symbol"].dropna().unique().tolist())
    top_symbols_count = filtered_df.groupby("symbol")["total_count"].sum().nlargest(15).index.tolist()
    symbols = st.sidebar.multiselect("Top Performing Symbols", all_symbols, default=[])
    if symbols:
        filtered_df = filtered_df[filtered_df["symbol"].isin(symbols)]

    # 4. User Activity Level
    user_activity_filter = st.sidebar.select_slider(
        "User Activity Level",
        ["All Users", "Light Users", "Moderate Users", "Heavy Users", "Power Users"],
        value="All Users"
    )
    
    if user_activity_filter != "All Users" and not filtered_df.empty:
        user_activity = filtered_df.groupby("user_id")["total_count"].sum()
        if user_activity_filter == "Light Users":
            target_users = user_activity[user_activity <= user_activity.quantile(0.25)].index
        elif user_activity_filter == "Moderate Users":
            target_users = user_activity[(user_activity > user_activity.quantile(0.25)) & (user_activity <= user_activity.quantile(0.75))].index
        elif user_activity_filter == "Heavy Users":
            target_users = user_activity[(user_activity > user_activity.quantile(0.75)) & (user_activity <= user_activity.quantile(0.95))].index
        else:
            target_users = user_activity[user_activity > user_activity.quantile(0.95)].index
        filtered_df = filtered_df[filtered_df["user_id"].isin(target_users)]

    if filtered_df.empty:
        st.warning("No data after applying filters.")
        st.stop()

    # KPIs
    total_records = len(filtered_df)
    unique_users = filtered_df["user_id"].nunique()
    unique_symbols = filtered_df["symbol"].nunique()
    unique_countries = filtered_df["country"].nunique()
    avg_daily_activity = filtered_df.groupby("dates")["total_count"].sum().mean()
    overall_total_records = len(df)
    total_activity_sum = filtered_df["total_count"].sum()
    perc_of_total = (total_records / overall_total_records * 100) if overall_total_records > 0 else 0

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    for c, (label, val, note) in zip(
        [k1, k2, k3, k4, k5, k6],
        [
            ("Total Records", f"{total_records:,}", f"{perc_of_total:.1f}% of full"),
            ("Active Users", f"{unique_users:,}", ""),
            ("Symbols", f"{unique_symbols:,}", ""),
            ("Countries", f"{unique_countries:,}", ""),
            ("Daily Avg", f"{avg_daily_activity:.0f}", "activities"),
            ("AI Forecast", f"{(total_activity_sum / max(1, len(filtered_df['dates'].unique()))):.0f}", "next day (est)")
        ]
    ):
        c.markdown(f'''
        <div class="metric-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{val}</div>
            <div class="kpi-note">{note}</div>
        </div>''', unsafe_allow_html=True)

    # Build charts
    charts = create_animated_plotly_charts(filtered_df)

    # ---- Tabs for a Power BI–like feel ----
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        " Overview", " Deep Dive", " Segmentation", " Geography", " Diagnostics", " Data"
    ])

    # Overview
    with tab1:
        st.markdown('<div class="section-title">Time Series</div>', unsafe_allow_html=True)
        st.plotly_chart(charts["time_series"], use_container_width=True)
        
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="section-title">Short-term Forecast</div>', unsafe_allow_html=True)
            if "forecast" in charts:
                st.plotly_chart(charts["forecast"], use_container_width=True)
            else:
                st.info("Not enough data for forecast.")
        
        with c2:
            # OS donut
            st.markdown('<div class="section-title">OS Distribution</div>', unsafe_allow_html=True)
            os_totals = filtered_df.groupby("operating_system")["total_count"].sum().sort_values(ascending=False)
            fig_os = px.pie(values=os_totals.values, names=os_totals.index, hole=0.55)
            st.plotly_chart(fig_os, use_container_width=True)
        
        st.markdown('<div class="section-title">Calendar & Sentiment</div>', unsafe_allow_html=True)
        c3, c4 = st.columns(2)
        with c3:
            if "calendar" in charts:
                st.plotly_chart(charts["calendar"], use_container_width=True)
        with c4:
            if "sentiment" in charts:
                st.plotly_chart(charts["sentiment"], use_container_width=True)

    # Deep Dive
    with tab2:
        st.markdown('<div class="section-title">Top Symbols</div>', unsafe_allow_html=True)
        top_sym = (filtered_df.groupby("symbol")["total_count"]
                   .sum().sort_values(ascending=False).head(25)).reset_index()
        fig_top = px.bar(top_sym, x="symbol", y="total_count", title="Top Symbols by Activity")
        st.plotly_chart(fig_top, use_container_width=True)
        
        st.markdown('<div class="section-title">Anomalies (Z-score)</div>', unsafe_allow_html=True)
        daily = create_advanced_time_series(filtered_df)
        anom = detect_anomalies(daily)
        fig_anom = go.Figure()
        fig_anom.add_trace(go.Scatter(x=anom["dates"], y=anom["total_count"], mode="lines", name="Daily"))
        anom_pts = anom[anom["anomaly"] == "Anomaly"]
        if not anom_pts.empty:
            fig_anom.add_trace(go.Scatter(
                x=anom_pts["dates"], y=anom_pts["total_count"], mode="markers",
                name="Anomaly", marker=dict(size=10, symbol="diamond-open")
            ))
        fig_anom.update_layout(title="Anomaly Detection", margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig_anom, use_container_width=True)
        
        st.markdown('<div class="section-title">Correlation Heatmap</div>', unsafe_allow_html=True)
        corr = build_corr_matrix(filtered_df)
        fig_corr = px.imshow(corr, text_auto=True, aspect="auto", title="Feature Correlations")
        st.plotly_chart(fig_corr, use_container_width=True)

    # Segmentation
    with tab3:
        st.markdown('<div class="section-title">User Clusters</div>', unsafe_allow_html=True)
        if "clustering" in charts:
            st.plotly_chart(charts["clustering"], use_container_width=True)
        
        # Cluster profile table
        try:
            cluster_df = create_clustering_analysis(filtered_df).reset_index()
            prof = (cluster_df.groupby("cluster")
                    .agg(users=("user_id", "nunique"),
                         total_activity=("total_activity", "sum"),
                         avg_activity=("avg_activity", "mean"),
                         symbol_diversity=("symbol_diversity", "mean"),
                         active_days=("active_days", "mean"))
                    .reset_index())
            st.dataframe(prof, use_container_width=True)
        except Exception:
            st.info("Cluster profiles unavailable.")
        
        # PCA
        st.markdown('<div class="section-title">PCA Projection</div>', unsafe_allow_html=True)
        if "pca_3d" in charts:
            st.plotly_chart(charts["pca_3d"], use_container_width=True)
        else:
            st.info("PCA requires multiple users and numeric variance.")

    # Geography
    with tab4:
        st.markdown('<div class="section-title">🌍 Global Activity Heatmap</div>', unsafe_allow_html=True)
        ctry = country_agg(filtered_df)
        
        # Create stunning world map with multiple visual enhancements
        fig_map = px.choropleth(
            ctry, 
            locations="country", 
            locationmode="country names",
            color="activity", 
            title="",  # Remove title to make it cleaner
            hover_name="country",
            hover_data={"activity": ":,"},
            color_continuous_scale=[
                [0.0, "rgba(20, 20, 50, 0.8)"],      # Deep space blue for lowest
                [0.1, "rgba(30, 40, 80, 0.9)"],      # Dark blue
                [0.3, "rgba(50, 80, 150, 1.0)"],     # Medium blue
                [0.5, "rgba(80, 120, 200, 1.0)"],    # Bright blue
                [0.7, "rgba(120, 180, 255, 1.0)"],   # Cyan blue
                [0.85, "rgba(255, 200, 100, 1.0)"],  # Golden yellow
                [1.0, "rgba(255, 100, 50, 1.0)"]     # Fiery orange-red
            ],
            labels={"activity": "Activity Volume"}
        )
        
        # CHANGED: Map background to white
        fig_map.update_layout(
            geo=dict(
                showframe=False,
                showcoastlines=True,
                coastlinecolor="rgba(100, 200, 255, 0.4)",  # Glowing coastlines
                coastlinewidth=1.5,
                showland=True,
                landcolor="rgba(15, 15, 25, 0.95)",  # Dark land for contrast
                showocean=True,
                oceancolor="rgba(5, 5, 15, 1.0)",    # Deep ocean
                showlakes=True,
                lakecolor="rgba(10, 20, 40, 0.8)",   # Dark lakes
                projection_type='natural earth',       # More attractive projection
                bgcolor="rgba(0, 0, 0, 0.0)",        # Transparent background
                showsubunits=True,
                subunitcolor="rgba(255, 255, 255, 0.1)",
                showrivers=True,
                rivercolor="rgba(50, 100, 200, 0.3)",
            ),
            paper_bgcolor="#FFFFFF",  # CHANGED: White background
            plot_bgcolor="#FFFFFF",   # CHANGED: White background
            font=dict(
                family="Inter, sans-serif",
                size=14,
                color="rgba(0, 0, 0, 0.9)"  # CHANGED: Black text for white background
            ),
            margin=dict(l=0, r=0, t=20, b=0),
            height=600,  # Increased height for better visibility
            # Add subtle animations
            transition_duration=500,
        )
        
        # Enhanced colorbar with premium styling
        fig_map.update_coloraxes(
            colorbar=dict(
                thickness=20,
                len=0.8,
                x=1.01,
                y=0.5,
                bgcolor="rgba(20, 20, 40, 0.8)",
                bordercolor="rgba(100, 200, 255, 0.5)",
                borderwidth=2,
                tickfont=dict(
                    color="rgba(0, 0, 0, 0.8)",  # CHANGED: Dark text for white background
                    size=12
                ),
                title=dict(
                    text="Activity Intensity",
                    font=dict(
                        color="rgba(0, 0, 0, 0.9)",  # CHANGED: Dark text for white background
                        size=14
                    )
                ),
                # Add glow effect
                outlinecolor="rgba(100, 200, 255, 0.3)",
                outlinewidth=1,
            )
        )
        
        # Add hover effects and interactivity
        fig_map.update_traces(
            hovertemplate="<b>%{hovertext}</b><br>" +
                         "Activity Volume: %{z:,.0f}<br>" +
                         "<extra></extra>",
            hoverlabel=dict(
                bgcolor="rgba(20, 20, 50, 0.95)",
                bordercolor="rgba(100, 200, 255, 0.8)",
                font_size=13,
                font_family="Inter",
                font_color="white"
            )
        )
        
        st.plotly_chart(fig_map, use_container_width=True)
        
        # Add attractive statistics below the map
        col1, col2, col3, col4 = st.columns(4)
        
        total_countries = len(ctry)
        top_country = ctry.loc[ctry['activity'].idxmax(), 'country'] if not ctry.empty else "N/A"
        top_activity = ctry['activity'].max() if not ctry.empty else 0
        avg_activity = ctry['activity'].mean() if not ctry.empty else 0
        
        with col1:
            st.markdown(f'''
            <div class="metric-card floating-card">
                <div class="kpi-label"> Active Countries</div>
                <div class="kpi-value">{total_countries}</div>
                <div class="kpi-note">global presence</div>
            </div>''', unsafe_allow_html=True)
            
        with col2:
            st.markdown(f'''
            <div class="metric-card floating-card">
                <div class="kpi-label"> Top Performer</div>
                <div class="kpi-value">{top_country}</div>
                <div class="kpi-note">{top_activity:,.0f} activities</div>
            </div>''', unsafe_allow_html=True)
            
        with col3:
            st.markdown(f'''
            <div class="metric-card floating-card">
                <div class="kpi-label"> Average Activity</div>
                <div class="kpi-value">{avg_activity:,.0f}</div>
                <div class="kpi-note">per country</div>
            </div>''', unsafe_allow_html=True)
            
        with col4:
            # Calculate market concentration
            concentration = (top_activity / ctry['activity'].sum() * 100) if not ctry.empty else 0
            st.markdown(f'''
            <div class="metric-card floating-card">
                <div class="kpi-label"> Market Share</div>
                <div class="kpi-value">{concentration:.1f}%</div>
                <div class="kpi-note">top country</div>
            </div>''', unsafe_allow_html=True)

        # Country vs OS Treemap
        st.markdown('<div class="section-title">Country • OS Treemap</div>', unsafe_allow_html=True)
        treemap_df = (filtered_df.groupby(["country", "operating_system"])["total_count"]
                      .sum().reset_index())
        fig_tree = px.treemap(treemap_df, path=["country", "operating_system"], values="total_count",
                              title="Composition by Country and OS")
        st.plotly_chart(fig_tree, use_container_width=True)

    # Diagnostics / Insights
    with tab5:
        # Strategic insights
        most_active_day = filtered_df.groupby("dates")["total_count"].sum().idxmax()
        most_active_count = int(filtered_df.groupby("dates")["total_count"].sum().max())
        weekly_pattern = filtered_df.groupby(filtered_df["dates"].dt.day_name())["total_count"].mean()
        best_day = weekly_pattern.idxmax()
        
        growth_rate = 0.0
        if filtered_df["dates"].nunique() > 14:
            recent = filtered_df[filtered_df["dates"] >= filtered_df["dates"].max() - pd.Timedelta(days=7)]
            prev = filtered_df[(filtered_df["dates"] >= filtered_df["dates"].max() - pd.Timedelta(days=14)) &
                               (filtered_df["dates"] < filtered_df["dates"].max() - pd.Timedelta(days=7))]
            recent_avg = recent["total_count"].mean() if len(recent) > 0 else 0
            prev_avg = prev["total_count"].mean() if len(prev) > 0 else 0
            growth_rate = ((recent_avg - prev_avg) / prev_avg * 100) if prev_avg > 0 else 0.0
        
        st.markdown(
            f"""
            <div class="insight-box">
            <b>🤖 AI-Powered Strategic Insights</b><br>
            • Peak day: <b>{most_active_day.strftime('%Y-%m-%d')}</b> with <b>{most_active_count:,}</b> activities<br>
            • Best weekday: <b>{best_day}</b> (avg {weekly_pattern[best_day]:.1f} activities)<br>
            • Recent growth (wk-on-wk): <b>{growth_rate:+.1f}%</b>
            </div>
            """, unsafe_allow_html=True
        )
        
        # Volatility & seasonality quick view
        st.markdown('<div class="section-title">Volatility & Weekly Seasonality</div>', unsafe_allow_html=True)
        c5, c6 = st.columns(2)
        with c5:
            daily_stats = create_advanced_time_series(filtered_df)
            fig_vol = go.Figure()
            fig_vol.add_trace(go.Scatter(x=daily_stats["dates"], y=daily_stats["volatility"], mode="lines",
                                         name="7D Rolling Std"))
            fig_vol.update_layout(title="7D Rolling Volatility", margin=dict(l=10, r=10, t=40, b=10))
            st.plotly_chart(fig_vol, use_container_width=True)
        
        with c6:
            week_avg = (filtered_df
                        .groupby(filtered_df["dates"].dt.day_name())["total_count"]
                        .mean().reindex(["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]))
            fig_week = px.bar(week_avg, title="Average Activity by Weekday")
            st.plotly_chart(fig_week, use_container_width=True)

    # Data tab
    with tab6:
        st.markdown('<div class="section-title">Filtered Data Explorer</div>', unsafe_allow_html=True)
        st.dataframe(filtered_df.sort_values("dates", ascending=False), use_container_width=True, height=420)
        st.download_button("📥 Download filtered CSV",
                           data=filtered_df.to_csv(index=False),
                           file_name=f"filtered_{datetime.now().strftime('%Y%m%d')}.csv")

    # Footer
    st.markdown("---")
    st.caption("© Advanced Stock Analytics • Built with Streamlit + Plotly • Optimized with caching")

if __name__ == "__main__":
    main()
