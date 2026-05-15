# Iceberg Lab A Tutorial Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `docs/iceberg-lab/tutorial.html` 하나로 시나리오 A 전체를 따라갈 수 있는 풀 튜토리얼 페이지를 만든다. 좌측 sticky step navigation을 포함한다.

**Architecture:** 단일 self-contained HTML 페이지. `../assets/styles.css`를 재사용하고 sidebar 전용 스타일과 IntersectionObserver 기반 active-link JS만 페이지 내부에 인라인한다. CDN 의존성 없음. 본문 콘텐츠는 step 1~6 + UI 보기 step + 함정 노트로 구성된다.

**Tech Stack:** Static HTML5 + CSS (기존 `docs/assets/styles.css` 재사용) + vanilla JS (IntersectionObserver). 빌드 도구 없음.

**Spec:** `docs/superpowers/specs/2026-05-15-iceberg-lab-a-tutorial-design.md`

---

## 검증 패턴

이 플랜에는 자동화 테스트가 없다(정적 HTML 문서). 각 task의 검증은 다음 두 단계로 수행한다:

1. **시각 검증** — `docs/iceberg-lab/tutorial.html`을 브라우저로 열어 해당 task가 추가한 섹션이 의도대로 렌더링되는지 본다.
2. **HTML 유효성 검증** — `python3 -c "import html.parser; p=html.parser.HTMLParser(); p.feed(open('docs/iceberg-lab/tutorial.html').read()); print('ok')"` 로 파서 오류가 없는지 확인.

브라우저는 macOS 기본 또는 WSL 환경의 Windows 측 브라우저를 사용한다고 가정한다. 직접 열 수 없는 환경이라면 사용자에게 한 번 열어달라고 요청한다.

---

## 작성 순서 원칙

- skeleton 먼저 (Task 1) — sidebar, layout, JS, breadcrumb 까지 동작하는 빈 페이지.
- 그 다음 섹션을 위에서 아래로 차례로 채운다 (Task 2~10).
- 각 task 끝에 commit. 메시지 prefix는 `docs(iceberg-lab):`.

---

### Task 1: 페이지 골격 + 좌측 sidebar + 인라인 스타일/JS

**Files:**
- Create: `docs/iceberg-lab/tutorial.html`

- [ ] **Step 1: tutorial.html 골격 작성**

다음 내용을 `docs/iceberg-lab/tutorial.html`에 쓴다. 본문 `<section>` 들은 비어 있어 채우는 것은 이후 task에서 한다.

```html
<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Iceberg Lab — 시나리오 A 튜토리얼</title>
  <link rel="stylesheet" href="../assets/styles.css">
  <style>
    html { scroll-behavior: smooth; }

    .tut-shell {
      display: grid;
      grid-template-columns: 260px 1fr;
      min-height: 100vh;
    }

    .tut-sidebar {
      position: sticky;
      top: 0;
      align-self: start;
      max-height: 100vh;
      overflow-y: auto;
      background: var(--bg-soft);
      border-right: 1px solid var(--border);
      padding: 28px 0;
    }

    .tut-sidebar-header {
      padding: 0 22px 14px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 10px;
    }

    .tut-sidebar-tag {
      font-size: 11px;
      font-weight: 700;
      color: var(--text-muted);
      letter-spacing: 0.08em;
      text-transform: uppercase;
      margin: 0 0 4px 0;
    }

    .tut-sidebar-title {
      font-size: 16px;
      font-weight: 700;
      color: var(--text);
      margin: 0;
      line-height: 1.3;
    }

    .tut-nav {
      display: flex;
      flex-direction: column;
      padding: 6px 10px;
      gap: 1px;
    }

    .tut-nav-section {
      font-size: 11px;
      font-weight: 600;
      color: var(--text-muted);
      letter-spacing: 0.08em;
      text-transform: uppercase;
      padding: 14px 12px 6px;
    }

    .tut-nav a {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 7px 12px;
      border-radius: 6px;
      text-decoration: none;
      color: var(--text-soft);
      font-size: 13.5px;
      font-weight: 500;
      transition: background 0.15s, color 0.15s;
    }

    .tut-nav a:hover {
      background: rgba(37, 99, 235, 0.06);
      color: var(--text);
    }

    .tut-nav a.active {
      background: var(--accent-soft);
      color: var(--accent-strong);
      font-weight: 600;
    }

    .tut-nav-num {
      display: inline-block;
      min-width: 22px;
      font-variant-numeric: tabular-nums;
      font-size: 12px;
      font-weight: 700;
      color: var(--text-muted);
    }

    .tut-nav a.active .tut-nav-num { color: var(--accent); }

    .tut-main { min-width: 0; }

    .tut-step {
      scroll-margin-top: 20px;
    }

    .tut-step h2 {
      margin-top: 56px;
    }

    .tut-step:first-of-type h2 { margin-top: 32px; }

    .tut-step h3 {
      font-size: 15px;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--text-muted);
      margin: 22px 0 8px;
      border: none;
      padding: 0;
    }

    @media (max-width: 900px) {
      .tut-shell { grid-template-columns: 1fr; }
      .tut-sidebar {
        position: static;
        max-height: none;
        border-right: none;
        border-bottom: 1px solid var(--border);
      }
    }
  </style>
</head>
<body>
  <div class="tut-shell">
    <aside class="tut-sidebar" aria-label="튜토리얼 step 네비게이션">
      <div class="tut-sidebar-header">
        <p class="tut-sidebar-tag">Iceberg Lab</p>
        <h1 class="tut-sidebar-title">시나리오 A 튜토리얼</h1>
      </div>
      <nav class="tut-nav">
        <div class="tut-nav-section">목차</div>
        <a href="#overview"><span class="tut-nav-num">00</span><span>개요</span></a>
        <a href="#step1"><span class="tut-nav-num">01</span><span>환경 셋업</span></a>
        <a href="#step2"><span class="tut-nav-num">02</span><span>카탈로그 + 데이터 적재</span></a>
        <a href="#step3"><span class="tut-nav-num">03</span><span>시간 여행</span></a>
        <a href="#step4"><span class="tut-nav-num">04</span><span>스키마 진화</span></a>
        <a href="#step5"><span class="tut-nav-num">05</span><span>파티션 진화</span></a>
        <a href="#step6"><span class="tut-nav-num">06</span><span>외부 엔진 (DuckDB)</span></a>
        <a href="#step7"><span class="tut-nav-num">07</span><span>결과물 UI로 보기</span></a>
        <div class="tut-nav-section">부록</div>
        <a href="#traps"><span class="tut-nav-num">A1</span><span>함정 노트</span></a>
        <a href="#next"><span class="tut-nav-num">A2</span><span>다음 단계</span></a>
      </nav>
    </aside>

    <main class="tut-main">
      <article class="page">
        <p class="breadcrumb">Iceberg Lab / <strong>시나리오 A 튜토리얼</strong></p>
        <span class="page-tag">Lab · Scenario A</span>
        <h1>Iceberg 실습 — PyIceberg + DuckDB 로컬 레이크하우스</h1>
        <p class="lede">
          Spark/Java 없이 PyIceberg(SQLite 카탈로그) + DuckDB만으로 Apache Iceberg의 핵심 기능
          — 스냅샷·시간여행·스키마 진화·파티션 진화·외부 엔진 호환 — 을 손으로 만져본다.
          모든 단계는 로컬 파일로 끝나고, Docker도 필요 없다.
        </p>

        <section id="overview" class="tut-step"></section>
        <section id="step1" class="tut-step"></section>
        <section id="step2" class="tut-step"></section>
        <section id="step3" class="tut-step"></section>
        <section id="step4" class="tut-step"></section>
        <section id="step5" class="tut-step"></section>
        <section id="step6" class="tut-step"></section>
        <section id="step7" class="tut-step"></section>
        <section id="traps" class="tut-step"></section>
        <section id="next" class="tut-step"></section>
      </article>
    </main>
  </div>

  <script>
    (function () {
      const links = document.querySelectorAll('.tut-nav a[href^="#"]');
      const byHash = new Map();
      links.forEach(a => byHash.set(a.getAttribute('href').slice(1), a));

      const setActive = (id) => {
        links.forEach(a => a.classList.remove('active'));
        const active = byHash.get(id);
        if (active) active.classList.add('active');
      };

      const sections = document.querySelectorAll('.tut-step[id]');
      const observer = new IntersectionObserver((entries) => {
        const visible = entries
          .filter(e => e.isIntersecting)
          .sort((a, b) => a.target.getBoundingClientRect().top - b.target.getBoundingClientRect().top);
        if (visible.length > 0) setActive(visible[0].target.id);
      }, { rootMargin: '-20% 0px -70% 0px', threshold: 0 });

      sections.forEach(s => observer.observe(s));

      // initial highlight from current hash
      if (window.location.hash) {
        setActive(window.location.hash.slice(1));
      } else {
        setActive('overview');
      }
    })();
  </script>
</body>
</html>
```

- [ ] **Step 2: HTML 파서로 구문 오류 점검**

Run:
```bash
python3 -c "import html.parser; p=html.parser.HTMLParser(); p.feed(open('docs/iceberg-lab/tutorial.html').read()); print('parsed ok')"
```
Expected: `parsed ok` (예외 없이 종료)

- [ ] **Step 3: 브라우저로 시각 확인**

브라우저에서 `docs/iceberg-lab/tutorial.html`을 연다 (WSL이면 `explorer.exe docs\\iceberg-lab\\tutorial.html`).
확인 사항:
- 좌측 sticky sidebar에 목차 11개 항목이 보인다 (00~07, A1, A2)
- 본문 상단에 breadcrumb / 태그 / 제목 / lede가 보인다
- 본문에는 아직 step 내용이 없다 (빈 section 들)
- sidebar 첫 항목 "00 개요"가 active 색으로 강조되어 있다
- 스크롤해도 sidebar는 그대로 화면 좌측에 붙어 있다

- [ ] **Step 4: Commit**

```bash
git add docs/iceberg-lab/tutorial.html
git commit -m "docs(iceberg-lab): scaffold tutorial.html with sticky step sidebar"
```

---

### Task 2: 00 개요 섹션

**Files:**
- Modify: `docs/iceberg-lab/tutorial.html` — `<section id="overview">` 내용 채움

- [ ] **Step 1: overview 섹션 콘텐츠 작성**

`<section id="overview" class="tut-step"></section>` 의 내부를 다음으로 교체한다.

```html
<section id="overview" class="tut-step">
  <h2>00. 개요</h2>

  <p>
    이 튜토리얼은 Palantir Foundry의 <strong>Multimodal Data Plane(MMDP)</strong>이 기반으로 채택한
    Apache Iceberg를 손으로 만져보는 실습이다. Iceberg의 가장 흥미로운 부분 — 스냅샷 기반 ACID,
    시간 여행, 스키마·파티션 진화, 그리고 "여러 엔진이 같은 테이블을 본다" — 를 모두 보지만,
    Spark/Java/Docker 없이 로컬에서 끝낸다.
  </p>

  <h3>학습 목표</h3>
  <ul>
    <li>카탈로그·스키마·스냅샷·매니페스트가 디스크에 어떻게 자리잡는지 직접 보기</li>
    <li>과거 스냅샷으로 시간여행하여 같은 테이블의 옛 모습 재현하기</li>
    <li>컬럼 추가가 옛 데이터 파일을 다시 쓰지 않는다는 것을 확인하기</li>
    <li>파티션 규칙을 바꿔도 옛 파일이 그대로 살아남는 메커니즘 보기</li>
    <li>외부 엔진(DuckDB)이 PyIceberg가 쓴 같은 테이블을 그대로 읽는 것 확인하기</li>
  </ul>

  <h3>사전 준비물</h3>
  <ul>
    <li>Python 3.12 이상 (uv 또는 pyenv로 격리 권장)</li>
    <li><code>uv</code> 또는 <code>pip</code> + <code>venv</code></li>
    <li>약 100MB의 디스크 공간 (warehouse + catalog)</li>
  </ul>

  <div class="callout info">
    <div class="callout-icon">i</div>
    <div class="callout-body">
      <div class="callout-title">MMDP와의 연결점</div>
      <p>
        MMDP는 Iceberg를 "Any Data" 계층의 표준 테이블 포맷으로 채택한다. 시나리오 A는 그 가장 작은 단위
        — 하나의 카탈로그 + 하나의 테이블 — 를 직접 만들면서 시작한다.
        시나리오 B(Trino + Iceberg + PostgreSQL 카탈로그)와 C(가상 카탈로그)는 이 위에 쌓는다.
      </p>
    </div>
  </div>

  <h3>전체 흐름</h3>
  <ol>
    <li>환경 셋업 + 샘플 CSV 생성</li>
    <li>카탈로그·테이블 생성 → day1, day2 적재 (스냅샷 2개)</li>
    <li>스냅샷 히스토리 확인 + 첫 스냅샷으로 시간여행</li>
    <li>컬럼 추가 + day3 적재 (스냅샷 진화)</li>
    <li>파티션 추가 + 재적재 (spec 진화)</li>
    <li>DuckDB로 같은 테이블 읽기</li>
    <li>결과물을 다양한 UI 도구로 들여다보기</li>
  </ol>
</section>
```

- [ ] **Step 2: 브라우저 새로고침으로 확인**

브라우저로 `docs/iceberg-lab/tutorial.html` 새로고침. "00. 개요" 섹션이 렌더링되고, 목표 리스트와 info callout이 적절히 표시되는지 확인.

- [ ] **Step 3: Commit**

```bash
git add docs/iceberg-lab/tutorial.html
git commit -m "docs(iceberg-lab): write '00 개요' tutorial section"
```

---

### Task 3: 01 환경 셋업 섹션

**Files:**
- Modify: `docs/iceberg-lab/tutorial.html` — `<section id="step1">` 내용 채움

- [ ] **Step 1: step1 섹션 콘텐츠 작성**

`<section id="step1" class="tut-step"></section>` 의 내부를 다음으로 교체.

```html
<section id="step1" class="tut-step">
  <h2>01. 환경 셋업</h2>

  <h3>무엇을 하나</h3>
  <p>
    Python 가상환경을 만들고 PyIceberg, PyArrow, DuckDB, pandas, SQLAlchemy를 설치한다.
    그리고 <code>seed.py</code>를 돌려 day1/day2/day3 샘플 CSV 3개를 생성한다.
    아직 Iceberg 테이블은 없다 — 원본 데이터만 준비하는 단계.
  </p>

  <h3>명령</h3>
  <pre><code>cd iceberg-lab
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt

python seed.py</code></pre>

  <h3>이런 게 나와야 함</h3>
  <ul>
    <li><code>data/sales_day1.csv</code>, <code>sales_day2.csv</code>, <code>sales_day3.csv</code> 3개 파일이 생성된다.</li>
    <li>각 CSV는 <code>txn_id, store_id, product, qty, price, txn_ts</code> 컬럼을 가지고,
        day3만 추가로 <code>discount_rate</code> 컬럼이 있다.</li>
    <li>각 CSV의 행 수: day1=20, day2=15, day3=10.</li>
  </ul>

  <h3>이해 포인트</h3>
  <div class="callout note">
    <div class="callout-icon">★</div>
    <div class="callout-body">
      <p>
        <code>pyiceberg</code> 자체에는 <code>[sql]</code> extra가 빠져 있어
        <code>sqlalchemy</code>를 <strong>별도 설치해야</strong> 한다. requirements.txt에 명시되어 있으니
        그대로 설치하면 된다. 깊이 들어가면 시나리오 B/C에서도 같은 패턴이 반복된다.
      </p>
    </div>
  </div>
</section>
```

- [ ] **Step 2: 브라우저 확인 + Commit**

새로고침으로 "01. 환경 셋업" 섹션 확인.
```bash
git add docs/iceberg-lab/tutorial.html
git commit -m "docs(iceberg-lab): write '01 환경 셋업' section"
```

---

### Task 4: 02 카탈로그 + 데이터 적재 섹션

**Files:**
- Modify: `docs/iceberg-lab/tutorial.html` — `<section id="step2">` 내용 채움

- [ ] **Step 1: step2 섹션 콘텐츠 작성**

```html
<section id="step2" class="tut-step">
  <h2>02. 카탈로그 + 데이터 적재</h2>

  <h3>무엇을 하나</h3>
  <p>
    <code>step1_setup.py</code>로 SQLite 기반 SQL 카탈로그를 만들고, <code>lab</code> 네임스페이스 아래
    <code>transactions</code> 테이블을 생성한다. 스키마는 <code>txn_id, store_id, product, qty, price, txn_ts</code>
    6개 컬럼이고 모두 <code>required</code>이며 각 필드는 <strong>고유한 field id</strong> 를 가진다 —
    이것이 나중에 스키마 진화의 핵심이 된다.
  </p>
  <p>
    이어서 <code>step2_load.py</code>가 day1, day2 CSV를 두 번에 나눠 append한다. 한 번 append할 때마다
    <strong>새 스냅샷</strong>이 생기므로, 끝나면 스냅샷이 정확히 2개다.
  </p>

  <h3>명령</h3>
  <pre><code>python step1_setup.py
python step2_load.py</code></pre>

  <h3>이런 게 나와야 함</h3>
  <ul>
    <li><code>step1_setup.py</code>: "created namespace: lab", "created table: lab.transactions"
        그리고 테이블 location과 6개 필드의 id/name/type/required 정보가 출력된다.
        <code>current_snapshot</code>은 아직 <code>None</code> — 빈 테이블이다.</li>
    <li><code>step2_load.py</code>: <code>sales_day1.csv</code>와 <code>sales_day2.csv</code> 각각에 대해
        "appended ... snapshot_id=..." 한 줄씩 출력된다. 마지막에 "total snapshots: 2"와 합계 행 수(35)가 나온다.</li>
    <li>파일 시스템에 <code>warehouse/lab/transactions/data/*.parquet</code> 와
        <code>warehouse/lab/transactions/metadata/*.metadata.json</code>이 쌓이기 시작한다.</li>
  </ul>

  <h3>이해 포인트</h3>
  <div class="callout note">
    <div class="callout-icon">★</div>
    <div class="callout-body">
      <p>
        모든 쓰기는 새 스냅샷을 만든다 — 이게 Iceberg가 ACID와 시간여행을 동시에 보장하는 방법이다.
        catalog.db (SQLite)는 "지금 테이블의 최신 metadata.json이 어디 있는지" 포인터를 들고 있을 뿐,
        실제 스키마·스냅샷 정보는 모두 <code>metadata/</code> 디렉토리의 JSON 파일들에 들어간다.
      </p>
    </div>
  </div>
</section>
```

- [ ] **Step 2: 브라우저 확인 + Commit**

```bash
git add docs/iceberg-lab/tutorial.html
git commit -m "docs(iceberg-lab): write '02 카탈로그 + 데이터 적재' section"
```

---

### Task 5: 03 시간 여행 섹션

**Files:**
- Modify: `docs/iceberg-lab/tutorial.html` — `<section id="step3">` 내용 채움

- [ ] **Step 1: step3 섹션 콘텐츠 작성**

```html
<section id="step3" class="tut-step">
  <h2>03. 시간 여행</h2>

  <h3>무엇을 하나</h3>
  <p>
    지금까지 만들어진 스냅샷 목록을 출력하고, 첫 스냅샷(day1만 들어있던 시점)으로
    <strong>시간여행</strong>해서 그 시점의 데이터를 그대로 읽는다. PyIceberg의
    <code>table.scan(snapshot_id=...)</code> 한 줄이면 된다.
  </p>

  <h3>명령</h3>
  <pre><code>python step3_time_travel.py</code></pre>

  <h3>이런 게 나와야 함</h3>
  <ul>
    <li>"snapshots = 2" 표시 후, 각 스냅샷의 id / committed_at / operation / 행 수가 표 형태로 출력된다.
        첫 스냅샷은 20행(day1), 둘째 스냅샷은 35행(day1+day2)이다.</li>
    <li>그 아래 "현재(latest) 스냅샷에서 store_id별 합계" pandas 표가 나온다 — 101/102/103 별 행 수와 매출.</li>
    <li>마지막에 "첫 스냅샷으로 시간여행" 표 — 매장별 행 수가 더 적다 (day1만 반영).</li>
  </ul>

  <h3>이해 포인트</h3>
  <div class="callout note">
    <div class="callout-icon">★</div>
    <div class="callout-body">
      <p>
        시간여행 결과는 <strong>그 시점의 스키마와 데이터</strong>로 나온다. 진화 이후 추가된 컬럼이나
        진화 이후 적재된 행은 옛 스냅샷에서는 보이지 않는다. 감사·재학습·이상 디버깅에 그대로 쓸 수 있는
        매우 강력한 원시 기능이다.
      </p>
    </div>
  </div>
</section>
```

- [ ] **Step 2: 브라우저 확인 + Commit**

```bash
git add docs/iceberg-lab/tutorial.html
git commit -m "docs(iceberg-lab): write '03 시간 여행' section"
```

---

### Task 6: 04 스키마 진화 섹션

**Files:**
- Modify: `docs/iceberg-lab/tutorial.html` — `<section id="step4">` 내용 채움

- [ ] **Step 1: step4 섹션 콘텐츠 작성**

```html
<section id="step4" class="tut-step">
  <h2>04. 스키마 진화</h2>

  <h3>무엇을 하나</h3>
  <p>
    살아있는 테이블에 <code>discount_rate</code> 컬럼(DoubleType, optional)을 추가하고,
    그 컬럼을 채운 day3 데이터를 append한다. 그 다음 현재 스냅샷과 첫 스냅샷을 비교해서
    Iceberg가 옛 데이터 파일을 다시 쓰지 않고도 새 컬럼을 매끄럽게 합쳐주는 것을 본다.
  </p>

  <h3>명령</h3>
  <pre><code>python step4_schema_evolution.py</code></pre>

  <h3>이런 게 나와야 함</h3>
  <ul>
    <li>"added column: discount_rate" 한 줄 + 진화 후 스키마 7개 필드 출력.
        <code>discount_rate</code>의 field_id는 <strong>7</strong>이다 (1~6 다음 번호).</li>
    <li>day3 적재 후 "appended day3: 10 rows" 표시.</li>
    <li>현재 스냅샷 기준: 전체 45행. <code>discount_rate</code>가 day1+day2에 해당하는 35행에서는 <code>null</code>,
        day3 10행에서는 값이 채워져 있다.</li>
    <li>첫 스냅샷으로 시간여행 결과: 컬럼이 6개 (discount_rate 없음). "진화 전 시점의 스키마"가 그대로 보존된다.</li>
  </ul>

  <h3>이해 포인트</h3>
  <div class="callout note">
    <div class="callout-icon">★</div>
    <div class="callout-body">
      <p>
        Iceberg는 컬럼을 이름이 아닌 <strong>field id</strong>로 추적한다. 그래서 컬럼 추가/이름변경/삭제가
        오로지 메타데이터 변경이고, 옛 Parquet 파일은 손대지 않는다. 같은 이유로 reader가 옛 파일을 읽을 때
        없는 컬럼은 자동으로 <code>null</code>로 채워준다.
      </p>
    </div>
  </div>
</section>
```

- [ ] **Step 2: 브라우저 확인 + Commit**

```bash
git add docs/iceberg-lab/tutorial.html
git commit -m "docs(iceberg-lab): write '04 스키마 진화' section"
```

---

### Task 7: 05 파티션 진화 섹션

**Files:**
- Modify: `docs/iceberg-lab/tutorial.html` — `<section id="step5">` 내용 채움

- [ ] **Step 1: step5 섹션 콘텐츠 작성**

```html
<section id="step5" class="tut-step">
  <h2>05. 파티션 진화</h2>

  <h3>무엇을 하나</h3>
  <p>
    테이블에 <code>store_id</code> 기반 identity 파티션을 추가하고(즉 spec을 변경하고),
    같은 day3 데이터를 한 번 더 append한다. 그러면 같은 테이블 안에 두 가지 spec
    — 옛 unpartitioned spec과 새 store_id 파티션 spec — 의 데이터 파일이 공존한다.
    데이터 파일 단위로 <code>spec_id</code>를 출력해서 어떤 파일이 어느 시점의 spec을 따랐는지 확인한다.
  </p>

  <h3>명령</h3>
  <pre><code>python step5_partition_evolution.py</code></pre>

  <h3>이런 게 나와야 함</h3>
  <ul>
    <li>"진화 전 partition spec" — 비어 있는 spec(필드 없음, spec_id=0).</li>
    <li>"added partition field: store_id (identity)" → "진화 후 partition spec" — store_id 필드 1개를 가진 새 spec(spec_id=1).</li>
    <li>"appended 10 rows with new spec" — day3 데이터가 새 spec으로 다시 쓰여졌다.</li>
    <li>"데이터 파일별 partition spec" 출력에서:
        <ul>
          <li>총 파일 수가 4 이상 (day1, day2, day3 v1, day3 v2의 store_id별 파일들).</li>
          <li>옛 파일들은 <code>spec_id=0</code>, partition은 빈 dict.</li>
          <li>새 파일들은 <code>spec_id=1</code>, partition에 <code>store_id</code> 값이 들어 있다.</li>
        </ul>
    </li>
    <li>파일 시스템에 <code>warehouse/lab/transactions/data/store_id=101/</code>, <code>store_id=102/</code>,
        <code>store_id=103/</code> 디렉토리가 새로 생겨 있다.</li>
  </ul>

  <h3>이해 포인트</h3>
  <div class="callout note">
    <div class="callout-icon">★</div>
    <div class="callout-body">
      <p>
        파티션 규칙이 바뀌어도 <strong>옛 데이터를 다시 쓸 필요가 없다.</strong> 각 파일이 자기 spec_id를 들고 다니고,
        쿼리 시 reader가 그에 맞게 처리한다. 운영 중인 데이터 레이크에서 파티션 전략을 점진적으로 바꿀 수 있는
        결정적 이유다.
      </p>
    </div>
  </div>
</section>
```

- [ ] **Step 2: 브라우저 확인 + Commit**

```bash
git add docs/iceberg-lab/tutorial.html
git commit -m "docs(iceberg-lab): write '05 파티션 진화' section"
```

---

### Task 8: 06 외부 엔진 (DuckDB) 섹션

**Files:**
- Modify: `docs/iceberg-lab/tutorial.html` — `<section id="step6">` 내용 채움

- [ ] **Step 1: step6 섹션 콘텐츠 작성**

```html
<section id="step6" class="tut-step">
  <h2>06. 외부 엔진으로 읽기 (DuckDB)</h2>

  <h3>무엇을 하나</h3>
  <p>
    PyIceberg가 쓴 테이블을 <strong>완전히 다른 엔진</strong>인 DuckDB가 직접 읽는다.
    DuckDB의 <code>iceberg</code> 확장을 로드하고 <code>iceberg_scan('테이블 경로')</code>로 SQL을 실행한다.
    같은 데이터를 두 엔진이 본다는 것이 Iceberg가 "오픈 표준" 이라는 것의 실체이다.
  </p>

  <h3>명령</h3>
  <pre><code>python step6_duckdb.py</code></pre>

  <h3>이런 게 나와야 함</h3>
  <ul>
    <li>warehouse 경로와 테이블 경로가 출력된다.</li>
    <li>"DuckDB가 본 매장별 매출" — store_id별 행 수와 매출 합계가 표로 나온다.
        파티션 진화 후 day3가 두 번 들어갔으므로 총 행 수는 55행(35 + 10 + 10).</li>
    <li>"DuckDB iceberg_snapshots" — DuckDB가 PyIceberg를 거치지 않고 메타데이터를 직접 읽어 스냅샷 목록을 출력한다.
        스냅샷은 총 4개(day1 append, day2 append, schema 진화 후 day3 append, partition 진화 후 day3 재적재).
        스키마/파티션 spec 변경 자체는 데이터 스냅샷을 만들지 않고, 메타데이터만 갱신한다.</li>
  </ul>

  <h3>이해 포인트</h3>
  <div class="callout warn">
    <div class="callout-icon">!</div>
    <div class="callout-body">
      <div class="callout-title">함정 — version-hint.text 없음</div>
      <p>
        PyIceberg의 SQL 카탈로그는 <code>metadata/version-hint.text</code> 파일을 안 만든다. 그래서 DuckDB가 metadata
        디렉토리를 직접 글로빙하도록 <code>SET unsafe_enable_version_guessing = true;</code>를 켜야 한다.
        시나리오 B처럼 여러 엔진을 붙이면 이 "최신 metadata 포인터를 누가 관리하느냐"가 카탈로그 설계의 핵심 쟁점이 된다.
      </p>
    </div>
  </div>

  <div class="callout note">
    <div class="callout-icon">★</div>
    <div class="callout-body">
      <p>
        Foundry의 MMDP가 강조하는 "벽 없는 정원(walls-down garden)"이 바로 이 모양이다 —
        Spark, Trino, DuckDB, Athena, BigQuery 등이 모두 같은 Iceberg 테이블을 자기 엔진의 SQL로 읽는다.
        Iceberg 자체는 데이터를 쥐고 있지 않고 "어떤 엔진이든 같은 결과를 보도록" 만드는 명세에 가깝다.
      </p>
    </div>
  </div>
</section>
```

- [ ] **Step 2: 브라우저 확인 + Commit**

```bash
git add docs/iceberg-lab/tutorial.html
git commit -m "docs(iceberg-lab): write '06 외부 엔진 (DuckDB)' section"
```

---

### Task 9: 07 결과물 UI로 보기 섹션

**Files:**
- Modify: `docs/iceberg-lab/tutorial.html` — `<section id="step7">` 내용 채움

- [ ] **Step 1: step7 섹션 콘텐츠 작성**

```html
<section id="step7" class="tut-step">
  <h2>07. 결과물 UI로 보기</h2>

  <p>
    시나리오 A는 로컬 파일 기반(SQLite 카탈로그 + Parquet)이라 "Iceberg 전용 웹 UI"는 없다.
    대신 결과물을 시각적으로 확인할 수 있는 네 가지 도구를 소개한다. 가장 추천하는 것은 <strong>DuckDB UI</strong>.
  </p>

  <h3>① DuckDB UI — 브라우저로 SQL + 시각화</h3>

  <p>
    DuckDB 1.2.1+에는 내장 웹 UI가 있다. <code>step6_duckdb.py</code>가 이미 DuckDB로 같은 테이블을 읽고 있으니
    가장 자연스러운 선택이다.
  </p>

  <pre><code># DuckDB CLI 바이너리 설치 후
cd iceberg-lab
duckdb -ui</code></pre>

  <p>
    브라우저가 열리면 다음 SQL을 붙여넣어 <code>step6_duckdb.py</code>와 같은 셋업을 한 뒤 자유롭게 조회한다.
  </p>

  <pre><code>INSTALL iceberg; LOAD iceberg;
SET unsafe_enable_version_guessing = true;

SELECT store_id, COUNT(*) AS rows, ROUND(SUM(price * qty), 2) AS revenue
FROM iceberg_scan('warehouse/lab/transactions', allow_moved_paths = true)
GROUP BY store_id
ORDER BY store_id;</code></pre>

  <p>이런 게 나와야 함: 브라우저에서 결과 표와 함께 차트 패널을 띄울 수 있고, 스냅샷별 조회도 가능하다.</p>

  <h3>② Parquet 파일 직접 보기 — VS Code 확장</h3>

  <p>
    VS Code에 <strong>parquet-viewer</strong> 확장(예: <code>dvirtz.parquet-viewer</code>)을 설치하면
    <code>warehouse/lab/transactions/data/**/*.parquet</code> 을 더블클릭만으로 표 형태로 열 수 있다.
    스키마/파티션 진화 후 디렉토리 구조 — 옛 unpartitioned 파일 vs <code>store_id=101/</code> 같은 새 파티션 디렉토리 —
    를 눈으로 확인하기에 가장 좋다.
  </p>

  <h3>③ 메타데이터 JSON 직접 열기 — Iceberg 내부 구조 학습용</h3>

  <pre><code>ls warehouse/lab/transactions/metadata/</code></pre>

  <ul>
    <li><code>*.metadata.json</code> — 스키마·스냅샷 히스토리·spec 목록이 모두 들어있는 핵심 파일. PyIceberg는 보통 <code>00000-...metadata.json</code> 같은 이름으로 쓴다.</li>
    <li><code>snap-*.avro</code> — manifest list. Avro 포맷이라 텍스트 뷰어로는 안 보임 — DuckDB로 읽거나
        <code>pyiceberg</code>의 inspect API로 풀어 보는 게 빠르다.</li>
    <li><code>*.parquet</code> — 실제 데이터 파일.</li>
  </ul>

  <p>
    JSON을 한 번 펼쳐보면 "field id가 무엇이고 어떻게 컬럼을 추적하는지" "spec_id가 어떻게 진화 이력을 기록하는지"
    가 단번에 이해된다.
  </p>

  <h3>④ SQLite 카탈로그 들여다보기</h3>

  <p>
    <code>catalog.db</code>를 <strong>DB Browser for SQLite</strong>나 <strong>DBeaver</strong>로 열면 PyIceberg가
    카탈로그를 어떻게 저장하는지 보인다. <code>iceberg_tables</code> 테이블에 "현재 metadata.json의 위치 포인터"만
    들어있다 — Iceberg 카탈로그의 책임이 그게 전부라는 것을 직접 확인할 수 있다.
  </p>

  <div class="callout info">
    <div class="callout-icon">i</div>
    <div class="callout-body">
      <div class="callout-title">진짜 "Iceberg 카탈로그 UI"를 보고 싶다면</div>
      <p>
        시나리오 B는 <strong>Trino + Iceberg + PostgreSQL</strong>로 넘어간다.
        PostgreSQL에는 실제 데이터가 아니라 Iceberg 카탈로그 포인터가 저장되고,
        Trino와 DuckDB가 같은 테이블을 읽는 흐름을 확인한다.
      </p>
    </div>
  </div>
</section>
```

- [ ] **Step 2: 브라우저 확인 + Commit**

```bash
git add docs/iceberg-lab/tutorial.html
git commit -m "docs(iceberg-lab): write '07 결과물 UI로 보기' section"
```

---

### Task 10: 부록 — 함정 노트 + 다음 단계

**Files:**
- Modify: `docs/iceberg-lab/tutorial.html` — `<section id="traps">` 와 `<section id="next">` 내용 채움

- [ ] **Step 1: traps 섹션 콘텐츠 작성**

```html
<section id="traps" class="tut-step">
  <h2>부록 A1. 함정 노트</h2>

  <p>실습 중에 만나거나, 만났어야 했던 함정 3개. 시나리오 B/C에서도 다시 만날 가능성이 높다.</p>

  <div class="callout warn">
    <div class="callout-icon">!</div>
    <div class="callout-body">
      <div class="callout-title">1. pyiceberg에 [sql] extra 없음 → sqlalchemy 별도 설치</div>
      <p>
        <code>pyiceberg==0.11.x</code> 기준 <code>pip install 'pyiceberg[sql]'</code>이 동작하지 않는다.
        <code>sqlalchemy</code>를 명시적으로 requirements에 넣어두는 것이 안전하다.
      </p>
    </div>
  </div>

  <div class="callout warn">
    <div class="callout-icon">!</div>
    <div class="callout-body">
      <div class="callout-title">2. PyIceberg SQL 카탈로그는 version-hint.text 안 만듦</div>
      <p>
        DuckDB로 직접 읽을 때 metadata 디렉토리에서 최신 metadata.json을 못 찾는다.
        <code>SET unsafe_enable_version_guessing = true;</code> 한 줄로 우회 가능. 시나리오 B에서는
        공유 카탈로그가 어떤 metadata 포인터를 관리하는지 더 명시적으로 확인한다.
      </p>
    </div>
  </div>

  <div class="callout warn">
    <div class="callout-icon">!</div>
    <div class="callout-body">
      <div class="callout-title">3. 시간여행 vs 현재 스냅샷의 스키마 차이</div>
      <p>
        <code>scan(snapshot_id=...)</code>는 <strong>그 시점의 스키마</strong>로 결과를 반환한다 — 진화 이후 추가된
        컬럼은 옛 스냅샷에 없다. 반면 현재 <code>scan()</code>은 옛 데이터 파일도 새 컬럼이 <code>null</code>로
        채워져 나온다. 두 동작 모두 정상이고, 어느 쪽이 필요한지 의식적으로 선택해야 한다.
      </p>
    </div>
  </div>
</section>

<section id="next" class="tut-step">
  <h2>부록 A2. 다음 단계</h2>

  <p>시나리오 A는 가장 단순한 형태(단일 엔진 + 로컬 카탈로그)다. 다음 두 단계가 남아 있다.</p>

  <ul>
    <li>
      <strong>시나리오 B</strong> — Trino + Iceberg + PostgreSQL(JDBC 카탈로그)로 공유 카탈로그를 띄우고,
      Trino가 쓴 Iceberg 테이블을 DuckDB가 읽는 구성. "여러 엔진이 같은 표준 테이블과 카탈로그를 본다"는
      MMDP 핵심 컨셉을 손으로 확인한다.
    </li>
    <li>
      <strong>시나리오 C</strong> — 외부 카탈로그를 "가상 카탈로그(virtual catalog)"처럼 등록해서
      Palantir Foundry의 페더레이션 컨셉을 흉내낸다. 스코프는 "가상 테이블 1개"로 좁혀 단순화한다.
    </li>
  </ul>

  <p>
    각각 별도 디렉토리(예: <code>iceberg-lab-b/</code>)에 구성하고, A의 결과물은 그대로 둔다.
  </p>

  <div class="page-nav">
    <a href="#overview">
      <div class="label">↑ 처음으로</div>
      <div class="title">00. 개요로 돌아가기</div>
    </a>
    <a class="empty"></a>
  </div>
</section>
```

- [ ] **Step 2: 브라우저 확인 + Commit**

```bash
git add docs/iceberg-lab/tutorial.html
git commit -m "docs(iceberg-lab): write trap notes and next steps appendix"
```

---

### Task 11: 최종 통합 검증

**Files:**
- Read-only check: `docs/iceberg-lab/tutorial.html`

- [ ] **Step 1: HTML 구문 검증**

Run:
```bash
python3 -c "import html.parser; p=html.parser.HTMLParser(); p.feed(open('docs/iceberg-lab/tutorial.html').read()); print('parsed ok'); import os; print('size:', os.path.getsize('docs/iceberg-lab/tutorial.html'), 'bytes')"
```
Expected: `parsed ok` 와 크기(대략 15~25KB). 예외 없이 종료되어야 한다.

- [ ] **Step 2: 사용자에게 브라우저 검증 요청**

다음 항목을 브라우저에서 직접 확인하도록 사용자에게 한 번 열어보게 한다:

1. 좌측 sidebar 11개 항목(00, 01~07, A1, A2)이 모두 보인다.
2. 각 항목 클릭 시 해당 섹션으로 부드럽게 스크롤된다.
3. 스크롤하며 본문이 움직일 때 sidebar의 active 강조가 따라 움직인다.
4. 모든 step이 동일한 4블록 구조(무엇을 하나 / 명령 / 이런 게 나와야 함 / 이해 포인트)를 갖는다 (overview·traps·next 제외).
5. 코드 블록(`<pre><code>`)이 기존 docs와 같은 톤으로 렌더링된다.
6. callout 박스(info, note, warn)가 기존 docs와 같은 색상으로 보인다.
7. 페이지 폭을 ~900px 이하로 줄였을 때 sidebar가 본문 위로 이동(reflow)하고 깨지지 않는다.

문제가 있으면 해당 task로 돌아가서 수정 후 재커밋한다.

- [ ] **Step 3: 최종 커밋 (수정 사항이 있을 경우만)**

```bash
git status                          # clean이면 추가 커밋 불필요
git add docs/iceberg-lab/tutorial.html
git commit -m "docs(iceberg-lab): polish tutorial.html after browser review"
```

---

## Self-Review 노트

- **Spec coverage**: 스펙의 step 목록(00~07 + 함정)과 plan task 매핑 — Task 2(00), Task 3(01), Task 4(02), Task 5(03), Task 6(04), Task 7(05), Task 8(06), Task 9(07), Task 10(함정 + 다음 단계). 빠진 섹션 없음.
- **Skeleton & 인터랙션**: Task 1에 sidebar, sticky, IntersectionObserver, smooth scroll, breadcrumb/page-tag 모두 포함.
- **스타일 재사용**: 모든 task가 기존 `callout` / `page-tag` / `breadcrumb` / `page-nav` 클래스를 활용. 새로 만든 클래스는 `tut-` 접두어로 격리.
- **placeholder 없음**: 모든 step에 실제 HTML 코드 블록이 포함됨. TBD/TODO/"appropriate" 없음.
- **YAGNI 준수**: 다크모드/검색/인쇄/스크린샷/실제 stdout 캡처 모두 제외.
- **commit 빈도**: task 당 1개 commit. 11개 task → 약 10~11 commits.
