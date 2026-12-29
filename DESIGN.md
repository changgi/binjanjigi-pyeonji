# DESIGN — 빈칸지기

## 색 (color / palette)

- 종이: `--paper #f8f2e4`, `--paper-2 #efe4cd`, 카드 `--card #fffbf0` — 오래된 편지지 같은 따뜻한 종이 톤.
- 먹: `--ink #1c2622`, 보조 `--ink-soft #44514b`.
- 다갈(주): `--pine #3a2f22`, `--pine-2 #5a4a35` — 제목·단추·표 머리.
- 주칠(강조): `--persimmon #8c3b22`, `--persimmon-ink #6f2c16` — 빈칸 단추·날짜·링크.
- 상태: 통과 `--good #1c6a43` / `--good-bg #e7f2ea`, 반려 `--bad #a3271b` / `--bad-bg #fbeae7`, 신뢰도 중간 `#fbf1e3`.
- 대비: 본문·보조글·표·배지·빈칸 단추 모두 WCAG AA 4.5:1 이상(실측 최저 6.6:1).

## 글꼴 (typography)

- 제목·편지 본문: `--serif` (Noto Serif KR · Noto Serif CJK KR · Nanum Myeongjo · Batang) — 고문서 활자 느낌.
- 본문·단추·라벨: `--sans` (Apple SD Gothic Neo · Malgun Gothic · Noto Sans KR) — 시스템 글꼴만, 외부 글꼴 호출 0.
- 크기: 본문 18px, 편지 본문 `--letter-size` 기본 28px(읽기 돋보기 22~44px), 상세 문장 1.25rem(20px), 후보 글자 1.9rem, h1 clamp(1.75rem, 4.6vw, 3rem).
- 편지 행간 1.95 — 긴 옛 글을 눈으로 따라가기 쉽게.

## 간격 (spacing / layout)

- 본문 최대 폭 1120px, 쪽 여백 20px. 섹션 위 여백 44px.
- 편지·상세 2단: 1열(모바일) → 960px 이상에서 편지 1.35fr + 후보 패널 1fr.
- 편지 카드 안쪽 여백 24px, 문단 사이 0.9em.
- 반지름 8~16px, 초점 테두리 3px `--focus`.

## 컴포넌트 (components)

- `.tabs` / `.tab` — 편지 3통 탭(role=tab, aria-selected), 48px 높이.
- `.zoom` — 읽기 돋보기: `A−`/`A+`(56px) + `input[type=range]`(44px 높이) + px 라벨.
- `.letter` / `.letter-body` — 편지 본문. 안의 `.blank-btn`(□ 단추, 48px, 점선 테두리, 활성 시 주칠 채움).
- `.detail` — 후보 패널: `.detail-sentence`, `.cands .cand`(순위 배지·큰 글자·근거 유형 칩·신뢰도 칩 `.conf.high/mid/low`·근거 설명), 미확정 경고, `.guess-box`(직접 넣어 보기).
- `.allblanks` — 빈칸 12곳 표(문장·1순위 후보·근거 유형·신뢰도).
- 표(`table`) — 실측표, 좁은 화면에서는 `.table-wrap` 안에서 가로 스크롤.

## 접근성 (accessibility)

- `lang="ko"`, 단일 h1, 건너뛰기 링크(`.skip-link`), `:focus-visible` 3px 외곽선.
- 44px 이상 터치 대상(빈칸 단추 48px, 슬라이더 44px, 탭 48px), `touch-action: manipulation`, `prefers-reduced-motion`에서 움직임 끔.
- 대비 4.5:1 이상(최저 6.6:1), 색만으로 뜻을 전하지 않음(칩·배지에 글자, 신뢰도 표기).
- 빈칸 단추에 `aria-label="빈칸 N — 후보 보기"`, `aria-pressed`; 후보 패널·편지 본문 `aria-live="polite"`.
- 390px·375px·320px 가로 넘침 0.
- 인쇄(`@media print`) 규칙은 공통 CSS에 있으나 이 앱의 주요 출력은 화면 읽기다.
