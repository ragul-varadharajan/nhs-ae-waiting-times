SELECT substr(month,1,4) year, ROUND(AVG(pct_within_4h),1) avg_pct_4h, SUM(waits_12h) waits_12h
FROM national_month WHERE year >= '2015' GROUP BY 1;
SELECT substr(month,6,2) calendar_month, ROUND(AVG(pct_within_4h),1) pct_4h FROM national_month WHERE month >= '2022' GROUP BY 1;
SELECT region, ROUND(100.0*SUM(within_4h)/SUM(attendances),1) pct_4h, SUM(waits_12h) waits_12h FROM trust_month GROUP BY 1 ORDER BY 2;
WITH t AS (SELECT trust, ROUND(100.0*SUM(within_4h)/SUM(attendances),1) pct_4h, SUM(attendances) n FROM trust_month GROUP BY 1 HAVING n > 20000),
r AS (SELECT *, RANK() OVER (ORDER BY pct_4h) worst, RANK() OVER (ORDER BY pct_4h DESC) best FROM t)
SELECT trust, pct_4h, n FROM r WHERE worst <= 5 OR best <= 5 ORDER BY pct_4h;
