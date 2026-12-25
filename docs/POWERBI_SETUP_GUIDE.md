# CommerceLens – Power BI Dashboard Setup & Usage Guide

The 4-page CommerceLens dashboard is stored in Power BI Project (`.pbip` + PBIR + TMDL) format under `powerbi/`:
- **Project Entry Point:** `powerbi/CommerceLens_Dashboard.pbip`
- **Report Definition (PBIR):** `powerbi/CommerceLens_Dashboard.Report/`
- **Semantic Model (TMDL):** `powerbi/CommerceLens_Dashboard.SemanticModel/`
- **Theme:** `powerbi/CommerceLens_Theme.json` (Deep Teal `#0F766E`, Slate Cyan `#0284C7`, Warm Amber `#D97706`)
- **DAX Reference:** [docs/DAX_MEASURES.md](DAX_MEASURES.md)

---

## 1. Open & Refresh the Existing PBIP Project

1. Ensure your local PostgreSQL `commercelens` database is loaded (`python scripts/load_to_postgres.py`).
2. Open **Power BI Desktop** (with PBIR preview enabled if prompted, or modern Power BI Desktop release) and open `powerbi/CommerceLens_Dashboard.pbip`.
3. Click **Home -> Refresh** and authenticate to PostgreSQL (`localhost:5432`, database `commercelens`) to populate all 8 tables/views:
   - `public calendar`
   - `public vw_order_facts`
   - `public vw_delivery_items`
   - `public customer_list`
   - `public customer_segments`
   - `public products`
   - `public sellers_list`
   - `public geolocations`
4. Verify the unfiltered KPI cards on all 4 pages against the PostgreSQL validation targets in [docs/DAX_MEASURES.md](DAX_MEASURES.md).

---

## 2. Dashboard Architecture & Pages Overview

All 4 pages share a **CommerceLens Executive Analytics** shell: a `248px` **dark pine-slate left navigation & filter rail** (`#0F2A2E`) with active page pill indicators, crisp white vertical dropdown slicers, and a `#F4F7F7` main canvas using Deep Teal (`#0F766E`), Slate Cyan (`#0284C7`), and Warm Amber (`#D97706`) accents.

### Page 1: Sales Performance *(Executive Hero + Asymmetric Bento Grid)*
- **Left Rail Slicers:** `public calendar[year]`, `public calendar[month_name]`, `public geolocations[geo_country]`
- **Left Stacked KPI Spotlight:** Hero `Total Revenue` card + 2×2 grid (`Total Orders`, `Average Order Value (AOV)`, `Revenue YoY Growth %`, `Cancellation Rate %`)
- **Right Dominant Chart:** *Monthly Revenue & Order Volume Trajectory* (`lineClusteredColumnComboChart`, sorted chronologically by `year_month` Ascending)
- **Bottom 3-Panel Row:**
  1. *Revenue by Customer Country* (`clusteredBarChart`)
  2. *Order Status Mix (All Orders)* (`donutChart`) stacked above *Payment Method Revenue* (`clusteredBarChart`)
  3. *Monthly Revenue & YoY Growth Breakdown* (`tableEx`: all 6 active columns sized cleanly)

### Page 2: Customer Analytics *(RFM Visual Stage + Retention Matrix)*
- **Left Rail Slicers:** `public customer_segments[customer_segment]`, `public calendar[year]`, `public geolocations[geo_country]`
- **Compact 5-KPI Strip (`h=98`):** `Unique Buyers`, `Repeat Buyer Rate %`, `Orders per Customer (APC)`, `Avg Customer Monetary`, `Avg Customer Recency (Days)`
- **Middle Stage:** Wide *RFM Positioning Map: Recency vs. Avg Monetary* (`scatterChart`) + *Customer Share vs. Revenue Share by Segment* (`clusteredColumnChart`)
- **Bottom 3-Panel Row:**
  1. *RFM Segment Value & Retention Matrix* (`tableEx`, 6 active columns — includes `Repeat Buyer Rate %`, removing duplicate bar chart)
  2. *Revenue by Age Group & Gender* (`clusteredBarChart`)
  3. *Top Customer Countries* (`tableEx`, 5 active columns)

### Page 3: Product & Seller Analytics *(Dual-Column Domain Split)*
- **Left Rail Slicers:** `public calendar[year]`, `public products[product_category_name]`, `public vw_delivery_items[seller_country]`
- **Left Zone — Product Catalog:**
  - Mini KPI Pair: `Item Sales Revenue`, `Units Sold`
  - *Category Revenue Footprint* (`treemap`)
  - *Category Performance Summary* (`tableEx`, 6 active columns)
- **Right Zone — Sellers, Quality & Payment Mix:**
  - Mini KPI Trio: `Active Sellers`, `Active Categories`, `Avg Product Review Score`
  - *Product Review Scores (Units Sold)* (`clusteredBarChart`) + *Payment Mix (Total Revenue)* (`donutChart`)
  - *Top Products by Revenue* (`tableEx`, 6 active columns)
  - *Seller Performance & Dispatch Risk* (`tableEx`, 6 active columns)

### Page 4: Delivery Performance *(SLA Hero Band + Operational Risk)*
- **Left Rail Slicers:** `public calendar[year]`, `public vw_delivery_items[seller_country]`, `public geolocations[geo_country]`
- **Top SLA Hero Band:**
  - *On-Time Delivery SLA (ODR %)* (`gauge`, 0%–100% scale)
  - Stacked 2×2 Mini KPIs: `Delivered Orders`, `Late Delivery Rate (LDR) %`, `Avg Delivery Days`, `Median Delivery Days`
  - *Avg Review Score by Delivery Status* (`clusteredColumnChart`)
- **Middle Stage:** Wide *Monthly Avg Delivery Days & Late Delivery Rate %* (`lineClusteredColumnComboChart`) + *Delivery Status Mix (All Orders)* (`donutChart`)
- **Bottom Operational Tables:**
  1. *Top Delivery Routes (Seller → Customer)* (`tableEx`, 5 active columns)
  2. *Seller Shipping SLA Accountability* (`tableEx`, 5 active columns)

---

## 3. Exporting Dashboard Screenshots

After refreshing `powerbi/CommerceLens_Dashboard.pbip` in Power BI Desktop, export screenshots of each page into `powerbi/screenshots/` using these exact filenames:
- `powerbi/screenshots/01_sales_performance.png`
- `powerbi/screenshots/02_customer_analytics.png`
- `powerbi/screenshots/03_product_seller_analytics.png`
- `powerbi/screenshots/04_delivery_performance.png`
