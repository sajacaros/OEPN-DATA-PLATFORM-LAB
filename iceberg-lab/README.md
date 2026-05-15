# Open Data Platform Lab — 시나리오 A (PyIceberg + DuckDB)

오픈 레이크하우스의 표준 테이블 포맷인 Apache Iceberg를 손으로 만져보는 실습.
Spark/Java 없이 PyIceberg(SQLite 카탈로그) + DuckDB만 사용.

## 환경 준비

```bash
cd iceberg-lab
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
```

## 실행 순서

```bash
python seed.py                       # 샘플 CSV 3개 생성 → data/
python step1_setup.py                # SQL 카탈로그 + transactions 테이블 생성
python step2_load.py                 # day1, day2 적재 → 스냅샷 2개
python step3_time_travel.py          # 스냅샷 히스토리 + 과거 시점 조회
python step4_schema_evolution.py     # discount_rate 컬럼 추가 + day3 적재
python step5_partition_evolution.py  # store_id 파티션 추가 + 재적재
python step6_duckdb.py               # DuckDB로 같은 테이블 읽기
```

`step2_load.py`, `step4_schema_evolution.py`, `step5_partition_evolution.py`는 같은 demo 행이 이미 있으면 append를 건너뛴다. 실습 중 실수로 다시 실행해도 행 수가 계속 불어나지 않는다.

## 만들어지는 파일

| 위치 | 설명 |
|---|---|
| `catalog.db` | SQLite 기반 Iceberg 카탈로그 (테이블 → 최신 metadata.json 포인터) |
| `warehouse/lab/transactions/data/` | Parquet 데이터 파일들 |
| `warehouse/lab/transactions/metadata/` | Iceberg metadata.json, manifest list, manifest 파일들 |

## 각 step에서 배우는 것

| step | Iceberg 개념 | 플랫폼 연결점 |
|---|---|---|
| 1 | catalog, namespace, schema (field id) | 카탈로그가 테이블 위치/스키마의 진실 |
| 2 | snapshot, append, manifest | 모든 쓰기가 새 스냅샷을 만들어 ACID 보장 |
| 3 | time travel, scan(snapshot_id=...) | 과거 시점 재현 — 감사·재학습에 필수 |
| 4 | schema evolution (add column) | field id 기반이라 컬럼 추가/이름변경이 메타데이터만 바뀜 |
| 5 | partition evolution | 스펙이 바뀌어도 옛 파일을 다시 안 써도 됨 (spec_id로 구분) |
| 6 | open standard, external engine | "벽 없는 정원" — DuckDB가 같은 테이블을 직접 읽음 |

## 알아두면 좋은 함정

- **PyIceberg SQL 카탈로그는 `metadata/version-hint.text` 파일을 안 만든다.** 그래서 DuckDB로 읽을 땐 `SET unsafe_enable_version_guessing = true` 가 필요하다 (step6 코드 참조). 시나리오 B처럼 여러 엔진을 붙이면 이 "최신 metadata 포인터를 누가 관리하느냐"가 카탈로그 설계의 핵심 쟁점이 된다.
- **시간여행(`scan(snapshot_id=...)`) 결과는 그 시점의 스키마로 나온다.** 진화 이후 추가된 컬럼은 옛 스냅샷에 *없다*. 반면 `scan()` (현재) 으로 읽으면 옛 데이터 파일도 새 컬럼이 null로 채워져 나온다 — Iceberg가 메타데이터로 합쳐주는 것.
- **파티션 진화 후 옛 파일은 그대로 둔다.** `spec_id`로 어느 시점의 파티션 규칙을 따랐는지 구분된다 — 재기록 없이 점진 진화가 가능한 이유.

## 다 끝낸 뒤 정리

```bash
rm -rf warehouse catalog.db data
```

## 다음 단계

- 시나리오 B: Trino + Iceberg + PostgreSQL(JDBC 카탈로그)로 공유 카탈로그를 띄우고, Trino와 DuckDB가 같은 Iceberg 테이블을 읽는 구성.
- 시나리오 C: 외부 카탈로그를 "가상 카탈로그"처럼 등록해서 페더레이션 컨셉을 흉내내기.
