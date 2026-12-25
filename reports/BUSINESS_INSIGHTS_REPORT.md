# CommerceLens – E-Commerce Business Insights Report

**Prepared for:** Executive & Marketplace Operations Stakeholders  
**Dataset Coverage:** September 2022 – October 2024 (Fecom Inc. European E-Commerce Marketplace)  
**Data Sources Verified:** Cleaned CSVs (`99,441` orders), PostgreSQL (`commercelens`), and RFM + K-Means (`95,560` active buyers)

---

## Executive Summary

Between September 2022 and September 2024, the marketplace processed **99,441 total orders** (**98,816 non-canceled**; **96,478 delivered**; **625 canceled**, a **0.63%** cancellation rate), generating **€15,865,616.52** in non-canceled order revenue (**€15,422,461.77** from delivered orders) at an Average Order Value (AOV) of **€160.56**.

While customer acquisition scaled strongly through 2023—peaking in **November 2023 (€1,187,224.36 across 7,507 orders)**—the marketplace faces a structural retention bottleneck: **96.94%** of active buyers (**92,636** of **95,560**) placed only one order, resulting in an overall repeat purchase rate of **3.06%** (**1.03** orders per buyer). Furthermore, cross-border delivery delays severely erode customer satisfaction: on-time deliveries (**93.23%**) earn an average review score of **4.29 / 5.0**, whereas late deliveries (**6.77%**) drop sharply to **2.27 / 5.0**.

---

## 1. Sales Performance Analysis

- **Revenue & Order Volume:**
  - Non-canceled revenue: **€15,865,616.52** across **98,816** orders (**€13,496,408.43** item subtotal + **€2,241,259.09** freight across **112,108** units sold).
  - Delivered revenue: **€15,422,461.77** across **96,478** orders (AOV **€159.85**).
  - Canceled orders: **625** (**0.63%** of all 99,441 orders), representing €143,255.60 in lost gross value.
- **Seasonality & Growth:**
  - Monthly revenue climbed steadily throughout 2023 from **€138,119.76** (Jan 2023) to a Black Friday peak of **€1,187,224.36** in **Nov 2023** (+53.57% MoM).
  - In 2024 (Jan–Aug), monthly revenue stabilized around **€0.98M–€1.16M** per month, signaling plateaued acquisition velocity.
- **Payment Behavior:**
  - **Credit cards** dominate with **78.44%** of revenue (**€12,444,708.88** across **76,061** orders, averaging **3.51** installments).
  - **Debit cards** account for **17.98%** (**€2,851,857.17**), followed by **vouchers** (**2.23%**) and **prepaid cards** (**1.36%**).

![Monthly Revenue and Orders](figures/01_monthly_revenue_orders.png)
![Revenue by Payment Type](figures/02_revenue_by_payment_type.png)

---

## 2. Customer Behavior & Geographic Concentration

- **One-Time Buyer Dependency:**
  - **92,636** buyers (**96.94%**) placed 1 order (€161.56 avg LTV).
  - **2,688** buyers (**2.81%**) placed 2 orders (€290.43 avg LTV).
  - **236** buyers (**0.25%**) placed 3+ orders (€502.95 avg LTV).
  - Overall repeat buyer rate is **3.06%** (**2,924** repeat buyers), meaning growth relies heavily on continuous paid acquisition rather than compounding retention.
- **Geographic Concentration:**
  - **Germany** is the core market, generating **€5,944,401.85** (**37.47%** of total revenue) from **40,016** buyers.
  - **France** (**€2,125,573.77**, **13.40%**) and **Netherlands** (**€1,855,841.20**, **11.70%**) follow; together the top 3 countries represent **62.57%** of marketplace revenue.
- **Demographics:**
  - Median buyer age is **36 years**. The **25–34** age bracket is the largest revenue contributor (**€4,939,107.71** across **29,618** buyers), followed by **35–44** (**€3,503,632.84**).

![Top Customer Countries](figures/03_top_customer_countries.png)
![Customer Age Distribution](figures/04_customer_age_distribution.png)

---

## 3. RFM & K-Means Customer Segmentation

Using a reference date of **2024-09-04** across all **95,560** active buyers, top **0.5%** Monetary spenders (**> €1,479.06**) were isolated as **VIP Spenders** (`478` customers), and the remaining `95,082` customers were clustered using `log1p`-transformed `Frequency` and `Monetary` plus `Recency` standardized via `StandardScaler`. Evaluating `k = 2..8` showed the Inertia elbow flattening after **`k = 5`**, yielding **6 actionable segments**:

| Customer Segment | Customers | Share (%) | Avg Recency (Days) | Avg Frequency | Avg Monetary (€) | Total Revenue (€) | Revenue Share (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Recent High Spenders** | 26,116 | 27.33% | 133.54 | 1.00 | €235.44 | €6,148,831.89 | 38.76% |
| **At-Risk High Spenders** | 16,152 | 16.90% | 391.85 | 1.00 | €281.22 | €4,542,277.84 | 28.63% |
| **Recent Low Spenders** | 27,178 | 28.44% | 138.67 | 1.00 | €62.32 | €1,693,793.67 | 10.68% |
| **Dormant Low Spenders** | 22,741 | 23.80% | 400.07 | 1.00 | €70.84 | €1,610,891.83 | 10.15% |
| **VIP Spenders (Top 0.5%)** | 478 | 0.50% | 246.16 | 1.09 | €2,168.20 | €1,036,401.76 | 6.53% |
| **Loyal Repeat Buyers** | 2,895 | 3.03% | 228.48 | 2.11 | €287.88 | €833,419.53 | 5.25% |

- **Key Segment Findings:**
  - **VIP Spenders** (`0.50%` of buyers) generate **6.53%** of total revenue (**€1.04M**, €2,168.20 average spend).
  - **Recent High Spenders** represent the largest growth lever: **26,116** recent buyers driving **38.76%** of revenue (€6.15M) who have not yet placed a second order.
  - **At-Risk High Spenders** (**€4.54M** historical spend, avg recency ~392 days) represent high-value churned/lapsing buyers worth targeted win-back offers.

![RFM Elbow and Silhouette](figures/07_rfm_elbow_silhouette.png)
![RFM Segment Scatter](figures/08_rfm_segments_scatter.png)
![RFM Segment Profiles](figures/09_rfm_segment_profiles.png)

---

## 4. Product & Seller Performance

- **Category Concentration:** Across **72 product categories**, the top 5 categories generate over **40%** of item sales revenue (`€13,496,408.43` total):
  1. `Health_Beauty`: **€1,255,695.13** (**9.37%**, 9,634 units, avg rating **4.15**)
  2. `Watches_Gifts`: **€1,198,185.21** (**8.94%**, 5,970 units, avg rating **4.03**)
  3. `Bed_Bath_Table`: **€1,035,964.06** (**7.73%**, 11,097 units, avg rating **3.90**)
  4. `Sports_Leisure`: **€979,740.92** (**7.31%**, 8,590 units, avg rating **4.12**)
  5. `Computers_Accessories`: **€904,322.02** (**6.75%**, 7,781 units, avg rating **3.95**)
  - Note: `Office_Furniture` (€273,580.70) shows the lowest rating among top-15 categories (**3.49 / 5.0**), warranting packaging/fulfillment review.
- **Seller Performance & Operational Outliers:**
  - Top sellers include **GlobalDynamics** (Germany, **€229,237.63**, 5.37% late shipment rate), **CoreLogistics** (UK, **€222,776.05**, 6.10% late), and **AlphaLabs** (Germany, **€200,326.12**, 8.51% late).
  - Operational red flags among high-volume sellers: **CyberFutures** (#5 by revenue, **€187,923.89**) had a **30.57%** seller late-shipment rate, **DynamoShade** (#9) had **17.09%**, and **DomeykiteSky** (#14) had **14.71%**. Meanwhile, **BorealBloom** (#12, 2,025 units) achieved **0.49%** late shipments and **GlacierGlade** (#10, 1,498 units) achieved **0.73%**.

![Top Product Categories](figures/05_top_product_categories.png)

---

## 5. Delivery Performance & Customer Satisfaction Impact

- **Overall Delivery Metrics (`96,470` delivered orders with timestamps):**
  - **Average Delivery Time:** **12.53 days** (median **10.0 days**).
  - **On-Time Delivery Rate (ODR):** **93.23%** (**89,936** orders; avg **10.97 days**; avg review score **4.29**).
  - **Late Delivery Rate (LDR):** **6.77%** (**6,534** orders; avg **34.07 days**; avg review score **2.27** — a **2.02-star penalty**).
- **Cross-Border Route Bottlenecks:**
  - Domestic **Germany -> Germany** (30,833 orders) averages **7.90 days** with only **4.63%** late deliveries.
  - **Germany -> France** (8,185 orders) suffers **14.07%** late deliveries (avg **16.23 days**).
  - **Germany -> United Kingdom** (2,315 orders) averages **19.79 days** with **12.83%** late deliveries, and **Germany -> Czechia** (1,467 orders) has **12.27%** late deliveries.

![Delivery and Review Impact](figures/06_delivery_and_review_impact.png)

---

## 6. Prioritized Business Recommendations

1. **Convert Recent High Spenders into Repeat Buyers (Target: 26,116 customers / 38.76% revenue):**
   - Launch automated 14-day and 30-day post-delivery cross-sell emails pairing complementary categories (e.g., `Health_Beauty` -> `Perfumery`, `Bed_Bath_Table` -> `Housewares`) with loyalty points rather than deep margin-eroding discounts.
2. **Win Back At-Risk High Spenders & Protect VIPs (Target: 16,630 customers / €5.58M historical spend):**
   - Offer tiered win-back vouchers to `At-Risk High Spenders` (€281.22 avg spend) and proactive delivery tracking + priority support to the **478 VIP Spenders** (€2,168.20 avg spend).
3. **Fix High-Delay Cross-Border Corridors (Germany -> France / UK / Czechia):**
   - Re-negotiate carrier SLAs or expand regional fulfillment hubs for France (14.07% LDR) and UK (12.83% LDR); adjust customer-facing estimated delivery dates where carriers consistently miss promises to avoid the **2.02-star rating drop**.
4. **Enforce Seller Dispatch SLAs:**
   - Place sellers exceeding **10% late carrier handoff** (`CyberFutures` 30.57%, `DynamoShade` 17.09%, `DomeykiteSky` 14.71%) on corrective dispatch monitoring, using top operators like `BorealBloom` (0.49%) as SLA benchmarks.
