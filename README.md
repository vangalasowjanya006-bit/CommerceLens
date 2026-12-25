# CommerceLens

**E-Commerce Business Analytics**

CommerceLens is an end-to-end e-commerce analytics project that analyzes 99,441 marketplace orders to understand sales performance, customer behaviour, product performance and delivery operations.

The project combines Python for data preparation and analysis, PostgreSQL for data storage and SQL analysis, and Power BI for interactive business reporting.

## Project Overview

E-commerce businesses generate large amounts of data through orders, customers, payments, products and deliveries. Understanding this data helps businesses identify sales trends, improve customer retention and monitor operational performance.

CommerceLens processes eight raw marketplace CSV files and turns them into structured data that can be analyzed using Python and SQL and explored through Power BI dashboards.

The project focuses on four main areas:

- **Sales Performance:** Understand revenue trends, order volume and payment patterns.
- **Customer Analytics:** Study purchasing behaviour and identify valuable customer segments.
- **Product and Seller Performance:** Analyze product categories, seller contribution and performance.
- **Delivery Performance:** Evaluate delivery times, delays and their impact on customer reviews.

## Key Metrics

| Metric | Result |
|---|---:|
| Total Orders | 99,441 |
| Non-Canceled Orders | 98,816 |
| Non-Canceled Revenue | €15,865,616.52 |
| Average Order Value | €160.56 |
| Segmented Active Buyers | 95,560 |
| Customer Segments | 6 |
| SQL Analysis Queries | 10 |
| Reusable SQL Views | 4 |
| Power BI Dashboard Pages | 4 |
| DAX Measures | 31 |
| Average Delivery Time | 12.53 days |
| Late Delivery Rate | 6.77% |

## Dataset

The project uses the **Fecom Inc. E-Commerce Marketplace Orders Data (CRM)** dataset, available on Kaggle.

**Dataset Source:** https://www.kaggle.com/datasets/cemeraan/fecom-inc-e-com-marketplace-orders-data-crm/data

The dataset covers September 2022 to September 2024 and contains eight CSV files:

- Orders
- Order Items
- Payments
- Reviews
- Products
- Sellers
- Customers
- Geolocations

The dataset includes 99,441 orders, 112,650 order items, 103,886 payments, 99,223 reviews, 32,951 products and 3,095 sellers.

Raw and cleaned CSV files are kept outside Git and must be downloaded separately before running the project.

## Technologies Used

**Python:** Used for data cleaning, exploratory data analysis, data validation and generating analytical reports.

**Pandas and NumPy:** Used to process, transform and analyze marketplace data.

**Matplotlib and Seaborn:** Used to create visualizations and explore patterns in the data.

**Scikit-learn:** Used for feature scaling and K-Means customer segmentation.

**PostgreSQL:** Used to store the cleaned data in a structured relational database.

**SQL:** Used for data analysis through joins, CTEs, window functions and reusable views.

**Power BI:** Used to build interactive dashboards and present business insights through DAX measures.

## Project Workflow

The project follows a complete data analytics workflow, starting with raw data and ending with interactive business dashboards.

```text
Raw Marketplace CSV Files
           |
           v
Python Data Cleaning and Validation
           |
           v
Exploratory Data Analysis
           |
           v
RFM Analysis and K-Means Segmentation
           |
           v
PostgreSQL Database
           |
           v
SQL Queries and Business Analysis
           |
           v
Power BI Dashboards
           |
           v
Business Insights
```

## Key Analysis

### Python Data Preparation and EDA

The eight CSV files are cleaned and prepared before analysis.

The data preparation process includes:

- Standardizing date and timestamp formats.
- Cleaning and deduplicating geolocation records.
- Removing customer records that cannot be linked to orders.
- Handling missing product categories.
- Cleaning review text and formatting issues.
- Checking relationships between tables to identify invalid references.

After cleaning, foreign-key validation confirmed zero orphan records across the project relationships.

Exploratory Data Analysis was then performed to understand sales trends, customer activity, product performance, seller contribution and delivery patterns. Summary metrics and visualizations were generated from the analysis.

### Customer Segmentation (RFM + K-Means)

Customer segmentation helps identify different types of buyers based on their purchasing behaviour.

CommerceLens uses **RFM analysis**:

- **Recency:** How recently a customer placed an order.
- **Frequency:** How many orders a customer placed.
- **Monetary:** How much a customer spent.

The top 0.5% of high-spending customers were identified separately as VIP Spenders. The remaining customers were grouped using K-Means clustering with five clusters.

This produced six customer segments:

| Customer Segment | Buyers | Average Spend | Revenue Share |
|---|---:|---:|---:|
| Recent High Spenders | 26,116 | €235.44 | 38.76% |
| At-Risk High Spenders | 16,152 | €281.22 | 28.63% |
| Recent Low Spenders | 27,178 | €62.32 | 10.68% |
| Dormant Low Spenders | 22,741 | €70.84 | 10.15% |
| VIP Spenders | 478 | €2,168.20 | 6.53% |
| Loyal Repeat Buyers | 2,895 | €287.88 | 5.25% |

These segments help distinguish high-value customers, repeat buyers, recently active customers and customers who may need retention attention.

### PostgreSQL and SQL

The cleaned data is loaded into a PostgreSQL database named `commercelens`.

The database uses a normalized relational structure to organize orders, customers, products, sellers, payments, reviews and delivery information.

SQL analysis is used to answer business questions such as:

- How does revenue change month by month?
- Which customers make repeat purchases?
- Which product categories generate the most revenue?
- Which sellers contribute the most sales?
- Which delivery routes experience more delays?

The project includes four reusable analytical views and ten SQL analysis queries using joins, CTEs, window functions and other SQL techniques.

### Power BI and DAX

Power BI is used to convert the analytical results into interactive dashboards.

The report connects to PostgreSQL and uses a star schema with nine active relationships and 31 DAX measures.

The dashboards provide a consolidated view of sales, customers, products, sellers and delivery performance.

## Power BI Dashboard

The Power BI report contains four analytical pages:

1. Sales Performance
2. Customer Analytics
3. Product & Seller Analytics
4. Delivery Performance

### Sales Performance

This dashboard provides an overview of marketplace sales and order activity.

It includes revenue trends, order volume, payment methods, country-wise revenue contribution, order status and year-over-year performance.

![Sales Performance Dashboard](powerbi/screenshots/01_sales_performance.png)

### Customer Analytics

This dashboard focuses on customer purchasing behaviour and segmentation.

It includes customer retention metrics, RFM segment analysis, customer and revenue comparisons, demographic information and customer country distribution.

![Customer Analytics Dashboard](powerbi/screenshots/02_customer_analytics.png)

The other two dashboard screenshots, Product & Seller Analytics and Delivery Performance, are also available in the `powerbi/screenshots/` folder.

## Business Insights

The analysis highlights several important findings:

**1. Revenue Performance**

Non-canceled revenue reached approximately €15.87 million across 98,816 orders. Revenue peaked in November 2023 at approximately €1.19 million before stabilizing between €0.98 million and €1.16 million per month during much of 2024.

Credit cards accounted for 78.44% of revenue.

**2. Customer Retention**

Approximately 96.94% of active buyers placed only one order, while the repeat buyer rate was 3.06%.

Recent High Spenders contribute 38.76% of total revenue, making customer retention an important business opportunity.

**3. Market and Product Performance**

Germany, France and the Netherlands together contribute 62.57% of total revenue.

Health & Beauty is the leading product category, generating approximately €1.26 million in revenue.

**4. Delivery Performance**

On-time deliveries account for 93.23% of orders and have an average review score of 4.29 out of 5.

Late deliveries account for 6.77% of orders and have an average review score of 2.27 out of 5.

The Germany-to-France delivery route has a late delivery rate of 14.07%.

## Project Structure

```text
CommerceLens/
│
├── data/
│   └── Dataset download instructions
│
├── notebooks/
│   └── Data cleaning, EDA and RFM analysis
│
├── scripts/
│   └── Python processing and validation scripts
│
├── sql/
│   └── Database schema and analysis queries
│
├── powerbi/
│   ├── CommerceLens_Dashboard.pbip
│   ├── CommerceLens_Dashboard.Report/
│   ├── CommerceLens_Dashboard.SemanticModel/
│   ├── CommerceLens_Theme.json
│   └── screenshots/
│
├── reports/
│   └── Analysis results and visualizations
│
├── docs/
│   └── Project documentation
│
├── config.example.py
└── requirements.txt
```

## Getting Started

### 1. Clone the Repository

```powershell
git clone https://github.com/vangalasowjanya006-bit/CommerceLens.git
cd CommerceLens
```

### 2. Install Dependencies

Create a virtual environment and install the required Python packages.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Prepare the Dataset

Download the eight CSV files from the dataset source and place them inside:

```text
data/raw/
```

### 4. Run Data Processing

Run the Python scripts in the following order:

```powershell
.venv\Scripts\python.exe scripts\data_cleaning.py
.venv\Scripts\python.exe scripts\eda_analysis.py
.venv\Scripts\python.exe scripts\rfm_segmentation.py
```

### 5. Configure PostgreSQL

Make sure PostgreSQL is installed and running.

Copy `config.example.py` to `config.py` and enter your local PostgreSQL connection details.

Then load and validate the data:

```powershell
.venv\Scripts\python.exe scripts\load_to_postgres.py
.venv\Scripts\python.exe scripts\run_sql_analysis.py
.venv\Scripts\python.exe scripts\validate_project.py
```

### 6. Open the Power BI Dashboard

Open the following file using Power BI Desktop:

```text
powerbi/CommerceLens_Dashboard.pbip
```

Connect to your local PostgreSQL database, refresh the data and explore all four dashboard pages.
