SELECT
  o.business_day,
  o.order_id,
  s.region,
  s.store_name,
  o.product,
  o.qty,
  o.price
FROM postgresql.public.orders o
JOIN postgresql.public.stores s
  ON o.store_id = s.store_id
ORDER BY o.order_id;
