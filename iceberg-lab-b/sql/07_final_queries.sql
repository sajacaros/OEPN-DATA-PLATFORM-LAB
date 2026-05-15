SELECT business_day, region, count(*) AS product_groups, round(sum(revenue), 2) AS revenue
FROM iceberg.lab.store_sales
GROUP BY business_day, region
ORDER BY business_day, region;

SELECT committed_at, snapshot_id, operation
FROM iceberg.lab."store_sales$snapshots"
ORDER BY committed_at;
