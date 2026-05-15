CREATE SCHEMA IF NOT EXISTS iceberg.lab
WITH (location = 's3://iceberg/warehouse/lab');

CREATE TABLE iceberg.lab.store_sales
WITH (format = 'PARQUET')
AS
SELECT
  o.business_day,
  o.store_id,
  s.region,
  o.product,
  count(*) AS order_count,
  CAST(sum(o.qty) AS BIGINT) AS total_qty,
  CAST(sum(o.qty * o.price) AS DOUBLE) AS revenue
FROM postgresql.public.orders o
JOIN postgresql.public.stores s
  ON o.store_id = s.store_id
WHERE o.business_day = DATE '2026-05-10'
GROUP BY o.business_day, o.store_id, s.region, o.product;
