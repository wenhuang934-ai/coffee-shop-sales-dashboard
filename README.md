# Coffee Shop Sales Dashboard

## Project Overview

This project presents an interactive Coffee Shop Sales Dashboard built with Python and Streamlit.

The dashboard provides an overview of sales performance across different product categories, store locations, and time periods. It helps users explore sales trends, identify top-performing products, and understand customer purchasing patterns.

**Note:** This project uses a simulated dataset created for portfolio and demonstration purposes. It does not represent actual business transactions.

## Business Objectives

- Monitor overall coffee shop sales performance.
- Analyze monthly revenue trends.
- Identify the best-performing product categories and products.
- Compare sales performance across store locations.
- Identify peak sales hours and daily sales patterns.
- Provide insights to support business decision-making.

## Dashboard Features

- Interactive date range filter.
- Store location filter.
- Product category filter.
- Total revenue KPI.
- Total transactions KPI.
- Quantity sold KPI.
- Average order value KPI.
- Monthly revenue trend.
- Revenue by product category.
- Top 10 best-selling products.
- Store performance comparison.
- Sales by hour and day.
- Transaction-level data exploration.

## Technology Stack

- Python
- Streamlit
- Pandas
- Plotly
- NumPy

## Dataset

The dataset contains 3,000 simulated sales transactions covering January to December 2025.

Key fields include:

- Transaction ID
- Transaction Date
- Transaction Time
- Store Location
- Product Category
- Product Type
- Transaction Quantity
- Unit Price
- Discount
- Revenue

Revenue is calculated after discounts. This project does not include cost or profit calculations.

## Project Structure

```text
coffee_shop_dashboard/
├── app.py
├── generate_data.py
├── analysis.py
├── eda.py
├── coffee_sales_clean.csv
├── requirements.txt
└── README.md
```

## How to Run Locally

1. Clone this repository.
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

3. Run the Streamlit application:

```bash
streamlit run app.py
```

## Project Purpose

This project demonstrates practical skills in data preparation, exploratory data analysis, data visualization, and interactive dashboard development using Python.

It is intended as a data analytics portfolio project.