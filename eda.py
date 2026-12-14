
import pandas as pd
from pathlib import Path

# Load cleaned dataset
file_path = Path(__file__).resolve().parent / "coffee_sales_clean.csv"
df = pd.read_csv(file_path)

df["transaction_date"] = pd.to_datetime(df["transaction_date"])

# Ekstraksi informasi tanggal dan waktu
df["month"] = df["transaction_date"].dt.to_period("M").astype(str)
df["day_name"] = df["transaction_date"].dt.day_name()
df["hour"] = pd.to_datetime(
    df["transaction_time"],
    format="%H:%M:%S"
).dt.hour

# =====================================
# 1. SALES OVERVIEW
# =====================================

total_revenue = df["revenue"].sum()
total_transactions = df["transaction_id"].nunique()
total_quantity = df["transaction_qty"].sum()
average_order_value = total_revenue / total_transactions

print("\n===== SALES OVERVIEW =====")
print(f"Total Revenue       : Rp {total_revenue:,.0f}")
print(f"Total Transactions  : {total_transactions:,}")
print(f"Total Quantity Sold : {total_quantity:,}")
print(f"Average Order Value : Rp {average_order_value:,.0f}")

# =====================================
# 2. MONTHLY REVENUE
# =====================================

monthly_sales = (
    df.groupby("month")["revenue"]
    .sum()
    .reset_index()
)

print("\n===== MONTHLY REVENUE =====")
print(monthly_sales.to_string(index=False))

# =====================================
# 3. SALES BY CATEGORY
# =====================================

category_sales = (
    df.groupby("product_category")
    .agg(
        revenue=("revenue", "sum"),
        quantity=("transaction_qty", "sum")
    )
    .sort_values("revenue", ascending=False)
)

print("\n===== SALES BY CATEGORY =====")
print(category_sales)

# =====================================
# 4. TOP 10 PRODUCTS
# =====================================

top_products = (
    df.groupby("product_type")
    .agg(
        revenue=("revenue", "sum"),
        quantity=("transaction_qty", "sum")
    )
    .sort_values("quantity", ascending=False)
    .head(10)
)

print("\n===== TOP 10 PRODUCTS =====")
print(top_products)

# =====================================
# 5. SALES BY STORE
# =====================================

store_sales = (
    df.groupby("store_location")["revenue"]
    .sum()
    .sort_values(ascending=False)
)

print("\n===== SALES BY STORE =====")
print(store_sales)

# =====================================
# 6. SALES BY HOUR
# =====================================

hourly_sales = (
    df.groupby("hour")
    .agg(
        transactions=("transaction_id", "nunique"),
        revenue=("revenue", "sum")
    )
)

print("\n===== SALES BY HOUR =====")
print(hourly_sales)

# =====================================
# 7. SALES BY DAY
# =====================================

daily_sales = (
    df.groupby("day_name")["revenue"]
    .sum()
    .sort_values(ascending=False)
)

print("\n===== SALES BY DAY =====")
print(daily_sales)

# =====================================
# 8. MONTH-OVER-MONTH GROWTH
# =====================================

monthly_sales["previous_revenue"] = (
    monthly_sales["revenue"].shift(1)
)

monthly_sales["growth_pct"] = (
    monthly_sales["revenue"]
    .div(monthly_sales["previous_revenue"])
    .sub(1)
    .mul(100)
)

print("\n===== MONTHLY GROWTH =====")
print(monthly_sales.to_string(index=False))

# Save EDA outputs
output_path = Path(__file__).resolve().parent

monthly_sales.to_csv(output_path / "monthly_sales.csv", index=False)
category_sales.to_csv(output_path / "category_sales.csv")
top_products.to_csv(output_path / "top_products.csv")
store_sales.to_csv(output_path / "store_sales.csv")
hourly_sales.to_csv(output_path / "hourly_sales.csv")
daily_sales.to_csv(output_path / "daily_sales.csv")

print("\nEDA selesai! Hasil analisis berhasil disimpan.")
