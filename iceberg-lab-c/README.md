# Open Data Platform Lab — 시나리오 C (Mini Ontology)

데이터 테이블을 그대로 보여주는 대신, 비즈니스 객체와 관계, 액션으로 감싸서 Palantir Ontology의 감각을 이해하는 작은 실습.

시나리오 B가 PostgreSQL, Trino, Iceberg, MinIO, DuckDB의 상호운용을 보여줬다면, 시나리오 C는 그 위에서 **Store**, **DailyStoreSales**, **Action** 같은 운영 객체를 정의하고, 객체 관계를 해석한 뒤, 액션 결과를 원천 시스템에 write-back한다.

## 전제

먼저 시나리오 B를 실행해 Trino/PostgreSQL/MinIO가 떠 있고 `iceberg.lab.store_sales` 테이블이 만들어져 있어야 한다.

```bash
cd iceberg-lab-b
python step1_start.py
python step2_query_source.py
python step3_create_data_product.py
python step5_append_day2.py
python step6_schema_evolution_day3.py
```

루트 `.env`의 기본값:

```env
TRINO_BASE_URL=http://localhost:18080
```

## 실행 순서

```bash
cd iceberg-lab-c
python step1_define_ontology.py
python step2_resolve_objects.py
python step3_find_action_candidates.py
python step4_run_action.py
python step5_verify_action_loop.py
```

정리:

```bash
python step6_reset_actions.py
```

## 각 step에서 배우는 것

| step | 장면 | 학습 포인트 |
|---|---|---|
| 1 | Ontology registry 읽기 | 테이블을 객체/관계/액션으로 선언하기 |
| 2 | Store 객체 resolve | PostgreSQL `stores`와 Iceberg `store_sales`를 cross-catalog join |
| 3 | 액션 후보 찾기 | 객체 상태를 기준으로 운영 판단 만들기 |
| 4 | 액션 실행 | 추천/판단 결과를 PostgreSQL action log에 write-back |
| 5 | action loop 검증 | 읽기 → 판단 → 쓰기 → 다시 읽기 루프 확인 |

## 핵심 아이디어

Ontology는 데이터 저장소를 대체하는 것이 아니라, 여러 저장소 위에 "운영자가 이해하는 세계"를 얹는다.

- `postgresql.public.stores`는 Store 객체의 원천 속성을 제공한다.
- `iceberg.lab.store_sales`는 Store의 DailyStoreSales 관계를 제공한다.
- `postgresql.public.store_action_log`는 시스템이 수행한 운영 액션 이력을 저장한다.

