# CommerceLens

An end-to-end e-commerce analytics project that transforms 99,441 marketplace orders into a normalized PostgreSQL database, RFM customer segments, and an interactive four-page Power BI dashboard.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-K--Means-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-DAX%20%7C%20PBIP-F2C811?style=flat-square&logo=powerbi&logoColor=black)

## Project Overview

CommerceLens brings eight raw European e-commerce CSV exports into a single analytics workflow. It covers data cleaning, exploratory analysis, customer segmentation, SQL reporting, and executive dashboards.

The project answers four core business questions:

- How are revenue and order volume changing over time?
- How much of the business depends on one-time versus repeat buyers?
- Which customer segments generate the most revenue or risk churning?
- How do seller dispatch and delivery delays affect customer ratings?

## Key Metrics

| Metric | Value |
| --- | ---: |
| Total Orders | 99,441 |
| Non-Canceled Revenue | €15,865,616.52 |
| Average Order Value | €160.56 |
| Segmented Active Buyers | 95,560 |
| SQL Queries / BI Views | 10 / 4 |
| Power BI Pages / DAX Measures | 4 / 31 |
| Average Delivery Time | 12.53 days |
| Late Delivery Rate | 6.77% |

## Dataset

This project uses the Fecom Inc. E-Commerce Marketplace Orders Data (CRM) from [Kaggle](https://www.kaggle.com/datasets/cemeraan/fecom-inc-e-com-marketplace-orders-data-crm/data). It covers September 2022 to September 2024 across eight semicolon-delimited CSV files: orders, order items, payments, reviews, products, sellers, customers, and geolocations.

Raw and cleaned CSV files are excluded from Git. Download instructions are available in [data/README.md](data/README.md).

## Technologies Used

- Python, Pandas, NumPy, Matplotlib, Seaborn, and Jupyter Notebook for data preparation, analysis, and visualization
- Scikit-learn (StandardScaler and K-Means) for customer segmentation
- PostgreSQL 18 and SQL (3NF schema, CTEs, window functions, and views) for data warehousing and analysis
- Power BI Desktop (PBIP, Star Schema, and DAX) for interactive reporting

## Project Workflow

```text
Raw CSVs (8 tables)
  -> Data Cleaning and Validation (Python)
  -> Exploratory Analysis and RFM Segmentation
  -> PostgreSQL Database and SQL Queries
  -> Power BI Dashboard and Business Insights
```

## Key Analysis

### Python Data Preparation and EDA

All eight raw tables were cleaned by standardizing timestamps, fixing geolocation formatting, removing unlinked customer records, and filling missing product categories. Foreign-key checks confirmed zero orphan records across every relationship before producing summary statistics and charts across sales, customers, products, sellers, and delivery.

### Customer Segmentation (RFM + K-Means)

Active buyers (95,560) were evaluated using Recency, Frequency, and Monetary metrics. The top 0.5% spenders were isolated as VIP Spenders, and the remaining buyers were grouped with K-Means (`k = 5`, selected using Elbow and Silhouette evaluation) into six segments:

| Segment | Buyers | Avg Spend | Revenue Share |
| --- | ---: | ---: | ---: |
| Recent High Spenders | 26,116 | €235.44 | 38.76% |
| At-Risk High Spenders | 16,152 | €281.22 | 28.63% |
| Recent Low Spenders | 27,178 | €62.32 | 10.68% |
| Dormant Low Spenders | 22,741 | €70.84 | 10.15% |
| VIP Spenders | 478 | €2,168.20 | 6.53% |
| Loyal Repeat Buyers | 2,895 | €287.88 | 5.25% |

### PostgreSQL and SQL

Cleaned tables were loaded into a normalized PostgreSQL database (`commercelens`) with surrogate-key geolocation mapping. Four reusable BI views and ten SQL analysis queries cover monthly trends, repeat purchases, category performance, seller rankings, and delivery routes. Query outputs are documented in [reports/sql_analysis_results.md](reports/sql_analysis_results.md).

### Power BI and DAX

A four-page Power BI report connects directly to PostgreSQL through a star schema with nine active relationships and 31 DAX measures. Measure definitions and validation targets are available in [docs/DAX_MEASURES.md](docs/DAX_MEASURES.md).

## Power BI Dashboard

The Power BI report includes four pages:

- Sales Performance
- Customer Analytics
- Product & Seller Analytics
- Delivery Performance

Two main pages are shown below. All four dashboard screenshots are available in [powerbi/screenshots/](powerbi/screenshots/).

### Sales Performance

Shows revenue trends, order volume, payment methods, country contributions, and monthly year-over-year performance.

![Sales Performance Dashboard](powerbi/screenshots/01_sales_performance.png)

### Customer Analytics

Shows retention KPIs, RFM segment positioning, customer versus revenue share, demographic revenue, and top customer countries.

![Customer Analytics Dashboard](powerbi/screenshots/02_customer_analytics.png)

## Business Insights

- Non-canceled revenue reached €15.87M across 98,816 orders (0.63% canceled), peaking in November 2023 (€1.19M) before leveling out around €0.98M to €1.16M per month in 2024. Credit cards generated 78.44% of revenue.
- Repeat buying is low: 96.94% of buyers placed only one order (3.06% repeat rate). Converting Recent High Spenders (38.76% of revenue) into repeat customers offers the largest growth opportunity.
- Revenue is concentrated in Germany (37.47%), France (13.40%), and the Netherlands (11.70%), which together represent 62.57% of total revenue. Health & Beauty led all 72 categories (€1.26M).
- On-time deliveries (93.23%) averaged 4.29 / 5.0 review scores, while late deliveries (6.77%) dropped to 2.27 / 5.0. The Germany to France route recorded a 14.07% late delivery rate.

Detailed findings and recommendations are in [reports/BUSINESS_INSIGHTS_REPORT.md](reports/BUSINESS_INSIGHTS_REPORT.md).

## Project Structure

```text
CommerceLens/
├── data/                 # Dataset download guide
├── docs/                 # DAX reference and Power BI setup guide
├── notebooks/            # Cleaning, EDA, and RFM notebooks
├── powerbi/              # PBIP report, semantic model, theme, screenshots
├── reports/              # Insights report, SQL results, JSONs, figures
├── scripts/              # Cleaning, EDA, RFM, ETL, and validation scripts
├── sql/                  # Schema, normalization, views, and analysis queries
├── config.example.py     # PostgreSQL configuration template
└── requirements.txt
```

## Getting Started

1. Clone the repository and install dependencies.

   ```powershell
   git clone https://github.com/vangalasowjanya006-bit/CommerceLens.git
   cd CommerceLens
   python -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. Place the eight raw CSV files in `data/raw/` using [data/README.md](data/README.md), then run the Python scripts.

   ```powershell
   .venv\Scripts\python.exe scripts\data_cleaning.py
   .venv\Scripts\python.exe scripts\eda_analysis.py
   .venv\Scripts\python.exe scripts\rfm_segmentation.py
   ```

3. Copy `config.example.py` to `config.py` with your local PostgreSQL credentials, then load and validate the database.

   ```powershell
   .venv\Scripts\python.exe scripts\load_to_postgres.py
   .venv\Scripts\python.exe scripts\run_sql_analysis.py
   .venv\Scripts\python.exe scripts\validate_project.py
   ```

4. Open `powerbi/CommerceLens_Dashboard.pbip` in Power BI Desktop and refresh against PostgreSQL (`localhost:5432`, database `commercelens`). Setup details are in [docs/POWERBI_SETUP_GUIDE.md](docs/POWERBI_SETUP_GUIDE.md).
