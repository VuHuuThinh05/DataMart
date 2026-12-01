-- Read-only SQL for the teacher's questions; execute on the published release.
-- K01: full dataset vs 365-day RFM, never hard-code 4.6m.
SELECT (SELECT SUM(sales_value) FROM mart.sales_detail) AS full_sales_usd,
       SUM(monetary) AS window_sales_usd,
       (SELECT SUM(sales_value) FROM mart.sales_detail)-SUM(monetary) AS outside_window_usd,
       COUNT(*) AS stable_households, MIN(as_of_day) as_of_day, MIN(window_days) window_days
FROM mart.household_rfm;
-- K02: partial weeks and observed buying population, not recruitment dates.
SELECT week_no,MIN(day) first_day,MAX(day) last_day,COUNT(DISTINCT day) observed_days,
 COUNT(DISTINCT household_key) buying_households,COUNT(DISTINCT basket_id) baskets,
 SUM(sales_value) sales_usd FROM mart.sales_detail GROUP BY week_no ORDER BY week_no;
-- K03: BasketKey is composite in this implementation. Test one-to-one mapping to source ID.
SELECT basket_id FROM dw.fact_sales GROUP BY basket_id HAVING COUNT(DISTINCT basket_key)>1;
-- K04: Income histogram counts DISTINCT stable households, not SCD versions.
SELECT income_desc,COUNT(*) household_count FROM mart.household_rfm
WHERE has_demographic GROUP BY income_desc ORDER BY income_desc;
-- K05: response denominator and observation windows.
SELECT campaign,contacted_households,responding_households,response_pct FROM mart.campaign ORDER BY campaign;
SELECT * FROM mart.campaign_phase ORDER BY campaign,start_day;
-- K06: determine whether negative axes represent actual negative sales.
SELECT MIN(sales_value) min_line_sales,COUNT(*) FILTER(WHERE sales_value<0) negative_sales_lines FROM mart.sales_detail;
SELECT product_id,SUM(sales_value) sales_usd FROM mart.sales_detail GROUP BY product_id ORDER BY sales_usd DESC LIMIT 15;
-- K07: one household, one segment, aligned population.
SELECT segment,COUNT(*) households,SUM(monetary) window_sales_usd FROM mart.household_rfm GROUP BY segment ORDER BY segment;
SELECT COUNT(*),COUNT(DISTINCT household_id) FROM mart.household_rfm;
-- K08: rules vs source row violations. Failed run messages are separate.
SELECT * FROM audit.checks WHERE run_id=(SELECT version FROM mart.release) ORDER BY severity,check_name;
SELECT r.run_id,r.status,b.*,s.filename FROM audit.runs r JOIN audit.batch_file b USING(run_id)
JOIN audit.source_file s USING(file_id) ORDER BY r.started_at,s.filename;
