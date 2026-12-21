# 작업 규칙

게임 개발자 포트폴리오 사이트 (GitHub Pages, https://dlzkap11.github.io). 입사지원서를 홈페이지로 옮긴 사이트다.

## 내용
- 채워야 할 내용을 임시 문장으로 채우지 않는다. `todo` / `todo-block` / `ph-media` 표시(보라색 점선)로 남긴다.
- 모르는 내용은 임의로 채우지 말고 먼저 묻는다.
- 프로젝트 상세 페이지의 문장은 포트폴리오 원문(`tools/src/*.md`) 그대로 쓴다. 배치만 바꾼다.
- 직군 표기는 "게임 개발자".
- 프로젝트 순서는 항상 최신순.
- 자기소개서 지원동기는 회사 이름 없는 일반형.

## 작업 방식
- 수정 전에 계획을 보고하라고 할 때는 바로 고치지 않고 계획(필요하면 이미지)부터 보여 준다.
- 말투는 담백하게. 농담하지 않는다.

## 만들기
- HTML은 `tools/build.py`가 만든다. 공통 메뉴·footer·프로젝트 페이지는 스크립트에서 고친 뒤 다시 만든다.
  - `python3 tools/build.py .` (전체) / `python3 tools/build.py . projects` (프로젝트만) / `about`, `letter`, `qa` (게임 QA 사이트 `qa/`)
  - CSS · JS를 고쳤으면 전체를 다시 만든다 (주소의 ?v= 버전 표시가 바뀌어야 브라우저 캐시가 갱신된다).
  - HTML에 직접 채운 내용은 다시 만들면 덮어써진다. 직접 채운 페이지는 스크립트의 같은 자리도 함께 고친다.
- 새 프로젝트: `tools/src/<slug>.md` 추가 → `tools/build.py`의 `PROJECTS` 맨 앞(최신순)에 항목 추가 → 이미지는 `assets/img/projects/<slug>/`(WebP), PDF는 `assets/pdf/<slug>.pdf`.
- 확인: `python3 -m http.server 8000` 후 브라우저에서 본다.
