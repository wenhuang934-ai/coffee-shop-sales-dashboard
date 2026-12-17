
import pandas as pd
import numpy as np

np.random.seed(42)

n = 3000

products = {
    "Coffee": {
        "Espresso": 18000,
        "Americano": 22000,
        "Cappuccino": 28000,
        "Cafe Latte": 30000,
        "Caramel Macchiato": 35000,
        "Mocha": 32000
    },
    "Tea": {
        "Green Tea": 22000,
        "Lemon Tea": 20000,
        "Thai Tea": 25000
    },
    "Non-Coffee": {
        "Chocolate": 28000,
        "Matcha Latte": 32000,
        "Red Velvet": 30000
    },
    "Food": {
        "Croissant": 25000,
        "Sandwich": 35000,
        "Donut": 15000
    }
}

stores = ["Jakarta", "Bandung", "Surabaya"]

rows = []

for i in range(n):

    category = np.random.choice(list(products.keys()))

    product = np.random.choice(
        list(products[category].keys())
    )

    price = products[category][product]

    quantity = np.random.randint(1, 5)

    date = pd.Timestamp(
        np.random.choice(
            pd.date_range("2025-01-01", "2025-12-31")
        )
    )

    hour = np.random.choice(
        range(8, 23),
        p=[0.04, 0.05, 0.08, 0.10, 0.10,
           0.08, 0.07, 0.06, 0.05, 0.06,
           0.08, 0.08, 0.07, 0.05, 0.03]
    )

    discount = np.random.choice(
        [0, 0.05, 0.10],
        p=[0.7, 0.2, 0.1]
    )

    rows.append({
        "transaction_id": f"TRX-{i+1:05d}",
        "transaction_date": date,
        "transaction_time": f"{hour:02d}:{np.random.randint(0,60):02d}:00",
        "store_location": np.random.choice(stores),
        "product_category": category,
        "product_type": product,
        "transaction_qty": quantity,
        "unit_price": price,
        "discount": discount
    })

df = pd.DataFrame(rows)

df["revenue"] = (
    df["transaction_qty"] *
    df["unit_price"] *
    (1 - df["discount"])
)

df.to_csv("coffee_sales.csv", index=False)

print("Dataset berhasil dibuat!")
print(df.head())
print("Jumlah transaksi:", len(df))
