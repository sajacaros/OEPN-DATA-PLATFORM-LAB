# Open Data Platform Lab

Palantir Foundry/AIP의 핵심 아이디어를 오픈소스 도구로 작게 재현해 보는 실습 프로젝트입니다.

이 저장소는 특정 제품을 그대로 복제하려는 목적이 아니라, Palantir를 이해할 때 자주 등장하는 개념인 **open table format**, **catalog**, **federated query**, **data product**, **ontology**, **action loop**, **metadata lineage**를 손으로 만져 보기 위한 학습용 랩입니다.

## 시나리오

| 시나리오 | 한 문장 정의 | 디렉터리 |
|---|---|---|
| A. PyIceberg + DuckDB | 로컬 파일 기반 Iceberg 테이블을 직접 만들고, 스냅샷·시간여행·스키마/파티션 진화를 이해하는 시나리오 | `iceberg-lab/` |
| B. Trino + Iceberg + PostgreSQL | Trino로 PostgreSQL 원천 DB를 연합 조회하고, 그 결과를 Iceberg 데이터 제품으로 만든 뒤 DuckDB가 같은 테이블을 읽는 상호운용 시나리오 | `iceberg-lab-b/` |
| C. Mini Ontology + DataHub | 데이터 테이블을 `Store`, `DailyStoreSales`, `StoreAction` 같은 운영 객체와 액션으로 감싸고, DataHub에 dataset/schema/lineage를 발행해 Palantir Ontology와 메타데이터 카탈로그의 감각을 이해하는 시나리오 | `iceberg-lab-c/` |

## 문서 보기

브라우저에서 아래 파일을 열면 전체 문서 쉘을 볼 수 있습니다.

```text
docs/official-architecture.html
```

문서 구조:

```text
docs/official-architecture.html          # 전체 문서 쉘
docs/official-architecture/              # Palantir 공식 아키텍처 요약 문서
docs/iceberg-lab/tutorial.html           # 시나리오 A 튜토리얼
docs/iceberg-lab-b/tutorial.html         # 시나리오 B 튜토리얼
docs/iceberg-lab-c/tutorial.html         # 시나리오 C 튜토리얼
```

## 빠른 시작

### 시나리오 A

Docker 없이 로컬 Python만으로 Iceberg 테이블 포맷을 만져봅니다.

```bash
cd iceberg-lab
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt

python seed.py
python step1_setup.py
python step2_load.py
python step3_time_travel.py
python step4_schema_evolution.py
python step5_partition_evolution.py
python step6_duckdb.py
```

만들어지는 로컬 산출물:

```text
iceberg-lab/catalog.db
iceberg-lab/data/
iceberg-lab/warehouse/
```

이 산출물들은 `.gitignore`에 포함되어 있습니다.

### 시나리오 B

PostgreSQL, MinIO, Trino를 Docker Compose로 띄우고, PostgreSQL 원천 데이터를 Iceberg 데이터 제품으로 만듭니다.

```bash
cd iceberg-lab-b
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python step1_start.py
python step2_query_source.py
python step3_create_data_product.py
python step4_snapshots_and_catalog.py
python step5_append_day2.py
python step6_schema_evolution_day3.py
python step7_postgres_catalog.py
python step8_duckdb_read.py
```

주요 URL:

```text
Trino: http://localhost:18080
MinIO Console: http://localhost:9001
MinIO demo login: minioadmin / minioadmin
PostgreSQL host port: localhost:5433
```

정리:

```bash
python step9_reset.py
```

### 시나리오 C

시나리오 B가 만든 Trino/PostgreSQL/Iceberg 환경을 재사용합니다. 먼저 B의 `step1`, `step3`, 가능하면 `step6`까지 실행되어 있어야 합니다. DataHub를 함께 보려면 DataHub Docker도 떠 있어야 합니다.

```bash
cd iceberg-lab-c
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python step1_define_ontology.py
python step2_resolve_objects.py
python step3_find_action_candidates.py
python step4_run_action.py
python step5_verify_action_loop.py
python step6_publish_to_datahub.py
```

정리:

```bash
python step7_reset_actions.py
```

## 환경 변수

루트 `.env.example`:

```env
TRINO_BASE_URL=http://localhost:18080
DATAHUB_GMS_URL=http://localhost:8080
```

`TRINO_BASE_URL`은 시나리오 B/C의 Python 스크립트가 Trino에 접속할 때 사용합니다. 기본 포트를 그대로 쓰면 수정할 필요가 없습니다.

`DATAHUB_GMS_URL`은 시나리오 C의 DataHub 발행 스크립트가 DataHub GMS에 접속할 때 사용합니다. DataHub UI는 일반적으로 `http://localhost:9002`에서 확인합니다. 인증이 켜져 있다면 `.env`에 `DATAHUB_TOKEN`을 추가하세요.

## 핵심 개념

### Iceberg

Iceberg는 Parquet 같은 데이터 파일 위에 스냅샷, 스키마 진화, 파티션 진화, 시간여행을 제공하는 open table format입니다. 시나리오 A는 이 내부 구조를 가장 작게 보여줍니다.

### Catalog

Catalog는 테이블의 최신 metadata 위치, 네임스페이스, 스키마, table location 등을 관리하는 등록부입니다. 시나리오 B에서는 PostgreSQL이 Iceberg JDBC catalog backend 역할을 하고, 실제 데이터와 metadata 파일은 MinIO에 저장됩니다.

### Federated Query

Trino는 여러 데이터 소스를 catalog로 붙이고 하나의 SQL 엔진에서 조회할 수 있게 합니다. 시나리오 B에서는 PostgreSQL 원천 DB를 읽어 Iceberg 테이블로 제품화합니다.

### Ontology

Ontology는 물리 테이블을 그대로 노출하는 대신, 운영자가 이해하는 객체와 관계, 액션으로 감싸는 의미 계층입니다. 시나리오 C는 `Store` 객체를 중심으로 매출 상태와 액션 로그를 연결합니다.

### DataHub

DataHub는 dataset, schema, lineage, custom properties를 관리하는 오픈소스 metadata catalog입니다. 시나리오 C에서는 Mini Ontology가 만든 운영 객체/액션 흐름을 DataHub에 발행해 `orders + stores -> store_sales -> store_action_log` lineage를 눈으로 확인합니다.

## 저장소 구조

```text
.
├── docs/
│   ├── official-architecture.html
│   ├── official-architecture/
│   ├── iceberg-lab/
│   ├── iceberg-lab-b/
│   └── iceberg-lab-c/
├── iceberg-lab/
├── iceberg-lab-b/
├── iceberg-lab-c/
├── .env.example
└── .gitignore
```

## GitHub 업로드 참고

`.gitignore`는 로컬 환경 파일과 실습 산출물을 제외하도록 설정되어 있습니다.

제외되는 대표 항목:

```text
.env
.venv/
**/__pycache__/
iceberg-lab/catalog.db
iceberg-lab/data/
iceberg-lab/warehouse/
.claude/
```

시나리오 B의 `minioadmin`, `open_data_lab` 같은 값은 로컬 Docker 실습용 demo credential입니다. 실제 환경에 재사용하지 마세요.
