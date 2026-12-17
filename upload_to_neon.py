
import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Load database credentials
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL belum ditemukan di file .env")

# Connect to Neon
engine = create_engine(DATABASE_URL)

# Read cleaned dataset
df = pd.read_csv("coffee_sales_clean.csv")

# Upload data to PostgreSQL
df.to_sql(
    name="coffee_sales",
    con=engine,
    if_exists="replace",
    index=False
)

print("Upload berhasil!")
print(f"Total rows uploaded: {len(df)}")

# Verify uploaded data
result = pd.read_sql(
    "SELECT COUNT(*) AS total_rows FROM coffee_sales",
    engine
)

print(result)

engine.dispose()
