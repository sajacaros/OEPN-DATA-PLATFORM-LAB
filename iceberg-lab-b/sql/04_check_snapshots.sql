SELECT committed_at, snapshot_id, operation, summary
FROM iceberg.lab."store_sales$snapshots"
ORDER BY committed_at;

SHOW TABLES FROM catalogdb.public;

SELECT catalog_name, table_namespace, table_name, metadata_location
FROM catalogdb.public.iceberg_tables
ORDER BY table_namespace, table_name;
