-- rfm_v1: active-only percentiles; stable household identity across SCD2.
DROP MATERIALIZED VIEW IF EXISTS mart.household_rfm;
DROP FUNCTION IF EXISTS mart.rfm_at(integer,integer);
CREATE FUNCTION mart.rfm_at(p_as_of_day integer,p_window_days integer)
RETURNS TABLE(household_key bigint,cutoff_day integer,recency integer,frequency bigint,monetary numeric,
 has_demographic boolean,age_desc text,income_desc text,r_score integer,f_score integer,m_score integer,segment text,
 as_of_day integer,window_days integer,rule_version text,last_purchase_day integer,household_id bigint)
LANGUAGE SQL STABLE AS $rfm$
WITH active AS (
 SELECT household_key, p_as_of_day-MAX(day) AS recency,
 COUNT(DISTINCT basket_id) AS frequency,SUM(sales_value) AS monetary
 FROM mart.basket WHERE day BETWEEN p_as_of_day-p_window_days+1 AND p_as_of_day
 GROUP BY household_key
), scores AS (
 SELECT *,LEAST(5,1+FLOOR(5*PERCENT_RANK() OVER(ORDER BY recency DESC)))::int r_score,
 LEAST(5,1+FLOOR(5*PERCENT_RANK() OVER(ORDER BY frequency)))::int f_score,
 LEAST(5,1+FLOOR(5*PERCENT_RANK() OVER(ORDER BY monetary)))::int m_score FROM active
), households AS (SELECT DISTINCT household_key FROM mart.demographic_history),
last_purchase AS (SELECT household_key,MAX(day) last_day FROM mart.basket WHERE day<=p_as_of_day GROUP BY household_key)
SELECT h.household_key,p_as_of_day,s.recency,COALESCE(s.frequency,0),COALESCE(s.monetary,0),
 COALESCE(d.has_demographics,false),COALESCE(d.age_desc,'Chưa có thông tin'),COALESCE(d.income_desc,'Chưa có thông tin'),
 s.r_score,s.f_score,s.m_score,
 CASE WHEN s.household_key IS NULL THEN 'Inactive'
 WHEN s.r_score>=4 AND s.f_score>=4 AND s.m_score>=4 THEN 'Champions'
 WHEN s.r_score>=3 AND s.f_score>=4 THEN 'Loyal'
 WHEN s.r_score>=4 AND s.f_score=1 THEN 'New'
 WHEN s.r_score>=3 AND s.f_score>=2 THEN 'Potential'
 WHEN s.r_score<=2 AND s.f_score>=3 THEN 'At Risk'
 WHEN s.r_score=1 AND s.f_score<=2 THEN 'Lost'
 ELSE 'Hibernating' END,
 p_as_of_day,p_window_days,'rfm_v1'::text,l.last_day,h.household_key
FROM households h LEFT JOIN scores s USING(household_key) LEFT JOIN last_purchase l USING(household_key)
LEFT JOIN mart.demographic_history d ON d.household_key=h.household_key
 AND p_as_of_day>=d.effective_from_day AND (d.effective_to_day IS NULL OR p_as_of_day<d.effective_to_day)
$rfm$;
CREATE MATERIALIZED VIEW mart.household_rfm AS
SELECT * FROM mart.rfm_at((SELECT MAX(day) FROM mart.basket),365) WITH NO DATA;
CREATE UNIQUE INDEX household_rfm_identity ON mart.household_rfm(household_id);
GRANT SELECT ON ALL TABLES IN SCHEMA mart TO minimart_reader;
