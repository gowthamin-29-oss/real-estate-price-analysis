from pathlib import Path
import sqlite3
from flask import Flask, render_template, jsonify

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "real_estate.db"
CHART_DIR = ROOT / "visualizations"

app = Flask(__name__, template_folder="../frontend/templates", static_folder="../frontend/static")

def query(sql, params=()):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(sql, params).fetchall()]

@app.route("/")
def home():
    if not DB_PATH.exists():
        return "Database not found. Run: python preprocessing/clean_data.py", 500
    stats = query("""SELECT COUNT(*) AS total,
                     ROUND(AVG(price_inr),0) AS avg_price,
                     ROUND(AVG(area_sqft),0) AS avg_area,
                     COUNT(DISTINCT city) AS cities
                     FROM properties""")[0]
    city_data = query("""SELECT city, ROUND(AVG(price_inr),0) AS avg_price
                         FROM properties GROUP BY city ORDER BY avg_price DESC""")
    type_data = query("""SELECT property_type, COUNT(*) AS total
                         FROM properties GROUP BY property_type ORDER BY total DESC""")
    bedroom_data = query("""SELECT bedrooms, ROUND(AVG(price_inr),0) AS avg_price, COUNT(*) AS total
                            FROM properties GROUP BY bedrooms ORDER BY bedrooms""")
    top_locations = query("""SELECT city, location, ROUND(AVG(price_inr),0) AS avg_price, COUNT(*) AS total
                             FROM properties GROUP BY city, location ORDER BY avg_price DESC LIMIT 8""")
    charts = ["avg_price_by_city.png", "area_vs_price.png",
              "price_by_bedrooms.png", "property_type_distribution.png"]
    chart_exists = all((CHART_DIR / c).exists() for c in charts)
    return render_template("index.html", stats=stats, city_data=city_data,
                           type_data=type_data, bedroom_data=bedroom_data,
                           top_locations=top_locations, charts=charts,
                           chart_exists=chart_exists)

@app.route("/api/properties")
def properties_api():
    return jsonify(query("""SELECT property_id, city, location, area_sqft, bedrooms,
                            property_type, price_inr, price_per_sqft
                            FROM properties LIMIT 100"""))

if __name__ == "__main__":
    if not DB_PATH.exists():
        raise SystemExit("Database missing. Run python preprocessing/clean_data.py first.")
    app.run(debug=True)
