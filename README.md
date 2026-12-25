# CommerceLens

End-to-end e-commerce business analytics project turning 99,441 marketplace orders into clean SQL datasets, customer segments, and interactive Power BI dashboards.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-K--Means-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-DAX%20%7C%20PBIP-F2C811?style=flat-square&logo=powerbi&logoColor=black)

---

## Project Overview

CommerceLens brings eight raw European e-commerce CSV exports into one reliable analytics workflow. The project follows revenue trends, customer retention, product and seller performance, and delivery quality from raw data preparation through executive reporting.

It helps answer a small set of practical business questions:

- Where is revenue growing, and where is it slowing down?
- How much of the business relies on one-time versus repeat buyers?
- Which customer segments generate the most value or risk churning?
- How do seller dispatch and delivery delays affect customer ratings?

---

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

---

## Dataset

The project uses the Fecom Inc. E-Commerce Marketplace Orders Data (CRM) from [Kaggle](https://www.kaggle.com/datasets/cemeraan/fecom-inc-e-com-marketplace-orders-data-crm/data), covering September 2022 to September 2024 across eight semicolon-delimited CSV tables (orders, order items, payments, reviews, products, sellers, customers, and geolocations).

Raw and cleaned CSV files are excluded from Git. Download instructions are in [data/README.md](data/README.md).

---

## Tech Stack

- **Data Analysis:** Python, Pandas, NumPy, Matplotlib, Seaborn, Jupyter Notebook
- **Segmentation:** Scikit-learn (StandardScaler, K-Means)
- **Database & SQL:** PostgreSQL 18, normalized schema (3NF), CTEs, window functions, views
- **Business Intelligence:** Power BI Desktop (PBIP), Star Schema, DAX

---

## Project Workflow

```text
Raw CSVs (8 tables)
    -> Data Cleaning & Integrity Validation (Python)
    -> Exploratory Data Analysis & RFM Segmentation
    -> PostgreSQL Warehouse & SQL Analysis
    -> Power BI Dashboard & Business Insights
```

---

## Key Analysis

### Python Data Preparation and EDA

Cleaned all eight raw tables by standardizing timestamps, fixing geolocation formatting, removing unlinked customer rows, and filling missing product categories. Verified zero orphan foreign keys across all table relationships, then generated summary metrics and visual reports across sales, customers, products, sellers, and delivery.

### Customer Segmentation (RFM + K-Means)

Grouped 95,560 active buyers by Recency, Frequency, and Monetary value. The top 0.5% spenders were isolated as VIP customers, and the remaining buyers were clustered with K-Means (`k = 5`, evaluated with Elbow and Silhouette methods) into six segments:

| Segment | Buyers | Avg Spend | Revenue Share |
| --- | ---: | ---: | ---: |
| Recent High Spenders | 26,116 | €235.44 | 38.76% |
| At-Risk High Spenders | 16,152 | €281.22 | 28.63% |
| Recent Low Spenders | 27,178 | €62.32 | 10.68% |
| Dormant Low Spenders | 22,741 | €70.84 | 10.15% |
| VIP Spenders | 478 | €2,168.20 | 6.53% |
| Loyal Repeat Buyers | 2,895 | €287.88 | 5.25% |

### PostgreSQL and SQL

Loaded the cleaned tables into a normalized PostgreSQL database (`commercelens`) with surrogate-key geolocation mapping. Created four reusable BI views and ran ten analytical SQL queries covering monthly trends, repeat buying, category performance, seller rankings, and delivery routes. Query results are saved in [reports/sql_analysis_results.md](reports/sql_analysis_results.md).

### Power BI and DAX

Built a four-page Power BI report connected directly to PostgreSQL using a star schema with nine active relationships and 31 DAX measures documented in [docs/DAX_MEASURES.md](docs/DAX_MEASURES.md).

---

## Power BI Dashboard

The Power BI report includes four pages:

- **Sales Performance**
- **Customer Analytics**
- **Product & Seller Analytics**
- **Delivery Performance**

Two main pages are previewed below. All four dashboard screenshots are available in [powerbi/screenshots/](powerbi/screenshots/).

### Sales Performance

Tracks revenue momentum, order volume, payment methods, country contribution, and monthly year-over-year performance.

![Sales Performance Dashboard](powerbi/screenshots/01_sales_performance.png)

### Customer Analytics

Displays customer retention metrics, RFM positioning, segment share comparisons, demographic revenue, and top customer countries.

![Customer Analytics Dashboard](powerbi/screenshots/02_customer_analytics.png)

---

## Business Insights

- **Growth plateaued after peak season:** Non-canceled revenue reached €15.87M across 98,816 orders (0.63% canceled), peaking in November 2023 (€1.19M) before leveling out around €0.98M to €1.16M per month in 2024. Credit cards accounted for 78.44% of revenue.
- **Retention is the biggest growth lever:** 96.94% of buyers ordered only once (3.06% repeat rate). Turning Recent High Spenders (38.76% of revenue) into repeat buyers offers the highest upside.
- **Revenue is concentrated in core markets and categories:** Germany (37.47%), France (13.40%), and the Netherlands (11.70%) generated 62.57% of total revenue. Health & Beauty led all 72 categories (€1.26M).
- **Late deliveries hurt ratings sharply:** On-time orders (93.23%) averaged 4.29 / 5.0 reviews compared with 2.27 / 5.0 for late orders (6.77%). The Germany to France route had a 14.07% late delivery rate.

Detailed recommendations are in [reports/BUSINESS_INSIGHTS_REPORT.md](reports/BUSINESS_INSIGHTS_REPORT.md).

---

## Project Structure

```text
CommerceLens/
├── data/                 # Dataset download guide
├── docs/                 # DAX reference and Power BI setup guide
├── notebooks/            # Cleaning, EDA, and RFM notebooks
├── powerbi/              # PBIP report, semantic model, theme, screenshots
├── reports/              # Business insights, SQL results, JSONs, figures
├── scripts/              # Cleaning, EDA, RFM, ETL, and validation scripts
├── sql/                  # Schema, normalization, views, analysis queries
├── config.example.py     # PostgreSQL configuration template
└── requirements.txt
```

---

## Getting Started

1. Clone the repository and install Python packages:

```powershell
git clone https://github.com/vangalasowjanya006-bit/CommerceLens.git
cd CommerceLens
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

2. Place the eight raw CSV files into `data/raw/` using [data/README.md](data/README.md), then run the Python pipelines:

```powershell
.venv\Scripts\python.exe scripts\data_cleaning.py
.venv\Scripts\python.exe scripts\eda_analysis.py
.venv\Scripts\python.exe scripts\rfm_segmentation.py
```

3. Copy `config.example.py` to `config.py` with your PostgreSQL credentials, then load and validate the database:

```powershell
.venv\Scripts\python.exe scripts\load_to_postgres.py
.venv\Scripts\python.exe scripts\run_sql_analysis.py
.venv\Scripts\python.exe scripts\validate_project.py
```

4. Open `powerbi/CommerceLens_Dashboard.pbip` in Power BI Desktop and refresh against PostgreSQL (`localhost:5432`, database `commercelens`). See [docs/POWERBI_SETUP_GUIDE.md](docs/POWERBI_SETUP_GUIDE.md) for details.
