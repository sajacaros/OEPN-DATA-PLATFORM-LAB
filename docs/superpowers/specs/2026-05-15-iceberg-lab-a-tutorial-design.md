# Iceberg Lab — 시나리오 A 튜토리얼 문서 설계

작성일: 2026-05-15
관련 작업 디렉토리: `iceberg-lab/` (시나리오 A 완료 상태)

## 배경

`iceberg-lab/` 디렉토리에서 PyIceberg + DuckDB 기반의 Apache Iceberg 실습 시나리오 A가 완료되어 있다. 현재 `iceberg-lab/README.md`는 빠른 실행 가이드 + 함정 노트 수준의 짧은 문서이며, "따라하면서 결과를 보는" 풀 튜토리얼은 없다.

사용자가 step-by-step으로 따라하면서 각 단계의 의미와 기대 결과를 확인할 수 있는 별도 튜토리얼 문서가 필요하다. 기존 `docs/*.html` 아키텍처 문서들과 시각적·구조적으로 일관성을 유지한다.

## 목표와 비목표

**목표**
- 시나리오 A의 step 1~6 전체를 처음 보는 사람이 따라할 수 있는 튜토리얼 작성
- 각 step의 의미(Iceberg 개념 + MMDP 연결점)와 기대 출력을 서술
- 결과물을 UI 도구로 확인하는 방법 안내 (DuckDB UI / parquet viewer / metadata JSON / SQLite 카탈로그)
- 기존 `docs/assets/styles.css` 재사용으로 시각적 일관성 유지

**비목표 (YAGNI)**
- 실제 스크립트 stdout 캡처 (서술로 대체)
- 스크린샷·이미지 첨부
- 다크모드, 검색창, 인쇄 스타일, 모바일 최적화 UI
- 시나리오 B/C 내용 (다음 단계 안내만 한 줄)
- 다국어 (한국어 단일)
- `preview.html` 좌측 네비에 끼워넣기 (별도 요청 시에만)

## 결정사항

| 항목 | 선택 | 대안 (기각) |
|---|---|---|
| 위치 | `docs/iceberg-lab/tutorial.html` (서브폴더) | 평탄한 `docs/iceberg-tutorial.html` — `iceberg-lab`이 별도 자산이라 폴더로 분리 |
| 포맷 | HTML 단일 파일 | Markdown — 사용자 명시 요구로 HTML |
| 구조 | self-contained 단일 페이지 + 페이지 내 좌측 sidebar | 다중 페이지 + 셸 — 파일 관리 부담, "한눈에" 요건과 어긋남 |
| 결과 표시 | 서술적 "이런 게 나와야 함" | 실제 stdout 캡처 — 출력 포맷 변경에 취약 |
| 스타일 | `../assets/styles.css` 재사용 + 페이지 내 인라인 `<style>`로 sidebar 전용 추가 | 별도 css 파일 — 단일 파일 self-contained 원칙 위배 |

## 산출물

```
docs/iceberg-lab/
└── tutorial.html        # 단일 HTML, 자체 좌측 step 네비 + 본문
```

`preview.html`, `docs/assets/styles.css`, `iceberg-lab/` 내 스크립트와 `README.md`는 **변경하지 않는다.**

## 레이아웃

```
┌──────────────┬────────────────────────────────────┐
│              │  Iceberg Lab — 시나리오 A 튜토리얼   │
│ 좌측 sidebar │  ─────────────────────────────────  │
│ (sticky)     │  Step 1: 환경 셋업                  │
│              │   ▸ 무엇을 하나                     │
│ 00 개요      │   ▸ 명령                           │
│ 01 환경 셋업 │   ▸ 이런 게 나와야 함                │
│ 02 데이터 적재│   ▸ 이해 포인트                     │
│ 03 시간 여행 │                                    │
│ 04 스키마 진화│  Step 2: ...                       │
│ 05 파티션 진화│  ...                               │
│ 06 DuckDB    │                                    │
│ 07 결과물 UI │                                    │
│ ── 함정 노트 │                                    │
└──────────────┴────────────────────────────────────┘
```

- 좌측 sidebar: `position: sticky`, 좌측 고정 폭(약 240px)
- 본문: 가운데 정렬, 최대 폭 약 760px
- 스크롤 시 현재 보이는 step이 sidebar에서 active 하이라이트 (IntersectionObserver)
- 앵커 링크 클릭 시 부드러운 스크롤
- 본문 H2 = step, H3 = step 내부 4블록(무엇을/명령/이런/이해)

## 각 step 섹션 템플릿

모든 step은 동일한 4블록 구조로 작성한다.

1. **무엇을 하나** — 한 문단. Iceberg 개념 + MMDP 연결점.
2. **명령** — `<pre><code>` 코드 블록. 실행할 셸 명령.
3. **이런 게 나와야 함** — 서술. 예: "스냅샷 4개가 표 형태로 출력되고, 그 아래에 store_id별 매출 테이블이 따라 나옴."
4. **이해 포인트** — 시각적으로 강조된 박스. 학습 포인트 한 줄~두 줄.

## step 목록

| 번호 | 제목 | 다루는 내용 |
|---|---|---|
| 00 | 개요 | 시나리오 A가 무엇인지, MMDP의 어느 부분인지, 사전 준비물 |
| 01 | 환경 셋업 | `uv venv`, requirements 설치, `seed.py` 실행 |
| 02 | 카탈로그 + 데이터 적재 | `step1_setup.py`, `step2_load.py` — 카탈로그/테이블 생성, day1·day2 적재로 스냅샷 2개 |
| 03 | 시간 여행 | `step3_time_travel.py` — 스냅샷 히스토리, `scan(snapshot_id=...)` |
| 04 | 스키마 진화 | `step4_schema_evolution.py` — `discount_rate` 컬럼 추가 + day3 적재 |
| 05 | 파티션 진화 | `step5_partition_evolution.py` — `store_id` 파티션 추가 + 재적재 |
| 06 | 외부 엔진으로 읽기 (DuckDB) | `step6_duckdb.py` — Iceberg 오픈 표준 검증 |
| 07 | 결과물 UI로 보기 | DuckDB UI(`duckdb -ui`), parquet viewer 확장, metadata JSON 직접 열기, SQLite 카탈로그 들여다보기 |
| 부록 | 함정 노트 + 다음 단계 | `README.md`의 함정 3개 그대로 + 시나리오 B(Trino + Iceberg + PostgreSQL)/C(가상 카탈로그) 한 줄 안내 |

## 스타일 / 인터랙션 세부

**재사용**
- `<link rel="stylesheet" href="../assets/styles.css">` — body, article, heading, code 블록 등 공통 톤
- 기존 페이지의 `.page`, `.breadcrumb`, `.page-tag` 클래스 패턴 따름

**페이지 내 추가 인라인 `<style>`**
- `.shell-tutorial`: flex 레이아웃 (sidebar + main)
- `.tutorial-sidebar`: 좌측 고정, sticky, 스크롤 가능
- `.tutorial-sidebar a.active`: 강조 스타일
- `.tutorial-main`: 본문 컨테이너
- `.step-box-understand`: "이해 포인트" 박스 (좌측 컬러 border + 옅은 배경)
- `.callout-trap`: 함정 노트용 박스 (경고 컬러)

**자바스크립트 (페이지 내 인라인)**
- IntersectionObserver로 현재 viewport 상단 step section을 감지해 sidebar `<a>`에 `.active` 클래스 토글
- 앵커 클릭 시 부드러운 스크롤은 CSS `scroll-behavior: smooth`로 처리 (JS 불필요)

JS·CSS 모두 인라인이라 외부 의존성은 `../assets/styles.css` 하나뿐. CDN 사용 안 함.

## 검증

- `docs/iceberg-lab/tutorial.html`을 브라우저로 직접 열어 다음 항목 확인:
  - 좌측 sidebar가 sticky로 따라옴
  - sidebar 링크 클릭 시 해당 step으로 스크롤
  - 스크롤 시 sidebar active 표시가 따라 움직임
  - 본문 코드 블록과 강조 박스가 기존 docs와 톤이 일치
- 페이지 길이가 너무 길어지면 sidebar 가시성에 문제 없는지 확인

## 리스크와 결정

- **단일 파일이 너무 커지나?** — 1500~2000줄 예상. 텍스트 위주라 IDE/브라우저 모두 무리 없음.
- **IntersectionObserver가 동작 안 하면?** — 모든 모던 브라우저(2017+) 지원. 폴리필 없음. 실패해도 앵커 네비 자체는 동작.
- **기존 styles.css가 변경되면 깨질 위험** — 기존 페이지들도 같은 css를 쓰므로 동일한 변경 영향. 추가 위험 없음.

## 다음 단계

설계 승인 후 `writing-plans` 스킬로 구현 계획 작성 → step별 콘텐츠 작성 작업으로 분해.
