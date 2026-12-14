
import pandas as pd
from pathlib import Path

# Membaca dataset
file_path = Path(__file__).resolve().parent / "coffee_sales.csv"

df = pd.read_csv(file_path)

# 1. Melihat informasi dataset
print("\n=== DATASET INFO ===")
print(df.info())

# 2. Melihat 5 data pertama
print("\n=== DATA SAMPLE ===")
print(df.head())

# 3. Memeriksa missing values
print("\n=== MISSING VALUES ===")
print(df.isnull().sum())

# 4. Memeriksa data duplikat
print("\n=== DUPLICATE DATA ===")
print("Jumlah duplikat:", df.duplicated().sum())

# 5. Memastikan tipe data
df["transaction_date"] = pd.to_datetime(
    df["transaction_date"],
    errors="coerce"
)

df["transaction_time"] = pd.to_datetime(
    df["transaction_time"],
    format="%H:%M:%S",
    errors="coerce"
).dt.time

# 6. Memeriksa nilai numerik
numeric_columns = [
    "transaction_qty",
    "unit_price",
    "discount",
    "revenue"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 7. Menghitung ulang revenue
df["revenue_check"] = (
    df["transaction_qty"] *
    df["unit_price"] *
    (1 - df["discount"])
)

# 8. Validasi revenue
df["revenue_difference"] = (
    df["revenue"] - df["revenue_check"]
).abs()

print("\n=== REVENUE VALIDATION ===")
print(
    "Jumlah revenue tidak sesuai:",
    (df["revenue_difference"] > 0.01).sum()
)

# 9. Memeriksa nilai tidak wajar
print("\n=== INVALID VALUES ===")
print("Quantity <= 0:", (df["transaction_qty"] <= 0).sum())
print("Unit price <= 0:", (df["unit_price"] <= 0).sum())
print("Discount di luar 0-1:", (
    (df["discount"] < 0) | (df["discount"] > 1)
).sum())

print("\n=== DESCRIPTIVE STATISTICS ===")
print(df[numeric_columns].describe())

# 10. Simpan data hasil cleaning
df.drop(
    columns=["revenue_check", "revenue_difference"],
    inplace=True
)

df.to_csv("coffee_sales_clean.csv", index=False)

print("\nData cleaning selesai!")