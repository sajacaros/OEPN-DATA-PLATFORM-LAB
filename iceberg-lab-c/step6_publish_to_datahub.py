"""Publish Scenario C datasets, ontology mappings, and lineage to DataHub."""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any

from scripts.trino_client import ensure_action_table, wait_for_trino


DATAHUB_GMS_URL = os.environ.get("DATAHUB_GMS_URL", "http://localhost:8080").rstrip("/")
DATAHUB_TOKEN = os.environ.get("DATAHUB_TOKEN") or None
ACTOR = "urn:li:corpuser:open-data-platform-lab"


@dataclass(frozen=True)
class Field:
    name: str
    native_type: str
    logical_type: str
    description: str


@dataclass(frozen=True)
class DatasetSpec:
    platform: str
    name: str
    description: str
    ontology_object: str
    fields: list[Field]
    custom_properties: dict[str, str]


def load_datahub_sdk() -> dict[str, Any]:
    try:
        from datahub.emitter import mce_builder as builder
        from datahub.emitter.mcp import MetadataChangeProposalWrapper
        from datahub.emitter.rest_emitter import DatahubRestEmitter
        from datahub.metadata.schema_classes import (
            AuditStampClass,
            DateTypeClass,
            DatasetLineageTypeClass,
            DatasetPropertiesClass,
            NumberTypeClass,
            OtherSchemaClass,
            SchemaFieldClass,
            SchemaFieldDataTypeClass,
            SchemaMetadataClass,
            StringTypeClass,
            TimeTypeClass,
            UpstreamClass,
            UpstreamLineageClass,
        )
    except ImportError as exc:
        raise RuntimeError(
            "DataHub SDK is not installed. Run `pip install -r requirements.txt` inside iceberg-lab-c/."
        ) from exc

    return locals()


def type_class(logical_type: str, sdk: dict[str, Any]) -> Any:
    if logical_type == "number":
        return sdk["NumberTypeClass"]()
    if logical_type == "date":
        return sdk["DateTypeClass"]()
    if logical_type == "time":
        return sdk["TimeTypeClass"]()
    return sdk["StringTypeClass"]()


def dataset_specs() -> list[DatasetSpec]:
    return [
        DatasetSpec(
            platform="postgres",
            name="ops_source.public.stores",
            description="Operational source table for store master data.",
            ontology_object="Store",
            custom_properties={
                "scenario": "C",
                "ontology.object": "Store",
                "system.role": "source-system",
            },
            fields=[
                Field("store_id", "INTEGER", "number", "Store primary key."),
                Field("region", "TEXT", "string", "Operating region."),
                Field("store_name", "TEXT", "string", "Human-readable store name."),
            ],
        ),
        DatasetSpec(
            platform="postgres",
            name="ops_source.public.orders",
            description="Operational source table for raw order events.",
            ontology_object="Order",
            custom_properties={
                "scenario": "B/C",
                "ontology.object": "Order",
                "system.role": "source-system",
            },
            fields=[
                Field("order_id", "BIGINT", "number", "Order primary key."),
                Field("business_day", "DATE", "date", "Business date for the order."),
                Field("store_id", "INTEGER", "number", "Store foreign key."),
                Field("product", "TEXT", "string", "Product name."),
                Field("qty", "INTEGER", "number", "Quantity ordered."),
                Field("price", "DOUBLE PRECISION", "number", "Unit price."),
                Field("ordered_at", "TIMESTAMP", "time", "Order timestamp."),
            ],
        ),
        DatasetSpec(
            platform="iceberg",
            name="lab.store_sales",
            description="Iceberg data product created from operational orders and stores.",
            ontology_object="DailyStoreSales",
            custom_properties={
                "scenario": "B/C",
                "ontology.object": "DailyStoreSales",
                "system.role": "data-product",
            },
            fields=[
                Field("business_day", "DATE", "date", "Business day of the aggregate."),
                Field("store_id", "INTEGER", "number", "Store key."),
                Field("region", "VARCHAR", "string", "Store region."),
                Field("product", "VARCHAR", "string", "Product name."),
                Field("order_count", "BIGINT", "number", "Number of orders in the aggregate."),
                Field("total_qty", "BIGINT", "number", "Total quantity sold."),
                Field("revenue", "DOUBLE", "number", "Revenue for the store/product/day."),
                Field("campaign_id", "VARCHAR", "string", "Optional campaign identifier added by schema evolution."),
            ],
        ),
        DatasetSpec(
            platform="postgres",
            name="ops_source.public.store_action_log",
            description="Operational write-back table populated by the Mini Ontology action loop.",
            ontology_object="StoreAction",
            custom_properties={
                "scenario": "C",
                "ontology.object": "StoreAction",
                "system.role": "write-back",
                "action.name": "flag_low_revenue_store",
            },
            fields=[
                Field("action_id", "VARCHAR", "string", "Stable action identifier."),
                Field("created_at", "TIMESTAMP", "time", "Action creation timestamp."),
                Field("store_id", "INTEGER", "number", "Store key."),
                Field("action_type", "VARCHAR", "string", "Action type."),
                Field("reason", "VARCHAR", "string", "Human-readable reason for the action."),
                Field("status", "VARCHAR", "string", "Action status."),
            ],
        ),
    ]


def emit_dataset(spec: DatasetSpec, emitter: Any, sdk: dict[str, Any]) -> str:
    builder = sdk["builder"]
    urn = builder.make_dataset_urn(platform=spec.platform, name=spec.name, env="DEV")
    now_ms = int(time.time() * 1000)
    audit_stamp = sdk["AuditStampClass"](time=now_ms, actor=ACTOR)

    properties = sdk["DatasetPropertiesClass"](
        description=spec.description,
        customProperties={
            **spec.custom_properties,
            "lab": "open-data-platform-lab",
            "ontology.mapping": f"{spec.ontology_object} -> {spec.platform}:{spec.name}",
        },
    )
    emitter.emit(sdk["MetadataChangeProposalWrapper"](entityUrn=urn, aspect=properties))

    schema_fields = [
        sdk["SchemaFieldClass"](
            fieldPath=field.name,
            type=sdk["SchemaFieldDataTypeClass"](type=type_class(field.logical_type, sdk)),
            nativeDataType=field.native_type,
            description=field.description,
            lastModified=audit_stamp,
        )
        for field in spec.fields
    ]
    raw_schema = json.dumps(
        [{"name": field.name, "type": field.native_type, "description": field.description} for field in spec.fields],
        ensure_ascii=False,
        indent=2,
    )
    schema = sdk["SchemaMetadataClass"](
        schemaName=spec.name,
        platform=builder.make_data_platform_urn(spec.platform),
        version=0,
        hash="",
        platformSchema=sdk["OtherSchemaClass"](rawSchema=raw_schema),
        fields=schema_fields,
        lastModified=audit_stamp,
    )
    emitter.emit(sdk["MetadataChangeProposalWrapper"](entityUrn=urn, aspect=schema))
    print(f"published dataset: {urn}")
    return urn


def emit_lineage(downstream: str, upstreams: list[str], emitter: Any, sdk: dict[str, Any]) -> None:
    upstream_lineage = sdk["UpstreamLineageClass"](
        upstreams=[
            sdk["UpstreamClass"](dataset=upstream, type=sdk["DatasetLineageTypeClass"].TRANSFORMED)
            for upstream in upstreams
        ]
    )
    emitter.emit(sdk["MetadataChangeProposalWrapper"](entityUrn=downstream, aspect=upstream_lineage))
    print(f"published lineage: {', '.join(upstreams)} -> {downstream}")


def main() -> None:
    wait_for_trino()
    ensure_action_table()
    sdk = load_datahub_sdk()
    emitter = sdk["DatahubRestEmitter"](gms_server=DATAHUB_GMS_URL, token=DATAHUB_TOKEN)

    urns = {spec.name: emit_dataset(spec, emitter, sdk) for spec in dataset_specs()}
    emit_lineage(
        downstream=urns["lab.store_sales"],
        upstreams=[urns["ops_source.public.orders"], urns["ops_source.public.stores"]],
        emitter=emitter,
        sdk=sdk,
    )
    emit_lineage(
        downstream=urns["ops_source.public.store_action_log"],
        upstreams=[urns["lab.store_sales"], urns["ops_source.public.stores"]],
        emitter=emitter,
        sdk=sdk,
    )

    print(f"\nDataHub GMS: {DATAHUB_GMS_URL}")
    print("Open the DataHub UI and search for: store_sales, stores, orders, or store_action_log")


if __name__ == "__main__":
    main()

