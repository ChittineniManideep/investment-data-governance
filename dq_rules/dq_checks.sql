-- =====================================================================
-- Static-data DQ checks (DQ-001 to DQ-006, DQ-011 to DQ-013)
-- Written for security_master.csv / fund_static.csv loaded into any
-- standard SQL engine (tested logic against pandas equivalents; portable
-- to Snowflake/SQL Server syntax with minor function-name changes)
-- =====================================================================

-- #1 (DQ-001): ISIN format validity — 12 chars, 2-letter country prefix
SELECT security_id, isin
FROM security_master
WHERE LENGTH(isin) != 12
   OR isin NOT LIKE '[A-Z][A-Z]%';

-- #2 (DQ-002): ISIN uniqueness
SELECT isin, COUNT(*) AS occurrences
FROM security_master
GROUP BY isin
HAVING COUNT(*) > 1;

-- #3 (DQ-003): security_name completeness
SELECT security_id
FROM security_master
WHERE security_name IS NULL OR TRIM(security_name) = '';

-- #4 (DQ-004): base_currency validity against ISO 4217 reference list
SELECT s.security_id, s.base_currency
FROM security_master s
LEFT JOIN iso4217_currency_reference c ON s.base_currency = c.currency_code
WHERE c.currency_code IS NULL;

-- #5 (DQ-005): maturity_date required for bonds, null otherwise
SELECT security_id, asset_class, maturity_date
FROM security_master
WHERE (asset_class LIKE '%Bond%' AND (maturity_date IS NULL OR maturity_date = ''))
   OR (asset_class NOT LIKE '%Bond%' AND maturity_date IS NOT NULL AND maturity_date != '');

-- #6 (DQ-006): coupon_rate sanity bound for bonds
SELECT security_id, coupon_rate
FROM security_master
WHERE asset_class LIKE '%Bond%'
  AND (coupon_rate < 0 OR coupon_rate > 25);

-- #7 (DQ-011): fund ISIN uniqueness
SELECT fund_isin, COUNT(*) AS occurrences
FROM fund_static
GROUP BY fund_isin
HAVING COUNT(*) > 1;

-- #8 (DQ-012): nav_frequency domain validity
SELECT fund_id, nav_frequency
FROM fund_static
WHERE nav_frequency NOT IN ('Daily', 'Weekly', 'Monthly');

-- #9 (DQ-013): suspended securities should have no price rows after suspension
-- (assumes a suspension_date column on security_master in a fuller build —
--  documented here as the check design even though this sample dataset
--  models suspension as a point-in-time flag rather than a dated event)
SELECT p.security_id, p.trade_date, p.price
FROM feed_internal p
INNER JOIN security_master s ON p.security_id = s.security_id
WHERE s.listing_status = 'suspended';
