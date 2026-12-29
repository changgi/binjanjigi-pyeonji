# SECURITY — 빈칸지기 (binjanjigi-pyeonji 위협 모델)

## 자산 (asset / 보호 대상)

- 사용자가 입력하는 글자·편지 내용 — 브라우저 밖으로 나가지 않는다. 저장소의 편지 3통은 모두 가상이지만, 실제 사용 시에는 집안 문서가 될 수 있다.
- 후보·근거·신뢰도의 무결성(원문 □를 덮거나, 추정을 확정처럼 보이게 하지 않는 것).
- 저장소 자체(공개돼도 비밀·실제 개인정보가 없어야 함).

## 행위자 (actor / 위협 주체)

- 입력 칸(직접 넣어 보기)에 스크립트·HTML을 넣어 화면을 바꾸려는 악의적 입력.
- 가상 편지에 실제 집안 문서·실제 인명을 섞어 올리려는 실수.
- 저장소·CI에 비밀 키를 커밋하려는 실수.

## 신뢰 경계 (trust boundary)

- 브라우저 안(정적 HTML/CSS/JS + `data/letters.json`)이 유일한 실행 경계다. 서버·외부 API·분석 도구·쿠키 호출이 없다.
- 편지 본문·후보·근거는 `textContent`로만 DOM에 넣는다(`innerHTML` 사용 0). 사용자가 넣은 글자는 후보 목록과 문자열 비교만 하고 화면에 다시 그대로 꽂지 않는다.
- `data/letters.json`·`reports/benchmark.json`은 저장소가 정한 정적 자산이고, 브라우저는 같은 출처의 fetch만 한다.

## 위협 (STRIDE)

- **Spoofing**: 없음 — 로그인·계정이 없다.
- **Tampering**: 입력값을 HTML로 해석하지 않는다. 모든 텍스트는 `textContent`로 만든다.
- **Repudiation**: 기록을 서버에 남기지 않는다(저장 없음).
- **Information disclosure**: 입력한 글자를 네트워크로 보내지 않는다. 저장소에는 가상 편지만 있다(실제 문서·실제 인명 0건).
- **Denial of service**: 정규식 없이 단순 배열 연산만 하므로 긴 입력에도 선형 시간이다. `maxlength="2"`로 입력도 짧게 묶는다.
- **Elevation of privilege**: 없음 — 권한·계정 개념이 없다.

## 비밀 (secret / 키 관리)

- API 키·토큰·비밀번호·인증서를 전혀 쓰지 않는다(외부 호출 0). CI는 `GITHUB_TOKEN`만 gitleaks에 넘기고, gitleaks가 저장소 이력을 스캔한다.
- 편지 본문·인물·지명은 지어낸 값이며 실제 문서·실제 인물과 겹치지 않게 만들었다.

## 신고 (report)

- 보안 문제를 찾으면 GitHub 저장소 `changgi/binjanjigi-pyeonji`의 Issues에 제목 「[security]」로 알려 주세요. 공개가 곤란한 내용은 저장소 소유자에게 GitHub을 통해 비공개로 전달해 주세요.
- 이 저장소는 정적 데모이며 실제 집안 문서·인명을 받지 않는다. 실제 문서 내용을 이슈에 적지 마세요.
