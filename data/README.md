# Dataset Instructions & Attribution

> **Note for GitHub Clones:** Raw and cleaned CSV files (`data/raw/*.csv` and `data/cleaned/*.csv`) are excluded via `.gitignore` to keep the repository lightweight. Download the source CSVs from Kaggle into `data/raw/` and run the cleaning and segmentation scripts below to reproduce `data/cleaned/`.

## Source Dataset
- **Dataset:** Fecom Inc. E-Commerce Marketplace Orders Data (CRM)
- **Kaggle Link:** https://www.kaggle.com/datasets/cemeraan/fecom-inc-e-com-marketplace-orders-data-crm/data
- **Dataset License:** [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
- **Reference Implementation Attribution:** Adapted from [elizaveta-gvozdina/marketplace-analytics](https://github.com/elizaveta-gvozdina/marketplace-analytics) (MIT License).

## Folder Structure
- `data/raw/` — Original semicolon-delimited (`;`) CSV tables (8 files):
  1. `Fecom Inc Customer List.csv`
  2. `Fecom Inc Geolocations.csv`
  3. `Fecom Inc Order Items.csv`
  4. `Fecom Inc Order Payments.csv`
  5. `Fecom Inc Orders.csv`
  6. `Fecom Inc Products.csv`
  7. `Fecom Inc Sellers List.csv`
  8. `Fecom_Inc_Order_Reviews_No_Emojis.csv`
- `data/cleaned/` — Cleaned, UTF-8, ISO-date-formatted CSVs produced by `scripts/data_cleaning.py`, plus `customer_segments_export.csv` produced by `scripts/rfm_segmentation.py`.

## Reproducing the Data Pipeline
From the `CommerceLens/` directory:
```powershell
.venv\Scripts\python.exe scripts\data_cleaning.py
.venv\Scripts\python.exe scripts\rfm_segmentation.py
```
