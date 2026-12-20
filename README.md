# Real Estate Price Analysis — Team 18

This is a runnable starter project for the FDE mini-project. It includes:
- CSV dataset (synthetic demonstration data; replace it with a real Kaggle dataset before final submission)
- Data cleaning (missing values, duplicates, outlier capping, inconsistent text, categorical encoding)
- Four Matplotlib visualizations
- SQLite database creation
- Five SQL insight queries
- Flask backend and HTML/CSS dashboard

## 1. Setup (Windows / VS Code)

Open this folder in VS Code. In the terminal run:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python preprocessing/clean_data.py
python backend/app.py
```

Open the URL printed in the terminal (normally http://127.0.0.1:5000).

## 2. Dataset

The pipeline currently reads `Real Estate Data V21.csv` from the project root. It maps
the source columns `Property Title`, `Price`, `Location`, and `Total_Area` into the
clean schema. The included `dataset/real_estate_demo.csv` is synthetic demonstration
data, not actual market data.

To use another CSV, update `INPUT_CSV` and its column mapping in
`preprocessing/clean_data.py`. The cleaner also accepts files already using
`city`, `location`, `area_sqft`, `bedrooms`, `property_type`, and `price_inr`.

## 3. Run pipeline

Run `python preprocessing/clean_data.py` whenever the dataset changes. It:
1. Standardizes column text and categories.
2. Removes duplicate rows and duplicate property IDs.
3. Fills missing numeric and categorical values.
4. Removes invalid non-positive area/price rows.
5. Caps numeric outliers using the IQR method.
6. Encodes property type into `property_type_code`.
7. Saves `dataset/real_estate_clean.csv`, `database/real_estate.db`, and chart images under `visualizations/`.

## 4. SQL

Run `sql/queries.sql` using SQLite or DB Browser for SQLite. The Flask dashboard also executes the insight queries and displays their results.

## 5. Project report / viva

Explain that the pipeline loads, cleans, analyzes, stores, and serves property data. Do not claim the demo records are actual market listings. For final evaluation, use a real source dataset and mention its Kaggle URL, download date, license, and original record count.
