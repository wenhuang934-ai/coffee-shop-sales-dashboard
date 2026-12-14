import os
import pandas as pd
import streamlit as st
import plotly.express as px
from pathlib import Path
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# =========================================
# 1. PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="Coffee Shop | Sales Analytics",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent

# =========================================
# 2. COFFEE PREMIUM THEME
# =========================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

    .stApp {
        background-color: #F7F3EE;
        color: #49352A;
        font-family: 'DM Sans', sans-serif;
    }

    h1, h2, h3 {
        color: #49352A !important;
    }

    h1 {
        font-family: 'Playfair Display', serif !important;
    }

    [data-testid="stSidebar"] {
        background-color: #49352A;
    }

    [data-testid="stSidebar"] * {
        color: #F7F3EE !important;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E9DED2;
        padding: 20px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #795548;
    }

    [data-testid="stMetricValue"] {
        color: #49352A;
        font-weight: 700;
    }

    .main-header {
        font-family: 'Playfair Display', serif;
        font-size: 38px;
        font-weight: 700;
        color: #49352A;
        margin-bottom: 0px;
    }

    .sub-header {
        color: #8D7968;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .insight-card {
        background-color: #FFFFFF;
        border-left: 5px solid #A67C52;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 10px;
        color: #49352A;
    }

    .section-title {
        font-family: 'Playfair Display', serif;
        font-size: 22px;
        font-weight: 600;
        color: #49352A;
        margin-top: 12px;
        margin-bottom: 12px;
    }

    div[data-testid="stDownloadButton"] button {
        background-color: #6F4E37;
        color: white;
        border-radius: 8px;
        border: none;
    }

</style>
""", unsafe_allow_html=True)

# =========================================
# 3. LOAD DATA
# =========================================

# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


@st.cache_resource
def get_database_engine():
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL tidak ditemukan.")

    return create_engine(
        DATABASE_URL,
        pool_pre_ping=True
    )


@st.cache_data(ttl=300)
def load_data():
    engine = get_database_engine()

    query = """
        SELECT *
        FROM coffee_sales
    """

    with engine.connect() as connection:
        df = pd.read_sql(text(query), connection)

    # Convert date column
    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    df = df.dropna(subset=["transaction_date"])
    # Create hour column from transaction_time
    df["hour"] = pd.to_datetime(
    df["transaction_time"].astype(str),
    errors="coerce"
    ).dt.hour



    return df


# Load dataset from Neon
try:
    df = load_data()
except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()

# =========================================
# 4. SIDEBAR FILTERS
# =========================================

st.sidebar.markdown(
    "<h2 style='font-family:serif;'>☕ Coffee House</h2>",
    unsafe_allow_html=True
)

st.sidebar.caption("SALES ANALYTICS")

st.sidebar.markdown("---")

min_date = pd.to_datetime(df["transaction_date"]).min().date()
max_date = pd.to_datetime(df["transaction_date"]).max().date()

selected_dates = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

stores = sorted(df["store_location"].dropna().unique())

selected_stores = st.sidebar.multiselect(
    "Store Location",
    stores,
    default=stores
)

categories = sorted(
    df["product_category"].dropna().unique()
)

selected_categories = st.sidebar.multiselect(
    "Product Category",
    categories,
    default=categories
)

st.sidebar.markdown("---")
st.sidebar.caption("Coffee Shop Sales Dashboard")
st.sidebar.caption("Portfolio Project | 2025")

if len(selected_dates) != 2:
    st.warning("Please select both start and end dates.")
    st.stop()

start_date, end_date = selected_dates

# =========================================
# 5. FILTER DATA
# =========================================


filtered_df = df[
    (df["transaction_date"].dt.date >= start_date) &
    (df["transaction_date"].dt.date <= end_date)
].copy()


# =========================================
# 6. DASHBOARD HEADER
# =========================================

st.markdown(
    '<div class="main-header">Coffee Shop Analytics</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-header">'
    'Sales Performance Overview | Business Intelligence Dashboard'
    '</div>',
    unsafe_allow_html=True
)

if filtered_df.empty:
    st.warning("No sales data found for the selected filters.")
    st.stop()

# =========================================
# 7. KPI CALCULATIONS
# =========================================

total_revenue = filtered_df["revenue"].sum()

total_transactions = filtered_df[
    "transaction_id"
].nunique()

total_quantity = filtered_df[
    "transaction_qty"
].sum()

average_order_value = (
    total_revenue / total_transactions
    if total_transactions > 0 else 0
)

# =========================================
# 8. KPI CARDS
# =========================================


st.markdown(
    '<div class="section-title">Sales Overview</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

revenue_display = (
    f"RP{total_revenue / 1_000_000:.2f}M"
    if total_revenue >= 1_000_000
    else f"RP{total_revenue / 1_000:.1f}K"
    if total_revenue >= 1_000
    else f"Rp{total_revenue:,.2f}"
)

col1.metric(
    "Total Revenue",
    revenue_display
)

col2.metric(
    "Total Transactions",
    f"{total_transactions:,}"
)

col3.metric(
    "Quantity Sold",
    f"{total_quantity:,}"
)

col4.metric(
    "Average Order Value",
    f"Rp {average_order_value:,.0f}"
)

st.markdown("---")
# =========================================
# 9. MONTHLY REVENUE TREND
# =========================================

st.markdown(
    '<div class="section-title">Revenue Performance</div>',
    unsafe_allow_html=True
)

monthly = (
    filtered_df
    .assign(
        month=filtered_df["transaction_date"].dt.to_period("M")
    )
    .groupby("month")["revenue"]
    .sum()
    .reset_index()
)

monthly["month"] = monthly["month"].astype(str)

fig_monthly = px.line(
    monthly,
    x="month",
    y="revenue",
    markers=True,
    labels={
        "month": "Month",
        "revenue": "Revenue (IDR)"
    }
)

fig_monthly.update_traces(
    line_color="#795548",
    line_width=3,
    marker_color="#A67C52"
)

fig_monthly.update_layout(
    plot_bgcolor="#FFFFFF",
    paper_bgcolor="#FFFFFF",
    font_color="#49352A",
    margin=dict(l=20, r=20, t=30, b=20),
    hovermode="x unified"
)

st.plotly_chart(
    fig_monthly,
    use_container_width=True
)

# =========================================
# 10. CATEGORY & PRODUCT ANALYSIS
# =========================================

col1, col2 = st.columns(2)

with col1:

    st.markdown(
        '<div class="section-title">Revenue by Category</div>',
        unsafe_allow_html=True
    )

    category = (
        filtered_df.groupby("product_category")["revenue"]
        .sum()
        .reset_index()
        .sort_values("revenue", ascending=False)
    )

    fig_category = px.pie(
        category,
        names="product_category",
        values="revenue",
        hole=0.55
    )

    fig_category.update_layout(
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font_color="#49352A",
        margin=dict(l=15, r=15, t=20, b=20)
    )

    st.plotly_chart(
        fig_category,
        use_container_width=True
    )

with col2:

    st.markdown(
        '<div class="section-title">Top 10 Best Selling Products</div>',
        unsafe_allow_html=True
    )

    products = (
        filtered_df.groupby("product_type")["transaction_qty"]
        .sum()
        .reset_index()
        .sort_values("transaction_qty", ascending=False)
        .head(10)
    )

    fig_products = px.bar(
        products,
        x="transaction_qty",
        y="product_type",
        orientation="h",
        labels={
            "transaction_qty": "Quantity Sold",
            "product_type": "Product"
        }
    )

    fig_products.update_traces(
        marker_color="#A67C52"
    )

    fig_products.update_layout(
        yaxis={"categoryorder": "total ascending"},
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font_color="#49352A",
        margin=dict(l=15, r=15, t=20, b=20)
    )

    st.plotly_chart(
        fig_products,
        use_container_width=True
    )

# =========================================
# 11. STORE PERFORMANCE
# =========================================

st.markdown(
    '<div class="section-title">Store Performance</div>',
    unsafe_allow_html=True
)

store = (
    filtered_df.groupby("store_location")["revenue"]
    .sum()
    .reset_index()
    .sort_values("revenue", ascending=False)
)

fig_store = px.bar(
    store,
    x="store_location",
    y="revenue",
    text_auto=".2s",
    labels={
        "store_location": "Store",
        "revenue": "Revenue (IDR)"
    }
)

fig_store.update_traces(
    marker_color="#6F4E37"
)

fig_store.update_layout(
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    font_color="#49352A"
)

st.plotly_chart(
    fig_store,
    use_container_width=True
)

# =========================================
# 12. HOURLY SALES ANALYSIS
# =========================================

col1, col2 = st.columns(2)

with col1:

    st.markdown(
        '<div class="section-title">Peak Hours</div>',
        unsafe_allow_html=True
    )

    hourly = (
        filtered_df.groupby("hour")
        .agg(
            transactions=("transaction_id", "nunique")
        )
        .reset_index()
    )

    fig_hourly = px.bar(
        hourly,
        x="hour",
        y="transactions",
        labels={
            "hour": "Hour of Day",
            "transactions": "Transactions"
        }
    )

    fig_hourly.update_traces(
        marker_color="#A67C52"
    )

    fig_hourly.update_layout(
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font_color="#49352A"
    )

    st.plotly_chart(
        fig_hourly,
        use_container_width=True
    )

with col2:

    st.markdown(
        '<div class="section-title">Revenue by Day</div>',
        unsafe_allow_html=True
    )

    day_order = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    daily = (
        filtered_df.assign(
            day=filtered_df["transaction_date"].dt.day_name()
        )
        .groupby("day")["revenue"]
        .sum()
        .reindex(day_order)
        .reset_index()
    )

    daily.columns = ["day", "revenue"]

    fig_daily = px.bar(
        daily,
        x="day",
        y="revenue",
        labels={
            "day": "Day",
            "revenue": "Revenue (IDR)"
        }
    )

    fig_daily.update_traces(
        marker_color="#795548"
    )

    fig_daily.update_layout(
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font_color="#49352A"
    )

    st.plotly_chart(
        fig_daily,
        use_container_width=True
    )

# =========================================
# 13. BUSINESS INSIGHTS
# =========================================

st.markdown("---")

st.markdown(
    '<div class="section-title">Business Insights</div>',
    unsafe_allow_html=True
)

best_category = category.iloc[0]
best_product = products.iloc[0]
best_store = store.iloc[0]
peak_hour = hourly.loc[
    hourly["transactions"].idxmax()
]

st.markdown(
    f"""
    <div class="insight-card">
        <b>Category Performance</b><br>
        {best_category['product_category']} generates
        the highest revenue with
        Rp {best_category['revenue']:,.0f}.
    </div>

    <div class="insight-card">
        <b>Best Selling Product</b><br>
        {best_product['product_type']} leads product sales
        with {int(best_product['transaction_qty']):,} units sold.
    </div>

    <div class="insight-card">
        <b>Store Performance</b><br>
        {best_store['store_location']} is the top-performing
        store with revenue of Rp {best_store['revenue']:,.0f}.
    </div>

    <div class="insight-card">
        <b>Peak Transaction Hour</b><br>
        The busiest transaction hour is
        {int(peak_hour['hour']):02d}:00 with
        {int(peak_hour['transactions']):,} transactions.
    </div>
    """,
    unsafe_allow_html=True
)



# =========================================
# 14. TRANSACTION DETAILS
# =========================================

with st.expander("View Transaction Details"):

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    csv = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Sales Data",
        data=csv,
        file_name="coffee_shop_sales.csv",
        mime="text/csv"
    )

# =========================================
# 15. FOOTER
# =========================================

st.markdown("---")

st.caption(
    "Coffee Shop Sales Analytics | "
    "Python • Pandas • Plotly • Streamlit | "
    "Portfolio Project"
)
