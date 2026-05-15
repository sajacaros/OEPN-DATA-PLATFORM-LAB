# Open Data Platform Lab — 시나리오 B (Trino + Iceberg + PostgreSQL)

오픈소스로 엔터프라이즈 데이터 플랫폼의 핵심 구조를 이해하기 위한 작은 실습.

시나리오 A가 Iceberg 파일 구조와 스냅샷을 PyIceberg로 직접 만져보는 실습이었다면,
시나리오 B는 **원천 운영 DB → Trino 연합 조회 → Iceberg 데이터 제품 → DuckDB 외부 조회** 흐름을 만든다.

## 아키텍처

```text
PostgreSQL
  ├─ ops_source
  │    └─ 원천 운영 데이터: stores, orders
  │
  └─ iceberg_catalog
       └─ Iceberg JDBC catalog metadata pointer

MinIO
  └─ s3://iceberg/warehouse/
       └─ Iceberg metadata + Parquet data files

Trino
  ├─ postgresql catalog  -> ops_source 조회
  ├─ catalogdb catalog   -> iceberg_catalog 내부 관찰
  └─ iceberg catalog     -> Iceberg table 생성/쓰기/조회

DuckDB
  └─ Trino가 만든 같은 Iceberg table을 S3/MinIO에서 직접 읽음
```

## 플랫폼 관점

| 실습 요소 | 플랫폼 감각 |
|---|---|
| PostgreSQL `ops_source` | 운영 시스템/원천 데이터 연결 |
| Trino `postgresql` catalog | 원천 시스템을 federated query로 읽기 |
| Iceberg `store_sales` | 표준화된 데이터 제품(data product) |
| PostgreSQL `iceberg_catalog` | 데이터 자산의 카탈로그/metadata pointer |
| MinIO warehouse | 실제 데이터와 Iceberg metadata 저장소 |
| DuckDB | 다른 compute engine도 같은 표준 테이블을 읽음 |

## 준비

필요한 것:

- Docker + Docker Compose
- Python 3.12+
- DuckDB Python package (`step8_duckdb_read.py`용)

```bash
cd iceberg-lab-b
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 실행 순서

```bash
python step1_start.py                  # postgres, minio, trino 기동
python step2_query_source.py           # Trino로 PostgreSQL 원천 데이터 조회
python step3_create_data_product.py    # day1 원천 데이터로 Iceberg 데이터 제품 생성
python step4_snapshots_and_catalog.py  # Iceberg snapshot + PostgreSQL catalog pointer 확인
python step5_append_day2.py            # day2 원천 데이터를 Iceberg에 append
python step6_schema_evolution_day3.py  # campaign_id 컬럼 추가 + day3 append
python step7_postgres_catalog.py       # PostgreSQL catalog DB와 Iceberg snapshot 재확인
python step8_duckdb_read.py            # DuckDB로 Trino가 만든 Iceberg table 읽기
```

정리:

```bash
python step9_reset.py
```

## 각 step에서 배우는 것

| step | 장면 | 학습 포인트 |
|---|---|---|
| 1 | Docker 서비스 기동 | 데이터 플랫폼은 DB 하나가 아니라 catalog/compute/storage 조합 |
| 2 | Trino로 PostgreSQL 조회 | Any Data: 운영 DB를 query engine에 연결 |
| 3 | Iceberg 데이터 제품 생성 | 원천 데이터를 표준 table format으로 제품화 |
| 4 | snapshot/catalog 확인 | PostgreSQL catalog에는 실제 rows가 아니라 metadata pointer가 있음 |
| 5 | day2 append | 쓰기마다 Iceberg snapshot이 생김 |
| 6 | schema evolution | 데이터 제품 스키마가 진화해도 옛 파일은 유지 |
| 7 | catalog DB 관찰 | catalog layer와 storage layer 분리 |
| 8 | DuckDB 조회 | Any Compute: Trino가 쓴 table을 DuckDB가 같은 Iceberg metadata로 읽음 |

## 주요 URL

- Trino: <http://localhost:18080>
- MinIO Console: <http://localhost:9001> (`minioadmin` / `minioadmin`)
- PostgreSQL host port: `localhost:5433`

## 만들어지는 것

PostgreSQL `ops_source`:

- `stores`
- `orders`

PostgreSQL `iceberg_catalog`:

- Iceberg JDBC catalog가 사용하는 catalog metadata table
- `iceberg_tables`에는 현재 table metadata file pointer가 들어간다
- `iceberg_namespace_properties`에는 schema/namespace 속성이 들어간다

MinIO:

- bucket: `iceberg`
- warehouse: `s3://iceberg/warehouse/lab/store_sales-<uuid>`
- Iceberg `metadata/*.metadata.json`
- Iceberg manifest Avro files
- Parquet data files

## 함정 노트

- PostgreSQL은 두 역할을 가진다. `ops_source`는 원천 데이터 DB이고, `iceberg_catalog`는 Iceberg catalog backend다.
- Trino JDBC catalog는 metadata table이 미리 있어야 하므로 `postgres/init/03_init_iceberg_jdbc_catalog.sql`에서 초기화한다.
- Iceberg catalog는 실제 데이터를 저장하지 않는다. 실제 data/metadata files는 MinIO warehouse에 있다.
- `step3`, `step5`, `step6`은 이미 처리된 demo day가 있으면 append를 건너뛰도록 구성했다.
- DuckDB는 table 내용을 읽을 때 PostgreSQL catalog를 사용하지 않고 S3 warehouse의 Iceberg metadata를 직접 읽는다.
- 이 데모의 `step8_duckdb_read.py`는 Trino가 만든 UUID 포함 table root를 찾기 위해 먼저 catalog pointer를 조회한 뒤 DuckDB에 실제 S3 경로를 넘긴다.

## 공식 문서 기준

- Trino Iceberg connector는 JDBC catalog를 지원한다.
- Trino PostgreSQL connector는 PostgreSQL 원천 DB를 catalog로 연결한다.
- Trino S3 file system support는 MinIO 같은 S3-compatible storage를 지원한다.
- Iceberg JDBC catalog는 관계형 DB 테이블로 Iceberg table metadata를 관리한다.
