# Open Data Platform Lab — 시나리오 C (Mini Ontology + DataHub)

데이터 테이블을 그대로 보여주는 대신, 비즈니스 객체와 관계, 액션으로 감싸서 Palantir Ontology의 감각을 이해하는 작은 실습입니다.

시나리오 C는 두 층을 나눠서 보여줍니다.

- **Mini Ontology**: `Store`, `DailyStoreSales`, `StoreAction` 같은 운영 객체와 action loop를 Python으로 구현합니다.
- **DataHub**: PostgreSQL/Iceberg/action log dataset의 schema, custom properties, lineage를 metadata catalog에 등록합니다.

## 전제

먼저 시나리오 B를 실행해 Trino/PostgreSQL/MinIO가 떠 있고 `iceberg.lab.store_sales` 테이블이 만들어져 있어야 합니다.

```bash
cd iceberg-lab-b
python step1_start.py
python step2_query_source.py
python step3_create_data_product.py
python step5_append_day2.py
python step6_schema_evolution_day3.py
```

DataHub가 이미 Docker로 떠 있다면 기본 GMS endpoint는 보통 아래 값입니다.

```env
DATAHUB_GMS_URL=http://localhost:8080
```

UI는 보통 `http://localhost:9002`에서 확인합니다.

## 준비

```bash
cd iceberg-lab-c
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 실행 순서

```bash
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

## 각 step에서 배우는 것

| step | 장면 | 학습 포인트 |
|---|---|---|
| 1 | Ontology registry 읽기 | 테이블을 객체/관계/액션으로 선언하기 |
| 2 | Store 객체 resolve | PostgreSQL `stores`와 Iceberg `store_sales`를 cross-catalog join |
| 3 | 액션 후보 찾기 | 객체 상태를 기준으로 운영 판단 만들기 |
| 4 | 액션 실행 | 추천/판단 결과를 PostgreSQL action log에 write-back |
| 5 | action loop 검증 | 읽기 → 판단 → 쓰기 → 다시 읽기 루프 확인 |
| 6 | DataHub 발행 | dataset schema, ontology mapping, lineage를 metadata catalog에 등록 |

## DataHub에 발행되는 것

Datasets:

- `urn:li:dataset:(urn:li:dataPlatform:postgres,ops_source.public.stores,DEV)`
- `urn:li:dataset:(urn:li:dataPlatform:postgres,ops_source.public.orders,DEV)`
- `urn:li:dataset:(urn:li:dataPlatform:iceberg,lab.store_sales,DEV)`
- `urn:li:dataset:(urn:li:dataPlatform:postgres,ops_source.public.store_action_log,DEV)`

Lineage:

```text
orders + stores -> store_sales
store_sales + stores -> store_action_log
```

Custom properties:

- `ontology.object`
- `ontology.mapping`
- `system.role`
- `scenario`
- `action.name`

## 핵심 아이디어

Ontology는 데이터 저장소를 대체하는 것이 아니라, 여러 저장소 위에 "운영자가 이해하는 세계"를 얹습니다.

DataHub는 그 세계를 뒷받침하는 metadata catalog 역할을 합니다. 즉, C의 완성형은 다음 구도입니다.

```text
PostgreSQL / Iceberg / MinIO
  -> 실제 데이터와 metadata 파일

Trino
  -> cross-catalog query

Mini Ontology
  -> Store, DailyStoreSales, StoreAction, action loop

DataHub
  -> dataset catalog, schema, lineage, ontology mapping metadata
```
