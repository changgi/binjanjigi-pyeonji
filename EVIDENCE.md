# 증빙 — 빈칸지기 (binjanjigi-pyeonji)

2026-12-29 · 저장소 `changgi/binjanjigi-pyeonji` · 라이브 https://changgi.github.io/binjanjigi-pyeonji/

## 1. 무엇을 확인했나 (요약)

| 항목 | 명령 | 결과 |
| --- | --- | --- |
| 가상 편지 3통·빈칸 12곳 생성 | `python3 scripts/build_letters.py` | 3통 · 12곳 · top-1 9/12 · top-3 12/12 |
| 단위 시험 | `python3 -m unittest discover -s tests -p "test_*.py"` | 14개 통과 |
| 실측 게이트 | `python3 scripts/benchmark.py --gate --no-write` | 게이트 6/6 PASS · top-3 0.0% → 100.0% · 30.0분 → 3.0분 |
| 문서 숫자 대조 | `python3 scripts/verify_doc_sync.py --gate` | 어긋남 0 |
| 화면 E2E (Chromium) | `python3 tests/e2e_ui.py --base http://127.0.0.1:8803 --shots docs/screenshots` | 24/24 통과 (JS↔Python 12곳 일치 포함) |
| 화면 품질 점검 | `python3 tests/ui_audit.py --base http://127.0.0.1:8803 --out docs/ui-craft-local.json` | 27/27 · 100.0점 A+ |
| 저장소 표준 lint | `repo_standard.py lint --project . --json .verify/lint.json --md .verify/lint.md` | RS-1~RS-10 100.0 |
| verify 레시피 실행 | `repo_standard.py run --project . --out .verify` | PASS |
| 라이브 | `curl -s -o /dev/null -w "%{http_code}" https://changgi.github.io/binjanjigi-pyeonji/` | 200 |
| GitHub Actions CI | `.github/workflows/ci.yml` (push main) | **success** (run 52474622757) |

## 2. 실측 숫자 (reports/benchmark.json)

- 가상 편지 3통 · 빈칸 12곳 · 7회 반복 모두 동일.
- Before(단순 규칙): top-3 재현율 0.0% · top-1 0.0% · MRR 0.0 · 근거 적중 0.0% · 30.0분.
- After(빈칸지기): top-3 재현율 100.0% (12/12) · top-1 75.0% (9/12) · MRR 0.861 · 근거 적중 100.0% (12/12) · 3.0분.
- top-3 재현율 100.0%p 향상 · top-1 75.0%p · MRR 0.861 · 시간 27.0분 절약(90.0% 단축, 10.0배).
- 정답 순위 분포: 1순위 9곳 · 2순위 2곳 · 3순위 1곳.
- 소요 시간은 `TIME_MODEL` 가정에 따른 모델값(실측 타이머 아님), 수치는 내부 시나리오 실측(실사용자 수 아님), 고증·감정 아님.

## 3. 화면 시험 (tests/e2e_ui.py · 24/24)

- h1 하나 · 편지 탭 3개 · 첫 편지 빈칸 4곳 · 제목 일치.
- JS 엔진(`src/engine.js`)과 Python 엔진(`scripts/engine_py.py`)이 12곳 모두 같은 후보 순위.
- L1-B1 → 후보 ['곡','감','갱'] · 근거 유형 '관용구·투식' · 신뢰도 칩 · 활성 빈칸 표시.
- 직접 넣어 보기: '곡' → 1순위, '황' → 후보 3안에 없는 글자.
- L1-B4(정답 '급' 2순위) 후보 ['빨','급','속'] · L3-B12(정답 '산' 3순위) 후보 ['길','들','산'].
- 편지 2 전환 후 빈칸 번호 5/12로 이어짐.
- 읽기 돋보기 28→30→40px (computed font-size 30 → 40).
- 빈칸 12곳 표 12행.
- 390px · 375px 가로 넘침 0 · 터치 대상 44px 이상 0건 위반 · 편지 글씨 28px · 페이지 오류 0 · 콘솔 오류 0.
- 결과: `docs/screenshots/e2e-results.json`, 사진 8장(`docs/screenshots/01~08-*.png`).

## 4. 화면 품질 (tests/ui_audit.py · 27/27 · 100.0 A+)

- 단일 h1 · footer · lang=ko · viewport · theme-color · OG 이미지 · twitter:card · favicon · skip link · img alt 0건.
- prefers-reduced-motion · :focus-visible · transition:all 없음 · touch-action: manipulation · @media print 규칙.
- 대비 최저 6.6:1 (AA 4.5:1 이상, 4.5:1 미만 0개).
- 본문 18px · 편지 글씨 28px · 상세 문장 20px · 단추 18px.
- 390px · 375px · 320px 가로 넘침 0.
- 결과: `docs/ui-craft-local.json`.

## 5. 산출물

- `reports/benchmark.json` — 실측 원본
- `docs/screenshots/og-cover.png` — 공유 카드 1200×630
- `docs/screenshots/01-desktop-hero.png` · `02-desktop-blank-detail.png` · `03-desktop-letter2.png` · `04-desktop-letter3.png` · `05-desktop-zoom40.png` · `06-desktop-allblanks.png` · `07-mobile-390-letter.png` · `08-mobile-390-detail.png`
- `docs/ui-craft-local.json` · `docs/screenshots/e2e-results.json`
- `.verify/lint.json` · `.verify/lint.md` · `.verify/verify-report.json` · `.verify/verify-report.md`
- 로컬 배포 zip: `deliverables/ai-bulssi-taesanji-20261229/binjanjigi-pyeonji_20261229.zip`
