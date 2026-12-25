# CommerceLens – Power BI Data Model & Complete DAX Reference (31 Measures)

All 31 measures below match `powerbi/CommerceLens_Dashboard.SemanticModel/definition/tables/_Measures.tmdl` and are verified against the PostgreSQL `commercelens` analytical views and dimension tables (`public calendar`, `public vw_order_facts`, `public vw_delivery_items`, `public customer_list`, `public customer_segments`, `public products`, `public sellers_list`, `public geolocations`).

---

## 1. Star Schema Relationships

In `CommerceLens_Dashboard.SemanticModel/definition/relationships.tmdl`, the two auto-detected `customer_list -> geolocations` and `sellers_list -> geolocations` paths are excluded (`PBI_RemovedChildren`) to avoid ambiguous filter paths, leaving **9 active analytical relationships** (plus 2 Power BI auto date-table relationships on `customer_list` date columns):

| # | From Table (Source) | Source Column | To Table (Destination) | Destination Column | Cardinality | Cross-Filter Direction |
|---|---|---|---|---|---|---|
| 1 | `public vw_order_facts` | `order_date` | `public calendar` | `date` | Many to one (`*:1`) | Single |
| 2 | `public vw_delivery_items` | `order_date` | `public calendar` | `date` | Many to one (`*:1`) | Single |
| 3 | `public vw_order_facts` | `customer_geo_id` | `public geolocations` | `geolocation_id` | Many to one (`*:1`) | Single |
| 4 | `public vw_delivery_items` | `customer_geo_id` | `public geolocations` | `geolocation_id` | Many to one (`*:1`) | Single |
| 5 | `public vw_order_facts` | `subscriber_id` | `public customer_segments` | `subscriber_id` | Many to one (`*:1`) | Single |
| 6 | `public vw_delivery_items` | `subscriber_id` | `public customer_segments` | `subscriber_id` | Many to one (`*:1`) | Single |
| 7 | `public vw_order_facts` | `customer_trx_id` | `public customer_list` | `customer_trx_id` | One to one (`1:1`) | Both |
| 8 | `public vw_delivery_items` | `product_id` | `public products` | `product_id` | Many to one (`*:1`) | Single |
| 9 | `public vw_delivery_items` | `seller_id` | `public sellers_list` | `seller_id` | Many to one (`*:1`) | Single |

---

## 2. Date Sorting & Calculated Column Configuration

1. **`public calendar` (`dataCategory: Time`, `date` marked as key):**
   - `month_name` sorted by `month_number`
   - `month_short` sorted by `month_number`
   - `month_year_label` sorted by `year_month`
2. **Calculated Column in `public vw_order_facts`:**
```dax
Age Group =
SWITCH(
    TRUE(),
    [customer_age] < 25, "18-24",
    [customer_age] <= 34, "25-34",
    [customer_age] <= 44, "35-44",
    [customer_age] <= 54, "45-54",
    "55+"
)
```

---

## 3. Complete DAX Measures (`_Measures`, 31 Measures)

### Display Folder: `1. Sales` (7 Measures)
```dax
-- #1 (Format: €#,##0.00;-€#,##0.00;€#,##0.00)
Total Revenue =
CALCULATE(
    SUM('public vw_order_facts'[order_revenue]),
    'public vw_order_facts'[order_status] <> "canceled"
)

-- #2 (Format: #,##0)
Total Orders =
CALCULATE(
    DISTINCTCOUNT('public vw_order_facts'[order_id]),
    'public vw_order_facts'[order_status] <> "canceled"
)

-- #3 (Format: #,##0) — all statuses including canceled (for Order/Delivery Status donut charts)
All Orders =
DISTINCTCOUNT('public vw_order_facts'[order_id])

-- #4 (Format: €#,##0.00;-€#,##0.00;€#,##0.00)
Average Order Value (AOV) =
DIVIDE([Total Revenue], [Total Orders], 0)

-- #5 (Format: 0.00%;-0.00%;0.00%)
Cancellation Rate % =
VAR AllOrders =
    DISTINCTCOUNT('public vw_order_facts'[order_id])
VAR CanceledOrders =
    CALCULATE(
        DISTINCTCOUNT('public vw_order_facts'[order_id]),
        'public vw_order_facts'[order_status] = "canceled"
    )
RETURN
    DIVIDE(CanceledOrders, AllOrders, 0)

-- #6 (Format: €#,##0.00;-€#,##0.00;€#,##0.00)
Revenue PY =
CALCULATE(
    [Total Revenue],
    SAMEPERIODLASTYEAR('public calendar'[date])
)

-- #7 (Format: 0.0%;-0.0%;0.0%)
Revenue YoY Growth % =
DIVIDE(
    [Total Revenue] - [Revenue PY],
    [Revenue PY],
    BLANK()
)
```

### Display Folder: `2. Customer` (8 Measures)
```dax
-- #8 (Format: #,##0)
Unique Buyers =
CALCULATE(
    DISTINCTCOUNT('public vw_order_facts'[subscriber_id]),
    'public vw_order_facts'[order_status] <> "canceled"
)

-- #9 (Format: 0.00)
Orders per Customer (APC) =
DIVIDE([Total Orders], [Unique Buyers], 0)

-- #10 (Format: #,##0)
Segmented Customers =
DISTINCTCOUNT('public customer_segments'[subscriber_id])

-- #11 (Format: 0.00%;-0.00%;0.00%)
Repeat Buyer Rate % =
VAR RepeatBuyers =
    CALCULATE(
        DISTINCTCOUNT('public customer_segments'[subscriber_id]),
        'public customer_segments'[frequency] > 1
    )
RETURN
    DIVIDE(RepeatBuyers, [Segmented Customers], 0)

-- #12 (Format: €#,##0.00;-€#,##0.00;€#,##0.00)
Avg Customer Monetary =
AVERAGE('public customer_segments'[monetary])

-- #13 (Format: 0.00)
Avg Customer Recency (Days) =
AVERAGE('public customer_segments'[recency_days])

-- #14 (Format: 0.00%;-0.00%;0.00%)
Segment Customer Share % =
DIVIDE(
    [Segmented Customers],
    CALCULATE([Segmented Customers], ALL('public customer_segments')),
    0
)

-- #15 (Format: 0.00%;-0.00%;0.00%)
Segment Revenue Share % =
DIVIDE(
    SUM('public customer_segments'[monetary]),
    CALCULATE(SUM('public customer_segments'[monetary]), ALL('public customer_segments')),
    0
)
```

### Display Folder: `3. Product & Seller` (7 Measures)
```dax
-- #16 (Format: €#,##0.00;-€#,##0.00;€#,##0.00)
Item Sales Revenue =
CALCULATE(
    SUM('public vw_delivery_items'[item_price]),
    'public vw_delivery_items'[order_status] <> "canceled"
)

-- #17 (Format: #,##0)
Units Sold =
CALCULATE(
    COUNTROWS('public vw_delivery_items'),
    'public vw_delivery_items'[order_status] <> "canceled"
)

-- #18 (Format: €#,##0.00;-€#,##0.00;€#,##0.00)
Avg Item Price =
DIVIDE([Item Sales Revenue], [Units Sold], 0)

-- #19 (Format: #,##0)
Active Sellers =
CALCULATE(
    DISTINCTCOUNT('public vw_delivery_items'[seller_id]),
    'public vw_delivery_items'[order_status] <> "canceled"
)

-- #20 (Format: #,##0)
Active Categories =
CALCULATE(
    DISTINCTCOUNT('public products'[product_category_name]),
    CROSSFILTER(
        'public vw_delivery_items'[product_id],
        'public products'[product_id],
        BOTH
    )
)

-- #21 (Format: 0.00)
Avg Product Review Score =
CALCULATE(
    AVERAGE('public vw_delivery_items'[review_score]),
    'public vw_delivery_items'[order_status] <> "canceled"
)

-- #22 (Format: 0.00%;-0.00%;0.00%)
Seller Late Shipment Rate % =
VAR LateItems =
    CALCULATE(
        COUNTROWS('public vw_delivery_items'),
        'public vw_delivery_items'[order_status] <> "canceled",
        'public vw_delivery_items'[seller_delivery_status] = "late_seller"
    )
RETURN
    DIVIDE(LateItems, [Units Sold], 0)
```

### Display Folder: `4. Delivery` (9 Measures)
```dax
-- #23 (Format: #,##0)
Delivered Orders =
CALCULATE(
    DISTINCTCOUNT('public vw_order_facts'[order_id]),
    'public vw_order_facts'[order_status] = "delivered"
)

-- #24 (Format: 0.00)
Avg Delivery Days =
CALCULATE(
    AVERAGE('public vw_order_facts'[delivery_days]),
    'public vw_order_facts'[order_status] = "delivered"
)

-- #25 (Format: 0.0)
Median Delivery Days =
CALCULATE(
    MEDIAN('public vw_order_facts'[delivery_days]),
    'public vw_order_facts'[order_status] = "delivered"
)

-- #26 (Format: 0.00%;-0.00%;0.00%)
Late Delivery Rate (LDR) % =
VAR DeliveredWithDates =
    CALCULATE(
        DISTINCTCOUNT('public vw_order_facts'[order_id]),
        'public vw_order_facts'[order_status] = "delivered",
        NOT ISBLANK('public vw_order_facts'[delivery_days])
    )
VAR LateCount =
    CALCULATE(
        DISTINCTCOUNT('public vw_order_facts'[order_id]),
        'public vw_order_facts'[delivery_status] = "late_delivery"
    )
RETURN
    DIVIDE(LateCount, DeliveredWithDates, 0)

-- #27 (Format: 0.00%;-0.00%;0.00%)
On-Time Delivery Rate (ODR) % =
VAR DeliveredWithDates =
    CALCULATE(
        DISTINCTCOUNT('public vw_order_facts'[order_id]),
        'public vw_order_facts'[order_status] = "delivered",
        NOT ISBLANK('public vw_order_facts'[delivery_days])
    )
VAR OnTimeCount =
    CALCULATE(
        DISTINCTCOUNT('public vw_order_facts'[order_id]),
        'public vw_order_facts'[delivery_status] = "on_time"
    )
RETURN
    DIVIDE(OnTimeCount, DeliveredWithDates, 0)

-- #28 (Format: 0.00)
Avg Order Review Score =
AVERAGE('public vw_order_facts'[review_score])

-- #29 (Format: #,##0)
Route Delivered Orders =
CALCULATE(
    DISTINCTCOUNT('public vw_delivery_items'[order_id]),
    'public vw_delivery_items'[order_status] = "delivered"
)

-- #30 (Format: 0.00%;-0.00%;0.00%)
Route Late Delivery Rate % =
VAR RouteDeliveredWithDates =
    CALCULATE(
        DISTINCTCOUNT('public vw_delivery_items'[order_id]),
        'public vw_delivery_items'[order_status] = "delivered",
        NOT ISBLANK('public vw_delivery_items'[delivery_days])
    )
VAR RouteLate =
    CALCULATE(
        DISTINCTCOUNT('public vw_delivery_items'[order_id]),
        'public vw_delivery_items'[delivery_status] = "late_delivery"
    )
RETURN
    DIVIDE(RouteLate, RouteDeliveredWithDates, 0)

-- #31 (Format: 0.00)
Route Avg Delivery Days =
CALCULATE(
    AVERAGE('public vw_delivery_items'[delivery_days]),
    'public vw_delivery_items'[order_status] = "delivered"
)
```

---

## 4. Verified Unfiltered Validation Targets (PostgreSQL Parity)

| Group | Measure | Verified PostgreSQL Result |
|---|---|---|
| Sales | `Total Revenue` | **€15,865,616.52** |
| Sales | `Total Orders` | **98,816** |
| Sales | `All Orders` | **99,441** |
| Sales | `Average Order Value (AOV)` | **€160.56** |
| Sales | `Cancellation Rate %` | **0.63%** (`625 / 99,441`) |
| Customer | `Unique Buyers` | **95,560** |
| Customer | `Orders per Customer (APC)` | **1.03** |
| Customer | `Segmented Customers` | **95,560** |
| Customer | `Repeat Buyer Rate %` | **3.06%** (`2,924 / 95,560`) |
| Customer | `Avg Customer Monetary` | **€166.03** |
| Customer | `Avg Customer Recency (Days)` | **245.53** |
| Product & Seller | `Item Sales Revenue` | **€13,496,408.43** |
| Product & Seller | `Units Sold` | **112,108** |
| Product & Seller | `Avg Item Price` | **€120.39** |
| Product & Seller | `Active Sellers` | **3,056** |
| Product & Seller | `Active Categories` | **72** |
| Product & Seller | `Avg Product Review Score` | **4.04** |
| Product & Seller | `Seller Late Shipment Rate %` | **9.28%** |
| Delivery | `Delivered Orders` | **96,478** |
| Delivery | `Avg Delivery Days` | **12.53** |
| Delivery | `Median Delivery Days` | **10.0** |
| Delivery | `Late Delivery Rate (LDR) %` | **6.77%** |
| Delivery | `On-Time Delivery Rate (ODR) %` | **93.23%** |
| Delivery | `Avg Order Review Score` | **4.09** (`4.29` on-time / `2.27` late) |
