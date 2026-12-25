# CommerceLens – Verified PostgreSQL Query Results

## Script: `03_data_quality_and_orphans.sql`

### 1. 1. Row counts across all core tables

| table_name | row_count |
| --- | --- |
| customer_list | 99441 |
| geolocations | 1685 |
| order_items | 112650 |
| order_payments | 103886 |
| order_reviews | 99223 |
| orders | 99441 |
| products | 32951 |
| sellers_list | 3095 |


### 2. 2. Orphan foreign-key checks (every count must be 0)

| check_name | orphan_count |
| --- | --- |
| sellers_without_geo | 0 |
| items_without_seller | 0 |
| items_without_product | 0 |
| customers_without_geo | 0 |
| payments_without_order | 0 |
| items_without_order | 0 |
| orders_without_customer | 0 |
| reviews_without_order | 0 |


## Script: `05_business_analysis.sql`

### 1. 1. REVENUE ANALYSIS (Overall KPIs, Order Status & Payment Method Breakdown)

| order_status | order_count | order_share_pct | total_revenue | avg_order_value |
| --- | --- | --- | --- | --- |
| delivered | 96478 | 97.02 | 15422461.77 | 159.85 |
| shipped | 1107 | 1.11 | 177213.96 | 160.08 |
| canceled | 625 | 0.63 | 143255.6 | 229.21 |
| unavailable | 609 | 0.61 | 126479.51 | 207.68 |
| processing | 301 | 0.3 | 69394.11 | 230.55 |
| invoiced | 314 | 0.32 | 69137.99 | 220.18 |
| created | 5 | 0.01 | 688.1 | 137.62 |
| approved | 2 | 0.0 | 241.08 | 120.54 |


### 2. Payment method mix (non-canceled orders)

| payment_type | orders_count | total_payment_value | revenue_share_pct | avg_installments |
| --- | --- | --- | --- | --- |
| credit_card | 76061 | 12444708.88 | 78.44 | 3.51 |
| debit_card | 19689 | 2851857.17 | 17.98 | 1.0 |
| voucher | 3772 | 353771.95 | 2.23 | 1.0 |
| prepaid_card | 1521 | 215278.52 | 1.36 | 1.0 |


### 3. 2. MONTHLY SALES TRENDS (MoM Growth & Running Cumulative Revenue)

| year_month | total_orders | unique_customers | monthly_revenue | aov | prev_month_revenue | mom_growth_pct | cumulative_revenue |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2022-09 | 1 | 1 | 136.23 | 136.23 | nan | nan | 136.23 |
| 2022-10 | 300 | 297 | 53915.5 | 179.72 | 136.23 | 39476.82 | 54051.73 |
| 2022-12 | 1 | 1 | 19.62 | 19.62 | 53915.5 | -99.96 | 54071.35 |
| 2023-01 | 797 | 763 | 138119.76 | 173.3 | 19.62 | 703874.31 | 192191.11 |
| 2023-02 | 1763 | 1738 | 289081.01 | 163.97 | 138119.76 | 109.3 | 481272.12 |
| 2023-03 | 2649 | 2609 | 442406.37 | 167.01 | 289081.01 | 53.04 | 923678.49 |
| 2023-04 | 2386 | 2354 | 409846.01 | 171.77 | 442406.37 | -7.36 | 1333524.5 |
| 2023-05 | 3671 | 3599 | 588529.96 | 160.32 | 409846.01 | 43.6 | 1922054.46 |
| 2023-06 | 3229 | 3166 | 507302.62 | 157.11 | 588529.96 | -13.8 | 2429357.08 |
| 2023-07 | 3998 | 3920 | 585331.36 | 146.41 | 507302.62 | 15.38 | 3014688.44 |
| 2023-08 | 4304 | 4223 | 667224.47 | 155.02 | 585331.36 | 13.99 | 3681912.91 |
| 2023-09 | 4265 | 4192 | 723781.27 | 169.7 | 667224.47 | 8.48 | 4405694.18 |
| 2023-10 | 4605 | 4537 | 773104.35 | 167.88 | 723781.27 | 6.81 | 5178798.53 |
| 2023-11 | 7507 | 7396 | 1187224.36 | 158.15 | 773104.35 | 53.57 | 6366022.89 |
| 2023-12 | 5662 | 5594 | 874962.23 | 154.53 | 1187224.36 | -26.3 | 7240985.12 |
| 2024-01 | 7235 | 7133 | 1109464.0 | 153.35 | 874962.23 | 26.8 | 8350449.12 |
| 2024-02 | 6655 | 6498 | 984790.19 | 147.98 | 1109464.0 | -11.24 | 9335239.31 |
| 2024-03 | 7185 | 7093 | 1156243.76 | 160.92 | 984790.19 | 17.41 | 10491483.07 |
| 2024-04 | 6924 | 6867 | 1157336.33 | 167.15 | 1156243.76 | 0.09 | 11648819.4 |
| 2024-05 | 6849 | 6790 | 1149483.77 | 167.83 | 1157336.33 | -0.68 | 12798303.17 |
| 2024-06 | 6149 | 6110 | 1021220.02 | 166.08 | 1149483.77 | -11.16 | 13819523.19 |
| 2024-07 | 6251 | 6190 | 1047422.72 | 167.56 | 1021220.02 | 2.57 | 14866945.91 |
| 2024-08 | 6428 | 6387 | 998504.15 | 155.34 | 1047422.72 | -4.67 | 15865450.06 |
| 2024-09 | 1 | 1 | 166.46 | 166.46 | 998504.15 | -99.98 | 15865616.52 |


### 4. 3. CUSTOMER PURCHASING BEHAVIOR (Frequency, Countries & Age Brackets)

| buyer_type | customer_count | customer_share_pct | total_revenue | avg_ltv |
| --- | --- | --- | --- | --- |
| One-Time Buyer (1) | 92636 | 96.94 | 14966235.63 | 161.56 |
| Repeat Buyer (2) | 2688 | 2.81 | 780685.36 | 290.43 |
| Frequent Buyer (3+) | 236 | 0.25 | 118695.53 | 502.95 |


### 5. Top 10 customer countries by revenue

| customer_country | unique_customers | total_orders | total_revenue | revenue_share_pct |
| --- | --- | --- | --- | --- |
| Germany | 40016 | 41425 | 5944401.85 | 37.47 |
| France | 12301 | 12762 | 2125573.77 | 13.4 |
| Netherlands | 11197 | 11565 | 1855841.2 | 11.7 |
| Belgium | 5254 | 5439 | 881536.07 | 5.56 |
| Austria | 4859 | 5021 | 802169.61 | 5.06 |
| Switzerland | 3517 | 3622 | 613535.36 | 3.87 |
| United Kingdom | 3263 | 3366 | 612105.61 | 3.86 |
| Poland | 2067 | 2132 | 351979.37 | 2.22 |
| Italy | 1942 | 2012 | 343417.62 | 2.16 |
| Czechia | 1956 | 2025 | 324183.1 | 2.04 |


### 6. Customer age bracket performance

| age_group | unique_customers | total_orders | total_revenue | avg_payment |
| --- | --- | --- | --- | --- |
| 18-24 | 15289 | 15826 | 2531970.54 | 153.54 |
| 25-34 | 29618 | 30668 | 4939107.71 | 153.7 |
| 35-44 | 21040 | 21726 | 3503632.84 | 154.5 |
| 45-54 | 15245 | 15774 | 2525639.22 | 153.49 |
| 55+ | 14367 | 14821 | 2365266.21 | 152.94 |


### 7. 4. PRODUCT CATEGORY PERFORMANCE (Revenue, Share, Median Price & Rating)

| product_category_name | units_sold | orders_count | item_revenue | revenue_share_pct | avg_item_price | avg_review_score |
| --- | --- | --- | --- | --- | --- | --- |
| Health_Beauty | 9634 | 8800 | 1255695.13 | 9.37 | 130.34 | 4.15 |
| Watches_Gifts | 5970 | 5604 | 1198185.21 | 8.94 | 200.7 | 4.03 |
| Bed_Bath_Table | 11097 | 9399 | 1035964.06 | 7.73 | 93.36 | 3.9 |
| Sports_Leisure | 8590 | 7673 | 979740.92 | 7.31 | 114.06 | 4.12 |
| Computers_Accessories | 7781 | 6654 | 904322.02 | 6.75 | 116.22 | 3.95 |
| Furniture_Decor | 8298 | 6425 | 727465.05 | 5.43 | 87.67 | 3.92 |
| Housewares | 6915 | 5847 | 626825.8 | 4.68 | 90.65 | 4.07 |
| Cool_Stuff | 3780 | 3617 | 620835.39 | 4.63 | 164.24 | 4.16 |
| Auto | 4205 | 3873 | 586620.73 | 4.38 | 139.51 | 4.08 |
| Garden_Tools | 4328 | 3505 | 481009.94 | 3.59 | 111.14 | 4.06 |
| Toys | 4083 | 3855 | 479808.54 | 3.58 | 117.51 | 4.18 |
| Baby | 3045 | 2869 | 410471.19 | 3.06 | 134.8 | 4.03 |
| Perfumery | 3404 | 3148 | 397149.11 | 2.96 | 116.67 | 4.18 |
| Telephony | 4527 | 4183 | 322342.64 | 2.41 | 71.2 | 3.95 |
| Office_Furniture | 1690 | 1272 | 273580.7 | 2.04 | 161.88 | 3.49 |


### 8. 5. SELLER PERFORMANCE (Top Ranked Sellers & Late Shipment Accountability)

| revenue_rank | seller_id | seller_name | seller_country | total_orders | units_sold | item_revenue | late_shipment_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 4869f7a5dfa277a7dca6462dcf3b52b2 | GlobalDynamics | Germany | 1131 | 1155 | 229237.63 | 5.37 |
| 2 | 53243585a1d6dc2643021fd1853d8905 | CoreLogistics | United Kingdom | 358 | 410 | 222776.05 | 6.1 |
| 3 | 4a3ca9315b744ce9f8e9374361493884 | AlphaLabs | Germany | 1804 | 1985 | 200326.12 | 8.51 |
| 4 | fa1c13f2614d7b5c4749cbc52fecda94 | QuantumGlobal | Germany | 584 | 585 | 192842.13 | 8.03 |
| 5 | 7c67e1448b00f6e969d365cea6b010ab | CyberFutures | Germany | 982 | 1364 | 187923.89 | 30.57 |
| 6 | 7e93a43ef30c4f03f38b393420bc753a | ManganiteValley | Germany | 332 | 336 | 172583.88 | 7.74 |
| 7 | da8622b14eb17ae2831f4ac5b9dab84a | HyperGrowth | Germany | 1314 | 1551 | 160236.57 | 4.96 |
| 8 | 7a67c85e85bb2ce8582c35f2203ad736 | VividGlow | Germany | 1159 | 1170 | 141715.54 | 2.74 |
| 9 | 1025f0e2d44d7041d6cf58b6550e0bfa | DynamoShade | Germany | 915 | 1428 | 138968.55 | 17.09 |
| 10 | 955fee9216a65b617aa5c0531780ce60 | GlacierGlade | Germany | 1286 | 1498 | 135159.7 | 0.73 |
| 11 | 46dc3b2cc0980fb8ec44634e21d2718e | BlueDynamics | France | 518 | 539 | 127161.22 | 10.39 |
| 12 | 6560211a19b47992c3666cc44a7e94c0 | BorealBloom | Germany | 1847 | 2025 | 122776.83 | 0.49 |
| 13 | 620c87c171fb2a6dd6e8bb4dec959fc6 | BoraciteValley | France | 734 | 791 | 114209.2 | 7.59 |
| 14 | 7d13fca15225358621be4086e1eb0964 | DomeykiteSky | Germany | 565 | 578 | 113628.97 | 14.71 |
| 15 | 5dceca129747e92ff8ef7a997dc4f8ca | FutureData | Germany | 324 | 345 | 112085.63 | 4.06 |


### 9. 6. DELIVERY PERFORMANCE (On-Time vs Late, Cross-Border Routes & Reviews)

| delivery_status | order_count | share_pct | avg_delivery_days | median_delivery_days | avg_review_score |
| --- | --- | --- | --- | --- | --- |
| on_time | 89936 | 93.23 | 10.97 | 10.0 | 4.29 |
| late_delivery | 6534 | 6.77 | 34.07 | 31.5 | 2.27 |


### 10. Top Cross-Border & Domestic Delivery Routes (minimum 100 orders)

| seller_country | customer_country | total_orders | late_delivery_pct | avg_delivery_days |
| --- | --- | --- | --- | --- |
| Germany | Germany | 30833 | 4.63 | 7.9 |
| Germany | France | 8185 | 14.07 | 16.23 |
| Germany | Netherlands | 7467 | 5.26 | 12.32 |
| Germany | Belgium | 3611 | 6.59 | 16.16 |
| Germany | Austria | 3129 | 4.41 | 12.74 |
| Austria | Germany | 2959 | 3.04 | 11.11 |
| Netherlands | Germany | 2578 | 3.53 | 10.85 |
| Germany | Switzerland | 2338 | 9.5 | 15.81 |
| Germany | United Kingdom | 2315 | 12.83 | 19.79 |
| Netherlands | Netherlands | 1538 | 2.54 | 8.65 |
| Germany | Czechia | 1467 | 12.27 | 15.77 |
| Germany | Italy | 1428 | 7.42 | 16.0 |
| Germany | Poland | 1385 | 6.43 | 13.23 |
| France | Germany | 1340 | 7.69 | 11.72 |
| Switzerland | Germany | 1331 | 3.61 | 12.0 |

