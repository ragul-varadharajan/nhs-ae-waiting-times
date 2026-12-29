DROP TABLE IF EXISTS national_month;
CREATE TABLE national_month AS
SELECT month || '-01' AS month, attendances, pct_within_4h, pct_within_4h_type1,
       waits_over_12h_decision_to_admit AS waits_12h
FROM raw_national WHERE month >= '2011-01';

DROP TABLE IF EXISTS trust_month;   -- major (type 1) A&E providers only, so like is compared with like
CREATE TABLE trust_month AS
SELECT month, org_name AS trust, nhs_region AS region,
       attendances_type1 AS attendances, within4h_type1 AS within_4h, dta_wait_12h_plus AS waits_12h
FROM raw_trusts WHERE attendances_type1 > 0 AND within4h_type1 IS NOT NULL;
