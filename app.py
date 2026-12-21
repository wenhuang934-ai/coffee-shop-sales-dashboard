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
# 2. DATABASE CONFIGURATION
# =========================================

load_dotenv()

DATABASE_URL = (
    st.secrets.get("DATABASE_URL")
    or os.getenv("DATABASE_URL")
)

ADMIN_DATABASE_URL = (
    st.secrets.get("ADMIN_DATABASE_URL", "")
    or os.getenv("ADMIN_DATABASE_URL", "")
)

ADMIN_EMAILS = [
    email.lower().strip()
    for email in st.secrets.get("ADMIN_EMAILS", [])
]


# =========================================
# 2. GOOGLE AUTHENTICATION
# =========================================

if not st.user.is_logged_in:

    st.title("☕ Coffee Shop Dashboard")
    st.subheader("Welcome!")

    st.write("Please sign in with your Google account.")

    if st.button("Sign in with Google", use_container_width=True):
        st.login("google")

    st.stop()

# =========================================
# 3. USER SESSION
# =========================================

user_name = st.user.name
user_email = st.user.email
is_admin = user_email.lower().strip() in ADMIN_EMAILS

st.sidebar.markdown(f"Welcome, **{user_name}**")
st.sidebar.caption(user_email)

# Navigation
if is_admin:
    menu = st.sidebar.radio(
        "Navigation",
        ["Dashboard", "Admin Panel"]
    )
else:
    menu = "Dashboard"

# Logout
if st.sidebar.button("Logout"):
    st.logout()

# =========================
# THEME SWITCHER
# =========================


dark_mode = st.toggle(
    "🌙 Dark Mode",
    value=False
)

if dark_mode:
    bg_color = "#1E1B18"
    card_color = "#302820"
    text_color = "#F5EDE3"
    secondary_color = "#C8B8A6"
    grid_color = "#514338"
    accent_color = "#C49A6C"
    sidebar_color = "#302820"
    button_text_color = "#1E1B18"

else:
    bg_color = "#F7F3EE"
    card_color = "#FFFFFF"
    text_color = "#49352A"
    secondary_color = "#8D7968"
    grid_color = "#E9DED2"
    accent_color = "#A67C52"
    sidebar_color = "#49352A"
    button_text_color = "#FFFFFF"

# =========================================
# 2. COFFEE PREMIUM THEME
# =========================================

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

    /* MAIN APP */
    .stApp {{
        background-color: {bg_color};
        color: {text_color};
        font-family: 'DM Sans', sans-serif;
    }}

    /* HEADINGS */
    h1, h2, h3 {{
        color: {text_color} !important;
    }}

    h1 {{
        font-family: 'Playfair Display', serif !important;
    }}

    /* SIDEBAR */
    [data-testid="stSidebar"] {{
        background-color: {sidebar_color};
    }}

    [data-testid="stSidebar"] * {{
        color: #F7F3EE !important;
    }}

    /* STREAMLIT METRIC */
    [data-testid="stMetric"] {{
        background-color: {card_color};
        border: 1px solid {grid_color};
        padding: 20px;
        border-radius: 12px;
    }}

    [data-testid="stMetricLabel"] {{
        color: {secondary_color};
    }}

    [data-testid="stMetricValue"] {{
        color: {text_color};
        font-weight: 700;
    }}

    /* MAIN HEADER */
    .main-header {{
        font-family: 'Playfair Display', serif;
        font-size: 38px;
        font-weight: 700;
        color: {text_color};
        margin-bottom: 0px;
    }}

    .sub-header {{
        color: {secondary_color};
        font-size: 14px;
        margin-bottom: 25px;
    }}

    /* INSIGHT CARD */
    .insight-card {{
        background-color: {card_color};
        border-left: 5px solid {accent_color};
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 10px;
        color: {text_color};
    }}

    /* SECTION TITLE */
    .section-title {{
        font-family: 'Playfair Display', serif;
        font-size: 22px;
        font-weight: 600;
        color: {text_color};
        margin-top: 12px;
        margin-bottom: 12px;
    }}

    /* KPI CARD */
    .kpi-card {{
        background-color: {card_color};
        border: 1px solid {grid_color};
        border-radius: 12px;
        padding: 20px;
    }}

    .kpi-label {{
        color: {secondary_color};
    }}

    .kpi-value {{
        color: {text_color};
    }}

    /* DOWNLOAD BUTTON */
    div[data-testid="stDownloadButton"] button {{
        background-color: {accent_color};
        color: {button_text_color};
        border-radius: 8px;
        border: none;
    }}

    div[data-testid="stDownloadButton"] button:hover {{
        background-color: {text_color};
        color: {bg_color};
    }}

</style>
""", unsafe_allow_html=True)

# =========================================
# 3. LOAD DATA
# =========================================


@st.cache_resource
def get_database_engine():
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL tidak ditemukan.")

    return create_engine(
        DATABASE_URL,
        pool_pre_ping=True
    )


@st.cache_resource
def get_admin_database_engine(database_url):
    if not database_url:
        raise ValueError("ADMIN_DATABASE_URL tidak ditemukan.")

    return create_engine(
        database_url,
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


@st.dialog("➕ Add New Transaction", width="large")
def add_transaction_dialog(admin_engine):

    st.caption("Enter new coffee shop transaction details.")

    with admin_engine.connect() as connection:

        store_options = pd.read_sql(
            text("""
                SELECT DISTINCT store_location
                FROM coffee_sales
                WHERE store_location IS NOT NULL
                ORDER BY store_location
            """),
            connection
        )["store_location"].tolist()

        category_options = pd.read_sql(
            text("""
                SELECT DISTINCT product_category
                FROM coffee_sales
                WHERE product_category IS NOT NULL
                ORDER BY product_category
            """),
            connection
        )["product_category"].tolist()

    with st.form("add_transaction_popup"):

        transaction_id = st.text_input("Transaction ID")

        col1, col2 = st.columns(2)

        with col1:
            transaction_date = st.date_input("Transaction Date")
            store_location = st.selectbox(
                "Store Location", store_options
            )
            transaction_qty = st.number_input(
                "Quantity", min_value=1, step=1
            )

        with col2:
            transaction_time = st.time_input("Transaction Time")
            product_category = st.selectbox(
                "Product Category", category_options
            )
            unit_price = st.number_input(
                "Unit Price", min_value=0, step=1000
            )

        # Product type based on selected category
        with admin_engine.connect() as connection:
            product_options = pd.read_sql(
                text("""
                    SELECT DISTINCT product_type
                    FROM coffee_sales
                    WHERE product_category = :category
                    AND product_type IS NOT NULL
                    ORDER BY product_type
                """),
                connection,
                params={"category": product_category}
            )["product_type"].tolist()

        product_type = st.selectbox(
            "Product Type", product_options
        )

        discount = st.number_input(
            "Discount (%)",
            min_value=0.0,
            max_value=100.0,
            value=0.0,
            step=1.0
        )

        calculated_revenue = (
            transaction_qty
            * unit_price
            * (1 - discount / 100)
        )

        st.metric(
            "Calculated Revenue",
            f"Rp {calculated_revenue:,.2f}"
        )

        submitted = st.form_submit_button(
            "Save Transaction",
            use_container_width=True
        )

        if submitted:

            if not transaction_id.strip():
                st.error("Transaction ID wajib diisi.")

            else:
                try:
                    with admin_engine.begin() as connection:

                        duplicate = connection.execute(
                            text("""
                                SELECT EXISTS (
                                    SELECT 1
                                    FROM coffee_sales
                                    WHERE transaction_id = :transaction_id
                                )
                            """),
                            {
                                "transaction_id": transaction_id.strip()
                            }
                        ).scalar()

                        if duplicate:
                            st.error("Transaction ID sudah digunakan.")

                        else:
                            connection.execute(
                                text("""
                                    INSERT INTO coffee_sales (
                                        transaction_id,
                                        transaction_date,
                                        transaction_time,
                                        store_location,
                                        product_category,
                                        product_type,
                                        transaction_qty,
                                        unit_price,
                                        discount,
                                        revenue
                                    )
                                    VALUES (
                                        :transaction_id,
                                        :transaction_date,
                                        :transaction_time,
                                        :store_location,
                                        :product_category,
                                        :product_type,
                                        :transaction_qty,
                                        :unit_price,
                                        :discount,
                                        :revenue
                                    )
                                """),
                                {
                                    "transaction_id": transaction_id.strip(),
                                    "transaction_date": transaction_date.isoformat(),
                                    "transaction_time": transaction_time.strftime("%H:%M:%S"),
                                    "store_location": store_location,
                                    "product_category": product_category,
                                    "product_type": product_type,
                                    "transaction_qty": transaction_qty,
                                    "unit_price": unit_price,
                                    "discount": discount,
                                    "revenue": calculated_revenue
                                }
                            )

                    st.success("Transaction successfully added!")
                    load_data.clear()
                    st.rerun()

                except Exception as e:
                    st.error(f"Failed to add transaction: {e}")



# =========================================
# ADMIN PANEL
# =========================================

if is_admin and menu == "Admin Panel":

    st.title("⚙️ Admin Panel")
    st.caption("Coffee Shop Data Management")

    st.markdown("---")

    # DATABASE CONNECTION
    st.subheader("Database Connection")

    try:
        admin_engine = get_admin_database_engine(
            ADMIN_DATABASE_URL
        )

        with admin_engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        st.success("Admin database connection successful.")

    except Exception as e:
        st.error(f"Admin database connection failed: {e}")
        st.stop()

    # ADD TRANSACTION POPUP
    if st.button("➕ Add New Transaction", type="primary"):
        add_transaction_dialog(admin_engine)

    st.markdown("---")

    # DATABASE OVERVIEW
    st.subheader("Database Overview")

    with admin_engine.connect() as connection:

        total_records = connection.execute(
            text("SELECT COUNT(*) FROM coffee_sales")
        ).scalar()

        df_admin = pd.read_sql(
            text("""
                SELECT *
                FROM coffee_sales
                ORDER BY transaction_date DESC
                LIMIT 100
            """),
            connection
        )

    col1, col2 = st.columns(2)

    col1.metric("Total Transactions", f"{total_records:,}")
    col2.metric("Displayed Records", f"{len(df_admin):,}")

    st.dataframe(
        df_admin,
        use_container_width=True
    )

    st.stop()

        # =========================================
        # ADD TRANSACTION
        # =========================================

        st.markdown("---")
        st.subheader("➕ Add New Transaction")

        # Load dropdown options from database
        with admin_engine.connect() as connection:

            store_options = pd.read_sql(
                text("""
                    SELECT DISTINCT store_location
                    FROM coffee_sales
                    WHERE store_location IS NOT NULL
                    ORDER BY store_location
                """),
                connection
            )["store_location"].tolist()

            category_options = pd.read_sql(
                text("""
                    SELECT DISTINCT product_category
                    FROM coffee_sales
                    WHERE product_category IS NOT NULL
                    ORDER BY product_category
                """),
                connection
            )["product_category"].tolist()

        # Category selection
        selected_category = st.selectbox(
            "Product Category",
            category_options,
            key="add_category"
        )

        # Product type options based on category
        with admin_engine.connect() as connection:

            product_options = pd.read_sql(
                text("""
                    SELECT DISTINCT product_type
                    FROM coffee_sales
                    WHERE product_category = :category
                    AND product_type IS NOT NULL
                    ORDER BY product_type
                """),
                connection,
                params={"category": selected_category}
            )["product_type"].tolist()

        with st.form("add_transaction_form"):

            transaction_id = st.text_input(
                "Transaction ID",
                placeholder="Example: TRX-3001"
            )

            col1, col2 = st.columns(2)

            with col1:
                transaction_date = st.date_input(
                    "Transaction Date"
                )

                store_location = st.selectbox(
                    "Store Location",
                    store_options
                )

                transaction_qty = st.number_input(
                    "Transaction Quantity",
                    min_value=1,
                    step=1
                )

            with col2:
                transaction_time = st.time_input(
                    "Transaction Time"
                )

                product_type = st.selectbox(
                    "Product Type",
                    product_options
                )

                unit_price = st.number_input(
                    "Unit Price",
                    min_value=0,
                    step=1000
                )

            discount = st.number_input(
                "Discount (%)",
                min_value=0.0,
                max_value=100.0,
                value=0.0,
                step=1.0
            )

            # Calculate revenue
            calculated_revenue = (
                transaction_qty
                * unit_price
                * (1 - discount / 100)
            )

            st.metric(
                "Calculated Revenue",
                f"Rp {calculated_revenue:,.2f}"
            )

            submitted = st.form_submit_button(
                "Save Transaction",
                use_container_width=True
            )

            if submitted:

                if not transaction_id.strip():
                    st.error("Transaction ID wajib diisi.")

                else:

                    try:
                        with admin_engine.begin() as connection:

                            duplicate = connection.execute(
                                text("""
                                    SELECT EXISTS (
                                        SELECT 1
                                        FROM coffee_sales
                                        WHERE transaction_id = :transaction_id
                                    )
                                """),
                                {
                                    "transaction_id": transaction_id.strip()
                                }
                            ).scalar()

                            if duplicate:
                                st.error(
                                    "Transaction ID sudah digunakan."
                                )

                            else:

                                connection.execute(
                                    text("""
                                        INSERT INTO coffee_sales (
                                            transaction_id,
                                            transaction_date,
                                            transaction_time,
                                            store_location,
                                            product_category,
                                            product_type,
                                            transaction_qty,
                                            unit_price,
                                            discount,
                                            revenue
                                        )
                                        VALUES (
                                            :transaction_id,
                                            :transaction_date,
                                            :transaction_time,
                                            :store_location,
                                            :product_category,
                                            :product_type,
                                            :transaction_qty,
                                            :unit_price,
                                            :discount,
                                            :revenue
                                        )
                                    """),
                                    {
                                        "transaction_id": transaction_id.strip(),
                                        "transaction_date": transaction_date.isoformat(),
                                        "transaction_time": transaction_time.strftime("%H:%M:%S"),
                                        "store_location": store_location,
                                        "product_category": selected_category,
                                        "product_type": product_type,
                                        "transaction_qty": transaction_qty,
                                        "unit_price": unit_price,
                                        "discount": discount,
                                        "revenue": calculated_revenue
                                    }
                                )

                                st.success(
                                    "Transaction successfully added!"
                                )

                                load_data.clear()
                                st.rerun()

                    except Exception as e:
                        st.error(
                            f"Failed to add transaction: {e}"
                        )

# =========================================
# ADD TRANSACTION POPUP
# =========================================
if st.button("➕ Add New Transaction", type="primary"):
    add_transaction_dialog(admin_engine)

        # DATABASE SUMMARY
        st.markdown("---")
        st.subheader("Database Overview")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Total Transactions",
                f"{total_records:,}"
            )

        with col2:
            st.metric(
                "Displayed Records",
                f"{len(df_admin):,}"
            )

        # VIEW DATA
        st.markdown("---")
        st.subheader("Transaction Data")

        st.caption("Showing the latest 100 records.")

        st.dataframe(
            df_admin,
            use_container_width=True,
            height=450
        )

    except Exception as e:
        st.error(f"Admin database error: {e}")

    st.stop()


# =========================================
# LOAD DASHBOARD DATA
# =========================================

st.info("Loading dashboard data from Neon...")

try:
    df = load_data()
    st.success("Dashboard data loaded successfully.")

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

st.markdown("""
<style>
.revenue-tooltip {
    position: relative;
    display: inline-block;
    cursor: help;
}

.tooltip-text {
    visibility: hidden;
    opacity: 0;
    background-color: #262730;
    color: white;
    padding: 10px 14px;
    border-radius: 8px;
    position: absolute;
    z-index: 999;
    bottom: 120%;
    left: 0;
    white-space: nowrap;
    transition: opacity 0.2s;
}

.revenue-tooltip:hover .tooltip-text {
    visibility: visible;
    opacity: 1;
}

.revenue-value {
    font-size: 28px;
    font-weight: 600;
}
.kpi-card {
    background-color: #262730;
    padding: 20px;
    border-radius: 12px;
    min-height: 110px;
}

.kpi-label {
    font-size: 14px;
    color: #B0B0B0;
    margin-bottom: 12px;
}

.kpi-value {
    font-size: 28px;
    font-weight: 600;
    color: white;
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="section-title">Sales Overview</div>',
    unsafe_allow_html=True
)


col1, col2, col3, col4 = st.columns(4)

revenue_display = (
    f"Rp {total_revenue / 1_000_000:.2f}M"
    if total_revenue >= 1_000_000
    else f"Rp {total_revenue / 1_000:.1f}K"
    if total_revenue >= 1_000
    else f"Rp {total_revenue:,.2f}"
)

with col1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Total Revenue</div>
        <div class="revenue-tooltip">
            <span class="kpi-value">{revenue_display}</span>
            <span class="tooltip-text">
                Exact Revenue: Rp {total_revenue:,.0f}
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Total Transactions</div>
        <div class="kpi-value">{total_transactions:,}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Quantity Sold</div>
        <div class="kpi-value">{total_quantity:,}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Average Order Value</div>
        <div class="kpi-value">Rp {average_order_value:,.0f}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")# =========================================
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
    line_color=accent_color,
    line_width=3,
    marker_color=accent_color,
    marker_size=8,
    hovertemplate=(
        "Month: %{x}<br>"
        "Revenue: Rp %{y:,.0f}"
        "<extra></extra>"
    )
)

fig_monthly.update_layout(
    plot_bgcolor=card_color,
    paper_bgcolor=card_color,

    font=dict(
        color=text_color,
        family="DM Sans"
    ),

    margin=dict(l=20, r=20, t=30, b=20),

    hovermode="x unified",

    xaxis=dict(
        title=dict(
            text="Month",
            font=dict(color=text_color)
        ),
        tickfont=dict(color=text_color),
        showline=True,
        linecolor=secondary_color,
        showgrid=False,
        zeroline=False
    ),

    yaxis=dict(
        title=dict(
            text="Revenue (IDR)",
            font=dict(color=text_color)
        ),
        tickfont=dict(color=text_color),
        showline=True,
        linecolor=secondary_color,
        gridcolor=grid_color,
        zerolinecolor=grid_color
    ),

    hoverlabel=dict(
        bgcolor=card_color,
        font=dict(color=text_color),
        bordercolor=secondary_color
    )
)

st.plotly_chart(
    fig_monthly,
    use_container_width=True
)
# =========================================
# 10. CATEGORY & PRODUCT ANALYSIS
# =========================================

col1, col2 = st.columns(2)

# =========================================
# REVENUE BY CATEGORY
# =========================================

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

    fig_category.update_traces(
        textposition="inside",
        textinfo="percent",
        marker=dict(
            line=dict(
                color=card_color,
                width=2
            )
        ),
        hovertemplate=(
            "Category: %{label}<br>"
            "Revenue: Rp %{value:,.0f}<br>"
            "Share: %{percent}"
            "<extra></extra>"
        )
    )

    fig_category.update_layout(
        paper_bgcolor=card_color,
        plot_bgcolor=card_color,

        font=dict(
            color=text_color,
            family="DM Sans"
        ),

        margin=dict(l=15, r=15, t=20, b=20),

        legend=dict(
            font=dict(
                color=text_color,
                size=13
            ),
            title=dict(
                text="Category",
                font=dict(color=text_color)
            )
        ),

        hoverlabel=dict(
            bgcolor=card_color,
            font=dict(color=text_color),
            bordercolor=secondary_color
        )
    )

    st.plotly_chart(
        fig_category,
        use_container_width=True
    )


# =========================================
# TOP 10 BEST SELLING PRODUCTS
# =========================================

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
        marker_color=accent_color,
        hovertemplate=(
            "Product: %{y}<br>"
            "Quantity Sold: %{x:,.0f}"
            "<extra></extra>"
        )
    )

    fig_products.update_layout(
        yaxis=dict(
            categoryorder="total ascending",
            title=dict(
                text="Product",
                font=dict(color=text_color)
            ),
            tickfont=dict(color=text_color),
            showline=True,
            linecolor=secondary_color,
            showgrid=False
        ),

        xaxis=dict(
            title=dict(
                text="Quantity Sold",
                font=dict(color=text_color)
            ),
            tickfont=dict(color=text_color),
            showline=True,
            linecolor=secondary_color,
            gridcolor=grid_color,
            zerolinecolor=grid_color
        ),

        paper_bgcolor=card_color,
        plot_bgcolor=card_color,

        font=dict(
            color=text_color,
            family="DM Sans"
        ),

        margin=dict(l=15, r=15, t=20, b=20),

        showlegend=False,

        hoverlabel=dict(
            bgcolor=card_color,
            font=dict(color=text_color),
            bordercolor=secondary_color
        )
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
    marker_color=accent_color,
    textposition="outside",
    textfont=dict(color=text_color)
)

# DYNAMIC THEME
fig_store.update_layout(
    paper_bgcolor=card_color,
    plot_bgcolor=card_color,
    font=dict(color=text_color, family="DM Sans"),
    margin=dict(l=15, r=15, t=20, b=20),

    xaxis=dict(
        title=dict(text="Store", font=dict(color=text_color)),
        tickfont=dict(color=text_color),
        showline=True,
        linecolor=secondary_color,
        showgrid=False,
        zeroline=False
    ),

    yaxis=dict(
        title=dict(text="Revenue (IDR)", font=dict(color=text_color)),
        tickfont=dict(color=text_color),
        showline=True,
        linecolor=secondary_color,
        gridcolor=grid_color,
        zerolinecolor=grid_color
    ),

    showlegend=False
)

st.plotly_chart(
    fig_store,
    use_container_width=True
)
# =========================================
# 12. HOURLY SALES ANALYSIS
# =========================================

col1, col2 = st.columns(2)

# =========================================
# PEAK HOURS
# =========================================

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
        marker_color=accent_color,
        hovertemplate=(
            "Hour: %{x}:00<br>"
            "Transactions: %{y:,.0f}"
            "<extra></extra>"
        )
    )

    fig_hourly.update_layout(
        paper_bgcolor=card_color,
        plot_bgcolor=card_color,

        font=dict(
            color=text_color,
            family="DM Sans"
        ),

        margin=dict(l=15, r=15, t=20, b=20),

        xaxis=dict(
            title=dict(
                text="Hour of Day",
                font=dict(color=text_color)
            ),
            tickfont=dict(color=text_color),
            showline=True,
            linecolor=secondary_color,
            showgrid=False,
            zeroline=False
        ),

        yaxis=dict(
            title=dict(
                text="Transactions",
                font=dict(color=text_color)
            ),
            tickfont=dict(color=text_color),
            showline=True,
            linecolor=secondary_color,
            gridcolor=grid_color,
            zerolinecolor=grid_color
        ),

        showlegend=False,

        hoverlabel=dict(
            bgcolor=card_color,
            font=dict(color=text_color),
            bordercolor=secondary_color
        )
    )

    st.plotly_chart(
        fig_hourly,
        use_container_width=True
    )


# =========================================
# REVENUE BY DAY
# =========================================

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
        marker_color=accent_color,
        hovertemplate=(
            "Day: %{x}<br>"
            "Revenue: Rp %{y:,.0f}"
            "<extra></extra>"
        )
    )

    fig_daily.update_layout(
        paper_bgcolor=card_color,
        plot_bgcolor=card_color,

        font=dict(
            color=text_color,
            family="DM Sans"
        ),

        margin=dict(l=15, r=15, t=20, b=20),

        xaxis=dict(
            title=dict(
                text="Day",
                font=dict(color=text_color)
            ),
            tickfont=dict(color=text_color),
            showline=True,
            linecolor=secondary_color,
            showgrid=False,
            zeroline=False
        ),

        yaxis=dict(
            title=dict(
                text="Revenue (IDR)",
                font=dict(color=text_color)
            ),
            tickfont=dict(color=text_color),
            showline=True,
            linecolor=secondary_color,
            gridcolor=grid_color,
            zerolinecolor=grid_color
        ),

        showlegend=False,

        hoverlabel=dict(
            bgcolor=card_color,
            font=dict(color=text_color),
            bordercolor=secondary_color
        )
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
