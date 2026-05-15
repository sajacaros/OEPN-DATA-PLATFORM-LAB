ALTER TABLE iceberg.lab.store_sales
ADD COLUMN campaign_id VARCHAR;

INSERT INTO iceberg.lab.store_sales (
  business_day,
  store_id,
  region,
  product,
  order_count,
  total_qty,
  revenue,
  campaign_id
)
SELECT
  o.business_day,
  o.store_id,
  s.region,
  o.product,
  count(*) AS order_count,
  CAST(sum(o.qty) AS BIGINT) AS total_qty,
  CAST(sum(o.qty * o.price) AS DOUBLE) AS revenue,
  'spring-promo' AS campaign_id
FROM postgresql.public.orders o
JOIN postgresql.public.stores s
  ON o.store_id = s.store_id
WHERE o.business_day = DATE '2026-05-12'
GROUP BY o.business_day, o.store_id, s.region, o.product;
