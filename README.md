# CommerceLens — E-Commerce Business Analytics

End-to-end marketplace analytics platform transforming **99,441 European e-commerce orders** into a normalized PostgreSQL warehouse, RFM + K-Means customer segments, and a 4-page Power BI executive dashboard.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-CTEs%20%7C%20Window%20Functions-0F766E?style=flat-square)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-K--Means%20RFM-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-PBIP%20%7C%20DAX-F2C811?style=flat-square&logo=powerbi&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-059669?style=flat-square)

---

## Project Overview

CommerceLens integrates eight raw Fecom Inc. marketplace CSV exports into a single, validated analytics workflow. The project covers data quality enforcement in Python, 3NF warehousing and SQL analysis in PostgreSQL, behavioral customer segmentation via RFM + K-Means, and executive reporting in Power BI (`PBIP` / `PBIR` / `TMDL`).

## Key Project Metrics

| Metric | Value |
|---|---:|
| Total Orders (All Statuses) | **99,441** |
| Non-Canceled Orders | **98,816** (`0.63%` cancellation rate) |
| Non-Canceled Revenue | **€15,865,616.52** (`€160.56` AOV) |
| Segmented Active Buyers | **95,560** (`6` customer segments) |
| Analytical SQL Queries | **10** (+ `4` reusable BI views) |
| Power BI Report | **4** pages / **31** DAX measures |
| Average Delivery Time | **12.53 days** (median **10.0 days**) |
| Late Delivery Rate (LDR) | **6.77%** (`93.23%` on-time) |

## Business Problems Addressed

- Diagnosing why monthly revenue plateaued in 2024 following strong 2023 growth.
- Quantifying dependency on one-time versus repeat buyers across active customers.
- Prioritizing high-value, recent, VIP, and at-risk customer cohorts for retention campaigns.
- Evaluating category revenue concentration, product ratings, and seller late-shipment risk.
- Measuring the customer satisfaction penalty caused by cross-border delivery delays.

## Dataset Overview

- **Source:** Fecom Inc. E-Commerce Marketplace Orders Data (CRM) — [Kaggle](https://www.kaggle.com/datasets/cemeraan/fecom-inc-e-com-marketplace-orders-data-crm/data)
- **Period:** September 2022 – September 2024 (European marketplace)
- **Structure:** 8 semicolon-delimited CSV tables (`99,441` orders, `112,650` order items, `103,886` payments, `99,223` reviews, `32,951` products, `3,095` sellers, `99,441` linked customer records, `1,685` deduplicated geolocations).

Raw and cleaned CSVs are excluded via `.gitignore`; see [data/README.md](data/README.md) for download instructions.

## Technical Workflow

```text
8 Raw Fecom CSVs
       │
       ▼
Python Cleaning & FK Validation (0 orphans)
       │
       ├──▶ EDA Summary JSON & 6 Charts
       └──▶ RFM + K-Means Segmentation (95,560 buyers, 6 segments)
       │
       ▼
PostgreSQL 18 (3NF Warehouse `commercelens` + 4 BI Views + 10 SQL Queries)
       │
       ▼
Power BI PBIP Report (Star Schema, 31 DAX Measures, 4 Pages)
```

## Key Analytical Work

- **Python Data Cleaning & EDA** (`scripts/data_cleaning.py`, `scripts/eda_analysis.py`): Normalized decimal commas in geolocations (`1,000,163 → 1,685`), removed unlinked subscriber rows lacking `Customer_Trx_ID`, filled missing product categories with `Unknown`, standardized ISO timestamps, collapsed embedded newlines in reviews, and verified **0 orphan foreign keys** across all 8 relationships. EDA metrics and 6 figures are saved under `reports/`.
- **RFM & K-Means Segmentation** (`scripts/rfm_segmentation.py`): Computed buyer-level Recency, Frequency, and Monetary metrics (`reference_date: 2024-09-04`), isolated top 0.5% Monetary outliers (`> €1,479.06`) as **VIP Spenders**, and clustered the remaining `95,082` buyers with `StandardScaler` + `KMeans` (`k = 5`, evaluated over `k = 2..8` via Elbow Inertia and Silhouette Score).

| Customer Segment | Buyers | Share | Avg Spend | Revenue Share |
|---|---:|---:|---:|---:|
| Recent High Spenders | 26,116 | 27.33% | €235.44 | 38.76% |
| At-Risk High Spenders | 16,152 | 16.90% | €281.22 | 28.63% |
| Recent Low Spenders | 27,178 | 28.44% | €62.32 | 10.68% |
| Dormant Low Spenders | 22,741 | 23.80% | €70.84 | 10.15% |
| VIP Spenders (Top 0.5%) | 478 | 0.50% | €2,168.20 | 6.53% |
| Loyal Repeat Buyers | 2,895 | 3.03% | €287.88 | 5.25% |

- **PostgreSQL & Analytical SQL** (`sql/01–05_*.sql`): Normalized geolocation lookups using a `BIGSERIAL` surrogate key (`geolocation_id`) joined on exact `(postal_code, city)` match, exposed 4 BI views (`calendar`, `vw_order_facts`, `vw_delivery_items`, `vw_customer_cohorts`), and executed 10 business queries using CTEs, `LAG`, `DENSE_RANK`, and `PERCENTILE_CONT`. Verified outputs are saved in [reports/sql_analysis_results.md](reports/sql_analysis_results.md).
- **Power BI & DAX** (`powerbi/CommerceLens_Dashboard.pbip`): Uses a custom Deep Teal / Slate Cyan / Warm Amber executive shell with a dark pine-slate left navigation and filter rail, 9 active star-schema relationships, and 31 documented DAX measures ([docs/DAX_MEASURES.md](docs/DAX_MEASURES.md)).

## Dashboard Previews

The Power BI project contains **four complete analytical pages** (*Sales Performance*, *Customer Analytics*, *Product & Seller Analytics*, and *Delivery Performance*). Two primary pages are featured below; all four exported PNGs are stored in [`powerbi/screenshots/`](powerbi/screenshots/).

### Sales Performance

*Stacked hero revenue KPI panel paired with the monthly revenue/order trajectory, geographic revenue ranking, fulfillment status mix, payment method share, and YoY growth table.*

![CommerceLens Sales Performance Dashboard](powerbi/screenshots/01_sales_performance.png)

### Customer Analytics

*RFM positioning bubble map (recency vs. average spend), grouped customer-vs-revenue share columns, retention KPI strip, RFM matrix, age/gender split, and top customer countries.*

![CommerceLens Customer Analytics Dashboard](powerbi/screenshots/02_customer_analytics.png)

## Important Business Insights

- **Revenue Plateau After Peak:** Revenue peaked in **November 2023 (€1,187,224.36 across 7,507 orders)** before stabilizing around **€0.98M–€1.16M/month** in Jan–Aug 2024. Credit cards generate **78.44%** of revenue.
- **Retention Bottleneck:** **96.94%** (**92,636**) of active buyers placed only one order (**3.06%** repeat buyer rate, **1.03** orders/buyer). Converting **Recent High Spenders** (**38.76%** of revenue) is the largest growth opportunity.
- **Market & Category Concentration:** **Germany** (**37.47%**), **France** (**13.40%**), and **Netherlands** (**11.70%**) generate **62.57%** of revenue. `Health_Beauty` (**€1,255,695.13**) leads **72** categories; **GlobalDynamics** (**€229,237.63**) leads **3,056** active sellers.
- **Delivery Satisfaction Penalty:** On-time deliveries (**93.23%**) average **4.29 / 5.0** reviews compared to **2.27 / 5.0** for late deliveries (**6.77%**) — a **2.02-star drop**. Cross-border route `Germany → France` exhibits **14.07%** late deliveries.

See [reports/BUSINESS_INSIGHTS_REPORT.md](reports/BUSINESS_INSIGHTS_REPORT.md) for prioritized recommendations.

## Project Structure

```text
CommerceLens/
├── data/                    # Download guide (raw/cleaned CSVs gitignored)
├── docs/                    # DAX_MEASURES.md & POWERBI_SETUP_GUIDE.md
├── notebooks/               # 3 executed Jupyter notebooks (cleaning, EDA, RFM)
├── powerbi/
│   ├── CommerceLens_Dashboard.pbip
│   ├── CommerceLens_Dashboard.Report/
│   ├── CommerceLens_Dashboard.SemanticModel/
│   ├── CommerceLens_Theme.json
│   └── screenshots/         # All 4 exported dashboard PNGs
├── reports/                 # Insights report, SQL results, JSONs & 9 figures
├── scripts/                 # Cleaning, EDA, RFM, ETL, SQL runner & validator
├── sql/                     # 5 PostgreSQL DDL, normalization & analysis scripts
├── config.example.py        # Template for local DB credentials
├── LICENSE
└── requirements.txt
```

## Installation and Execution

```powershell
# 1. Clone and install dependencies
git clone https://github.com/vangalasowjanya006-bit/CommerceLens.git
cd CommerceLens
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Place the 8 Fecom CSVs into data/raw/ (see data/README.md) and run Python pipelines
.venv\Scripts\python.exe scripts\data_cleaning.py
.venv\Scripts\python.exe scripts\eda_analysis.py
.venv\Scripts\python.exe scripts\rfm_segmentation.py

# 3. Copy config.example.py to config.py with local PostgreSQL credentials, then load & verify
.venv\Scripts\python.exe scripts\load_to_postgres.py
.venv\Scripts\python.exe scripts\run_sql_analysis.py
.venv\Scripts\python.exe scripts\validate_project.py
```

Open `powerbi/CommerceLens_Dashboard.pbip` in **Power BI Desktop**, refresh against PostgreSQL (`localhost:5432`, database `commercelens`), and review [docs/POWERBI_SETUP_GUIDE.md](docs/POWERBI_SETUP_GUIDE.md).

## Attribution

- **Dataset:** Fecom Inc. E-Commerce Marketplace Orders Data (CRM) — [Kaggle](https://www.kaggle.com/datasets/cemeraan/fecom-inc-e-com-marketplace-orders-data-crm/data), licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
- **Reference Implementation:** Original analytical foundation adapted from [elizaveta-gvozdina/marketplace-analytics](https://github.com/elizaveta-gvozdina/marketplace-analytics) (MIT License).
- **Shared Foundation & CommerceLens Work:** CommerceLens builds on a shared analytical foundation from the MarketPulse project (core Python cleaning/EDA/RFM pipelines, PostgreSQL schema/views/queries, and star-schema/DAX definitions). CommerceLens adds independent branding and repository isolation, a dedicated `commercelens` PostgreSQL database, a redesigned 4-page Power BI executive layout and theme (dark pine-slate navigation rail, asymmetric page architectures, SLA gauge, updated chart pairings), activated table metric columns, and updated documentation.

## License

Code and documentation are released under the **MIT License** — see [LICENSE](LICENSE).
