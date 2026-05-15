INSERT INTO iceberg.lab.store_sales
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
WHERE o.business_day = DATE '2026-05-11'
GROUP BY o.business_day, o.store_id, s.region, o.product;
