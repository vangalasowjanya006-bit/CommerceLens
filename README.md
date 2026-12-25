# CommerceLens – E-Commerce Business Analytics

An end-to-end e-commerce analytics project using **Python, PostgreSQL, SQL, and Power BI** to analyze marketplace sales, customer behaviour, product performance, and delivery operations.

CommerceLens transforms marketplace data into actionable business insights through data cleaning, exploratory analysis, SQL analytics, RFM-based customer segmentation, and interactive Power BI dashboards.

---

## Key Metrics

| Orders Analyzed | Non-Canceled Revenue | Customers Segmented | Customer Segments | SQL Queries | Power BI Pages | DAX Measures |
|---:|---:|---:|---:|---:|---:|---:|
| **99,441** | **€15.87M** | **95,560** | **6** | **10** | **4** | **31** |

---

## Business Problem

E-commerce businesses generate large amounts of operational data across orders, customers, payments, products, sellers, reviews, and deliveries.

CommerceLens analyzes this data to answer important business questions:

- How is revenue performing over time?
- Which countries and product categories generate the most revenue?
- How many customers return to make repeat purchases?
- Which customer segments contribute the most business value?
- Which products and sellers perform best?
- How do delivery delays affect customer satisfaction?

---

## Project Objectives

- Build a reliable data preparation and validation pipeline.
- Organize marketplace data into a PostgreSQL analytical database.
- Analyze sales, customers, products, sellers, and delivery performance.
- Apply RFM analysis and K-Means clustering to understand customer segments.
- Develop interactive Power BI dashboards for business reporting.
- Translate analytical results into actionable business insights.

---

## Dataset Overview

- **Dataset:** Fecom Inc. E-Commerce Marketplace Orders Data (CRM)
- **Source:** [Kaggle Dataset](https://www.kaggle.com/datasets/cemeraan/fecom-inc-e-com-marketplace-orders-data-crm/data)
- **Coverage:** September 2022 – September 2024
- **Format:** 8 relational CSV files

| Dataset | Records |
|---|---:|
| Orders | 99,441 |
| Order Items | 112,650 |
| Payments | 103,886 |
| Reviews | 99,223 |
| Products | 32,951 |
| Sellers | 3,095 |

Raw and cleaned CSV files are excluded from Git. Refer to [data/README.md](data/README.md) for dataset download and setup instructions.

---

## Technologies Used

| Category | Technologies |
|---|---|
| Programming & Analysis | Python, Pandas, NumPy |
| Data Visualization | Matplotlib, Seaborn |
| Machine Learning | Scikit-learn, K-Means, StandardScaler |
| Database | PostgreSQL 18 |
| SQL | Joins, CTEs, Window Functions, Aggregations |
| Business Intelligence | Power BI Desktop, DAX |
| Data Modeling | 3NF, Analytical Views, Star Schema |
| Development | Jupyter Notebook, Git, GitHub |

---

## Project Workflow

```text
Raw E-Commerce Dataset
         |
         v
Python Data Cleaning
         |
         v
Data Quality Validation
         |
   +-----+------+
   |            |
   v            v
  EDA      RFM Analysis
           & K-Means
   |            |
   +-----+------+
         |
         v
PostgreSQL Database
         |
         v
SQL Business Analysis
         |
         v
Power BI Dashboards
         |
         v
Business Insights
```

---

## Data Analysis

### 1. Data Cleaning and Preparation

- Inspected and cleaned 8 raw CSV datasets.
- Corrected data types and standardized timestamps.
- Handled missing and inconsistent values.
- Normalized geolocation records.
- Validated relationships and foreign-key integrity.
- Achieved zero orphan records across the 8 integrity checks.

**Implementation:** [scripts/data_cleaning.py](scripts/data_cleaning.py)

### 2. Exploratory Data Analysis

Analyzed:

- Revenue and order trends.
- Geographic sales distribution.
- Product and category performance.
- Payment behaviour.
- Delivery performance.
- Customer purchasing patterns.

Generated summary metrics and visualizations for further analysis.

**Implementation:** [scripts/eda_analysis.py](scripts/eda_analysis.py)

### 3. Customer Segmentation – RFM + K-Means

- Applied Recency, Frequency, and Monetary analysis to understand customer purchasing behaviour.
- Analyzed 95,560 active buyers.
- Identified the top 0.5% spenders as VIP customers.
- Applied `StandardScaler` and K-Means clustering to the remaining customer population.
- Evaluated cluster counts using Elbow Inertia and Silhouette Score.
- Produced six final customer segments, including the separately identified VIP group.

| Customer Segment | Customers | Revenue Share |
|---|---:|---:|
| Recent High Spenders | 26,116 | 38.76% |
| At-Risk High Spenders | 16,152 | 28.63% |
| Recent Low Spenders | 27,178 | 10.68% |
| Dormant Low Spenders | 22,741 | 10.15% |
| VIP Spenders | 478 | 6.53% |
| Loyal Repeat Buyers | 2,895 | 5.25% |

**Implementation:** [scripts/rfm_segmentation.py](scripts/rfm_segmentation.py)

---

## SQL Implementation

Built a PostgreSQL analytical database with normalized tables, relationships, constraints, and reusable analytical views.

The SQL analysis includes:

- Multi-table JOINs.
- Common Table Expressions.
- Window functions.
- Ranking and comparative analysis.
- Date-based aggregations.
- Customer and delivery analysis.
- Data quality and integrity checks.

### SQL Scripts

| File | Purpose |
|---|---|
| [01_create_schema.sql](sql/01_create_schema.sql) | Creates database tables, constraints, indexes, and customer segments |
| [02_normalize_geolocations.sql](sql/02_normalize_geolocations.sql) | Normalizes geolocation records |
| [03_data_quality_and_orphans.sql](sql/03_data_quality_and_orphans.sql) | Validates data quality and referential integrity |
| [04_bi_views.sql](sql/04_bi_views.sql) | Creates reusable analytical views |
| [05_business_analysis.sql](sql/05_business_analysis.sql) | Contains 10 business analysis queries |

Query results are documented in [reports/sql_analysis_results.md](reports/sql_analysis_results.md).

---

## Power BI Dashboard

The CommerceLens Power BI report contains four analytical pages, supported by a PostgreSQL data source, an organized semantic model, and 31 DAX measures.

### 1. Sales Performance

Analyzes revenue trends, order performance, payment distribution, and geographic sales contribution.

**Key insights:**

- €15.87M non-canceled revenue.
- 98,816 non-canceled orders.
- €160.56 average order value.
- November 2023 recorded the highest monthly revenue.
- Germany, France, and the Netherlands contributed 62.57% of revenue.

![CommerceLens Sales Performance Dashboard](powerbi/screenshots/01_sales_performance.png)

### 2. Customer Analytics

Explores RFM segments, customer value, purchasing patterns, and repeat-customer behaviour.

**Key insights:**

- 95,560 segmented customers.
- 3.06% repeat buyer rate.
- Recent High Spenders contributed 38.76% of revenue.
- 478 VIP customers contributed 6.53% of revenue.

![CommerceLens Customer Analytics Dashboard](powerbi/screenshots/02_customer_analytics.png)

The complete Power BI project also includes **Product & Seller Analytics** and **Delivery Performance** pages. Both are available in the PBIP report and documented in [docs/POWERBI_SETUP_GUIDE.md](docs/POWERBI_SETUP_GUIDE.md).

---

## Key Business Insights

- **Revenue Performance:** Non-canceled revenue reached €15.87M, with November 2023 recording the highest monthly revenue.
- **Customer Retention:** 96.94% of segmented customers placed only one order, highlighting a significant repeat-purchase opportunity.
- **Customer Value:** Recent High Spenders contributed 38.76% of revenue, making customer retention an important business priority.
- **Geographic Performance:** Germany, France, and the Netherlands generated 62.57% of total revenue.
- **Delivery Performance:** Average delivery time was 12.53 days. Late deliveries received lower average review scores than on-time deliveries.

For detailed findings, see [reports/BUSINESS_INSIGHTS_REPORT.md](reports/BUSINESS_INSIGHTS_REPORT.md).

---

## Project Structure

```text
CommerceLens/
│
├── data/
│   ├── raw/
│   ├── cleaned/
│   └── README.md
│
├── docs/
│   ├── DAX_MEASURES.md
│   └── POWERBI_SETUP_GUIDE.md
│
├── notebooks/
│   ├── 01_data_cleaning_and_quality.ipynb
│   ├── 02_exploratory_data_analysis.ipynb
│   └── 03_rfm_kmeans_segmentation.ipynb
│
├── powerbi/
│   ├── CommerceLens_Dashboard.pbip
│   ├── CommerceLens_Dashboard.Report/
│   ├── CommerceLens_Dashboard.SemanticModel/
│   ├── CommerceLens_Theme.json
│   └── screenshots/
│
├── reports/
│   ├── figures/
│   ├── BUSINESS_INSIGHTS_REPORT.md
│   ├── data_cleaning_summary.json
│   ├── eda_summary.json
│   ├── rfm_summary.json
│   └── sql_analysis_results.md
│
├── scripts/
│   ├── data_cleaning.py
│   ├── eda_analysis.py
│   ├── rfm_segmentation.py
│   ├── load_to_postgres.py
│   ├── run_sql_analysis.py
│   └── validate_project.py
│
├── sql/
│   ├── 01_create_schema.sql
│   ├── 02_normalize_geolocations.sql
│   ├── 03_data_quality_and_orphans.sql
│   ├── 04_bi_views.sql
│   └── 05_business_analysis.sql
│
├── .gitignore
├── config.example.py
├── LICENSE
├── README.md
└── requirements.txt
```

---

## Installation and Execution

### 1. Clone the repository

```bash
git clone https://github.com/vangalasowjanya006-bit/CommerceLens.git
cd CommerceLens
```

### 2. Set up Python environment

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Prepare the dataset

Download the dataset from [Kaggle](https://www.kaggle.com/datasets/cemeraan/fecom-inc-e-com-marketplace-orders-data-crm/data) and place the 8 raw CSV files inside `data/raw/`.

Refer to [data/README.md](data/README.md) for file details.

### 4. Run Python analysis

```powershell
python scripts/data_cleaning.py
python scripts/eda_analysis.py
python scripts/rfm_segmentation.py
```

### 5. Configure PostgreSQL

Create a local `config.py` using [config.example.py](config.example.py) and configure your PostgreSQL credentials.

Alternatively, configure the appropriate PostgreSQL environment variables.

Then execute:

```powershell
python scripts/load_to_postgres.py
python scripts/run_sql_analysis.py
python scripts/validate_project.py
```

### 6. Open Power BI

Open [powerbi/CommerceLens_Dashboard.pbip](powerbi/CommerceLens_Dashboard.pbip) using Power BI Desktop.

Refresh the PostgreSQL data source and verify the dashboard measures and visuals.

Refer to [docs/POWERBI_SETUP_GUIDE.md](docs/POWERBI_SETUP_GUIDE.md) for detailed instructions.

---

## Future Improvements

- Automated data refresh and scheduled ETL.
- Advanced customer retention and cohort analysis.
- Customer lifetime value analysis.
- Delivery delay risk prediction.
- Improved forecasting using additional historical data.

---

## License & Attribution

- Code & documentation are licensed under the MIT License — see [LICENSE](LICENSE) (includes attribution to the original `marketplace-analytics` reference repository and shared MarketPulse project foundation).
- The underlying **Fecom Inc. E-Commerce Marketplace Orders Data (CRM)** dataset is licensed separately under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
