/*
================================================================================
  CommerceLens - Geolocation Surrogate Key Normalization (3NF)
================================================================================
  Adds a BIGSERIAL surrogate key (geolocation_id) to geolocations and links
  customer_list and sellers_list cleanly using exact (postal_code, city) match.
  Fixes the reference implementation bug that matched on (city, country) alone.
*/

BEGIN;

ALTER TABLE geolocations
    DROP CONSTRAINT geolocations_pkey CASCADE;

ALTER TABLE geolocations
    ADD COLUMN geolocation_id BIGSERIAL PRIMARY KEY,
    ADD COLUMN geo_country_code CHAR(2);

-- Populate ISO 2-letter country code from both customers and sellers
UPDATE geolocations g
SET geo_country_code = src.country_code
FROM (
    SELECT LOWER(TRIM(customer_country)) AS country_name,
           MAX(customer_country_code) AS country_code
    FROM customer_list
    WHERE customer_country_code IS NOT NULL
    GROUP BY LOWER(TRIM(customer_country))
    UNION
    SELECT LOWER(TRIM(seller_country)) AS country_name,
           MAX(country_code) AS country_code
    FROM sellers_list
    WHERE country_code IS NOT NULL
    GROUP BY LOWER(TRIM(seller_country))
) src
WHERE LOWER(TRIM(g.geo_country)) = src.country_name
  AND g.geo_country_code IS NULL;

-- Add foreign key columns to customer_list and sellers_list
ALTER TABLE customer_list ADD COLUMN geolocation_id BIGINT;
ALTER TABLE sellers_list ADD COLUMN geolocation_id BIGINT;

-- Exact match on (postal_code, LOWER(TRIM(city)))
UPDATE customer_list cl
SET geolocation_id = g.geolocation_id
FROM geolocations g
WHERE TRIM(cl.customer_postal_code) = TRIM(g.geo_postal_code)
  AND LOWER(TRIM(cl.customer_city)) = LOWER(TRIM(g.geolocation_city));

UPDATE sellers_list sl
SET geolocation_id = g.geolocation_id
FROM geolocations g
WHERE TRIM(sl.seller_postal_code) = TRIM(g.geo_postal_code)
  AND LOWER(TRIM(sl.seller_city)) = LOWER(TRIM(g.geolocation_city));

-- Verify zero unmapped records before dropping redundant columns
DO $$
DECLARE
    missing_cust INTEGER;
    missing_sell INTEGER;
BEGIN
    SELECT COUNT(*) INTO missing_cust FROM customer_list WHERE geolocation_id IS NULL;
    SELECT COUNT(*) INTO missing_sell FROM sellers_list WHERE geolocation_id IS NULL;
    IF missing_cust > 0 OR missing_sell > 0 THEN
        RAISE EXCEPTION 'Normalization failed: missing_cust=%, missing_sell=%', missing_cust, missing_sell;
    END IF;
END $$;

ALTER TABLE customer_list
    ALTER COLUMN geolocation_id SET NOT NULL,
    DROP COLUMN customer_postal_code,
    DROP COLUMN customer_city,
    DROP COLUMN customer_country_code,
    DROP COLUMN customer_country,
    ADD CONSTRAINT fk_customer_geo FOREIGN KEY (geolocation_id) REFERENCES geolocations (geolocation_id);

ALTER TABLE sellers_list
    ALTER COLUMN geolocation_id SET NOT NULL,
    DROP COLUMN seller_postal_code,
    DROP COLUMN seller_city,
    DROP COLUMN country_code,
    DROP COLUMN seller_country,
    ADD CONSTRAINT fk_seller_geo FOREIGN KEY (geolocation_id) REFERENCES geolocations (geolocation_id);

CREATE INDEX idx_customer_geo_id ON customer_list (geolocation_id);
CREATE INDEX idx_seller_geo_id ON sellers_list (geolocation_id);

COMMIT;
