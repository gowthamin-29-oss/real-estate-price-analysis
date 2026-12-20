-- Run with SQLite against database/real_estate.db

-- 1. Average property price by city
SELECT city, ROUND(AVG(price_inr), 2) AS average_price
FROM properties GROUP BY city ORDER BY average_price DESC;

-- 2. Average price by property type
SELECT property_type, ROUND(AVG(price_inr), 2) AS average_price
FROM properties GROUP BY property_type ORDER BY average_price DESC;

-- 3. Average price by number of bedrooms
SELECT bedrooms, ROUND(AVG(price_inr), 2) AS average_price, COUNT(*) AS property_count
FROM properties GROUP BY bedrooms ORDER BY bedrooms;

-- 4. Top 10 localities by average price
SELECT city, location, ROUND(AVG(price_inr), 2) AS average_price, COUNT(*) AS listings
FROM properties GROUP BY city, location
HAVING COUNT(*) >= 2 ORDER BY average_price DESC LIMIT 10;

-- 5. Average price per square foot by city
SELECT city, ROUND(AVG(price_per_sqft), 2) AS avg_price_per_sqft
FROM properties GROUP BY city ORDER BY avg_price_per_sqft DESC;

-- 6. Property count and average area by city
SELECT city, COUNT(*) AS property_count, ROUND(AVG(area_sqft), 1) AS average_area
FROM properties GROUP BY city ORDER BY property_count DESC;
