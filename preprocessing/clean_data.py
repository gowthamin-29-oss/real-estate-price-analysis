from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
INPUT_CSV = ROOT / "dataset" / "Real_Estate_Original.csv"
CLEAN_CSV = ROOT / "dataset" / "real_estate_clean.csv"
DB_PATH = ROOT / "database" / "real_estate.db"
CHART_DIR = ROOT / "visualizations"
CHART_DIR.mkdir(exist_ok=True)
DB_PATH.parent.mkdir(exist_ok=True)

df = pd.read_csv(INPUT_CSV)
df.columns = df.columns.str.strip().str.lower()

required = ["city", "location", "area_sqft", "bedrooms", "property_type", "price_inr"]
missing_cols = [c for c in required if c not in df.columns]
if missing_cols:
    source_columns = {"property title", "price", "location", "total_area"}
    if source_columns.issubset(df.columns):
        title = df["property title"].fillna("").astype("string")
        raw_location = df["location"].fillna("").astype("string")
        location_parts = raw_location.str.rsplit(",", n=1, expand=True)
        if location_parts.shape[1] != 2 or location_parts[1].str.strip().eq("").any():
            raise ValueError("Could not split every source Location into locality and city.")

        price_parts = (
            df["price"].astype("string").str.replace(",", "", regex=False)
            .str.extract(r"([\d.]+)\s*([A-Za-z]*)")
        )
        units = price_parts[1].fillna("").str.lower()
        multipliers = {
            "cr": 10_000_000, "crore": 10_000_000,
            "l": 100_000, "lac": 100_000, "lacs": 100_000,
            "lakh": 100_000, "lakhs": 100_000, "k": 1_000,
        }
        unknown_units = sorted(set(units) - set(multipliers) - {""})
        if unknown_units:
            raise ValueError(f"Unrecognized price units in source CSV: {unknown_units}")

        bedrooms = title.str.extract(r"(?i)(\d+)\s*\+?\s*(?:BHK|RK)\b")[0]
        bedrooms = pd.to_numeric(bedrooms, errors="coerce")
        bedrooms = bedrooms.mask(title.str.contains(r"(?i)\bStudio\b", regex=True), 1)

        property_type = pd.Series("Apartment", index=df.index, dtype="string")
        property_type = property_type.mask(
            title.str.contains("Independent House", case=False, regex=False),
            "Independent House",
        )
        property_type = property_type.mask(
            title.str.contains(r"\bVilla\b", case=False, regex=True),
            "Villa",
        )

        df = pd.DataFrame({
            "city": location_parts[1].str.strip(),
            "location": location_parts[0].str.strip(),
            "area_sqft": df["total_area"],
            "bedrooms": bedrooms,
            "property_type": property_type,
            "price_inr": (
                pd.to_numeric(price_parts[0], errors="coerce")
                * units.map(multipliers)
            ),
        })
    else:
        raise ValueError(
            f"Dataset is missing required columns: {missing_cols}. "
            "The uploaded V21 format also requires Property Title, Price, "
            "Location, and Total_Area."
        )

if "property_id" not in df.columns:
    df.insert(0, "property_id", range(1, len(df) + 1))

# Standardize text and inconsistent category formatting.
for col in ["city", "location", "property_type"]:
    df[col] = df[col].astype("string").str.strip().str.title()

# Convert numeric columns; invalid values become missing.
for col in ["area_sqft", "bedrooms", "price_inr"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove exact duplicates and duplicate IDs.
df = df.drop_duplicates()
df = df.drop_duplicates(subset=["property_id"], keep="first")

# Fill missing numeric values with median and text with mode.
for col in ["area_sqft", "bedrooms", "price_inr"]:
    df[col] = df[col].fillna(df[col].median())
for col in ["city", "location", "property_type"]:
    mode = df[col].mode(dropna=True)
    df[col] = df[col].fillna(mode.iloc[0] if not mode.empty else "Unknown")

# Remove impossible records.
df = df[(df["area_sqft"] > 0) & (df["price_inr"] > 0) & (df["bedrooms"] > 0)].copy()

# IQR-based outlier capping (winsorization) for numeric measures.
for col in ["area_sqft", "price_inr"]:
    q1, q3 = df[col].quantile([0.25, 0.75])
    iqr = q3 - q1
    if iqr > 0:
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        df[col] = df[col].clip(lower=max(0, lower), upper=upper)

df["bedrooms"] = df["bedrooms"].round().astype(int)
df["property_type_code"] = df["property_type"].astype("category").cat.codes
df["price_per_sqft"] = (df["price_inr"] / df["area_sqft"]).round(2)
df.to_csv(CLEAN_CSV, index=False)

# Store cleaned records in SQLite.
with sqlite3.connect(DB_PATH) as conn:
    df.to_sql("properties", conn, if_exists="replace", index=False)

sns.set_theme(style="whitegrid")
plt.figure(figsize=(9, 5))
(df.groupby("city")["price_inr"].mean().sort_values(ascending=False) / 100000).plot(kind="bar")
plt.title("Average Property Price by City")
plt.xlabel("City"); plt.ylabel("Average price (₹ lakh)"); plt.xticks(rotation=35, ha="right")
plt.tight_layout(); plt.savefig(CHART_DIR / "avg_price_by_city.png", dpi=140); plt.close()

plt.figure(figsize=(8, 5))
sns.scatterplot(data=df, x="area_sqft", y=df["price_inr"] / 100000, hue="property_type", alpha=.7)
plt.title("Property Area vs Price"); plt.xlabel("Area (sq. ft.)"); plt.ylabel("Price (₹ lakh)")
plt.tight_layout(); plt.savefig(CHART_DIR / "area_vs_price.png", dpi=140); plt.close()

plt.figure(figsize=(8, 5))
sns.boxplot(data=df, x="bedrooms", y=df["price_inr"] / 100000)
plt.title("Price Distribution by Number of Bedrooms")
plt.xlabel("Bedrooms"); plt.ylabel("Price (₹ lakh)")
plt.tight_layout(); plt.savefig(CHART_DIR / "price_by_bedrooms.png", dpi=140); plt.close()

plt.figure(figsize=(7, 5))
df["property_type"].value_counts().plot(kind="pie", autopct="%1.1f%%", startangle=90)
plt.title("Property Type Distribution"); plt.ylabel("")
plt.tight_layout(); plt.savefig(CHART_DIR / "property_type_distribution.png", dpi=140); plt.close()

print(f"Cleaned {len(df)} records. CSV: {CLEAN_CSV}")
print(f"SQLite database: {DB_PATH}")
print(f"Charts saved in: {CHART_DIR}")
