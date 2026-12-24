# 게임 개발자 포트폴리오

> 구현 다음의 불편까지 고민하는 개발자

### [🔗 홈페이지 바로가기](https://dlzkap11.github.io)

### [🔗 게임 QA 지원용 페이지 바로가기](https://dlzkap11.github.io/qa/)

입사지원서를 홈페이지로 옮긴 포트폴리오 사이트입니다. GitHub Pages로 배포됩니다.
이 사이트는 Claude Code와 함께 만들었습니다.

## 컨셉 — 패치노트

| 단계 | 의미 |
| --- | --- |
| `v1.0 구현` | 기능을 만든다 |
| `불편 발견` | 직접 써 보며 플레이어·팀원·미래의 나가 겪을 불편을 찾는다 |
| `v1.1 개선` | 불편을 줄이고, 결과를 수치로 남긴다 |

## 구조

```
index.html                 About me — 메인 (인적사항 · 학력/교육 · 프로젝트 · 자기소개서 · 기술)
qa/                        게임 QA 지원용 사이트 (About me · 프로젝트 목록 · 상세 페이지를 따로 둔다. assets/는 함께 씀)
projects.html              프로젝트 목록 (최신순)
cover-letter.html          예전 자기소개서 주소 → index.html#letter 로 넘김
projects/pomunculus.html   프로젝트 상세 — Pomunculus
projects/udtt.html         프로젝트 상세 — U.D.T.T Tower Company
assets/js/projects.js      프로젝트 목록 (이름 · 기간 · 한 줄 소개 · 썸네일 · 링크)
assets/js/main.js          테마 전환, 스크롤 애니메이션, 목차 강조, 바로가기, 뒤로가기, 이미지 크게 보기
assets/css/style.css       전체 스타일 (라이트/다크 테마 변수 포함)
assets/img/projects/       프로젝트 이미지 (프로젝트별 폴더)
assets/pdf/                프로젝트별 포트폴리오 PDF
assets/fonts/pretendard    Pretendard 폰트 (OFL)
tools/build.py             모든 HTML을 만드는 스크립트 (공통 메뉴 · footer 포함)
tools/mdpage.py            포트폴리오 md → 프로젝트 상세 페이지 변환
tools/src/                 프로젝트 포트폴리오 원문 (md)
CLAUDE.md                  작업 규칙
```

- `assets/js/projects.js` 한 곳만 고치면 **오른쪽 프로젝트 바로가기**(모든 페이지, 화면 폭 1400px 이상)와 **About me > 프로젝트**에 함께 반영됩니다.
- 상단 메뉴와 연락처(footer)는 모든 페이지에 들어갑니다. `tools/build.py`에서 고친 뒤 다시 만들면 한 번에 바뀝니다.

## 페이지 다시 만들기

```bash
pip install pillow
```

```bash
python3 tools/build.py .
```

- `python3 tools/build.py . projects`처럼 일부만 만들 수 있습니다 (`about`, `qa`, `letter`, `projects`).
- 게임 QA 사이트(`qa/`) About me의 작업 카드는 `tools/build.py`의 `QA_CASES`에 있습니다. 문장은 포트폴리오 원문 그대로이고, 카드 제목만 붙였습니다.
- 다시 만든 페이지는 HTML을 직접 고친 내용이 덮어써집니다. HTML에 직접 채운 페이지는 스크립트의 같은 자리도 함께 고치거나, 그 페이지는 빼고 실행해 주세요.

## 프로젝트 페이지

- 프로젝트 상세 페이지는 프로젝트별 포트폴리오 문서(md)를 웹 형식으로 옮긴 것입니다. 문장은 문서 그대로이고, 배치만 웹에 맞게 바꿨습니다.
- 장마다 **기능 설명 → 구현 내용 → 기술 선택 이유 → 결과** 순서이고, 결과의 한계·다음 단계는 "Next patch" 상자로 묶었습니다.
- 이미지는 클릭하면 크게 볼 수 있습니다.
- **순서는 항상 최신순**입니다. 새 프로젝트는 `projects.js`, 프로젝트 목록, 상세 페이지의 이전/다음 링크에서 맨 앞에 넣어 주세요.
- 상세 페이지의 `PDF로 보기`는 `assets/pdf/`의 프로젝트별 PDF를 엽니다.

## 자기소개서

- 포트폴리오는 "무엇을 만들었나", 자기소개서는 "어떻게 생각하고 일하는 사람인가"를 맡습니다.
- 흐름: 이런 개발자가(자기소개) → 이런 팀에서 기여·성장하고 싶고(지원동기) → 그럴 수 있다는 근거(역량)
- 지원동기는 공개 사이트이므로 **회사 이름 없는 일반형**으로 씁니다. 회사별 문항은 이 내용을 재료로 사이트 밖에서 재배치합니다.
- 문항마다 **한 편의 글**입니다. 문단마다 소제목을 붙입니다.
- 본문은 `tools/build.py`의 `LETTER_INTRO`(자기소개)와 `LETTER_COMPETENCY`(역량)에 (문단 소제목, [문단…]) 순서로 있습니다. 고친 뒤 `python3 tools/build.py . letter`로 다시 만듭니다.
- 지원동기는 아직 보라색 안내 상자(`letter_q`)입니다. 쓸 때는 다른 두 문항처럼 `letter_essay`로 바꿉니다.
- **글자 수 보기**: 문항별·전체 글자 수(공백 포함/제외)를 보여 줍니다. 소제목과 '채워야 할 내용' 표시는 세지 않습니다.
- **인쇄 / PDF 저장**: 메뉴·목차 등을 빼고 A4에 이어지는 문서로 인쇄합니다. 브라우저 인쇄 창에서 "PDF로 저장"을 고르면 됩니다.

## 내용 채우기

보라색 점선으로 표시된 곳이 **채워야 할 내용**입니다.

- `class="todo"` — 짧은 텍스트 자리. 내용을 넣고 `<span class="todo ...">` 태그를 지웁니다.
- `class="todo-block"` — 문단 자리. `<p>` 문단으로 교체합니다.
- `class="ph-media"` — 이미지/영상 자리. `<img src="assets/img/...">` 등으로 교체합니다.
- `class="skill__icon"` — 기술 아이콘 자리. 아이콘 이미지로 교체합니다.

남은 항목 찾기:

```bash
grep -rn "todo\|ph-media\|skill__icon" --include=*.html .
```

## 로컬에서 보기

```bash
python3 -m http.server 8000
```
