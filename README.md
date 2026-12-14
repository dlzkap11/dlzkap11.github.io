# 게임 개발자 포트폴리오

> 구현 다음의 불편까지 고민하는 개발자

입사지원서를 홈페이지로 옮긴 포트폴리오 사이트입니다. GitHub Pages로 배포됩니다.

## 컨셉 — 패치노트

| 단계 | 의미 |
| --- | --- |
| `v1.0 구현` | 기능을 만든다 |
| `불편 발견` | 직접 써 보며 플레이어·팀원·미래의 나가 겪을 불편을 찾는다 |
| `v1.1 개선` | 불편을 줄이고, 결과를 수치로 남긴다 |

## 구조

```
index.html               About me — 메인 (인적사항 · 학력/교육 · 기술 · 일하는 방식)
projects.html            프로젝트 목록
projects/project-1.html  프로젝트 상세 (2, 3 동일 구조)
assets/js/projects.js    오른쪽 "프로젝트 바로가기" 목록 (이름 · 썸네일 · 링크)
assets/js/main.js        테마 전환, 스크롤 애니메이션, 목차 강조, 바로가기, 뒤로가기
assets/css/style.css     전체 스타일 (라이트/다크 테마 변수 포함)
assets/fonts/pretendard  Pretendard 폰트 (OFL)
assets/img/              이미지·GIF를 넣을 폴더
```

- 오른쪽 프로젝트 바로가기는 `assets/js/projects.js` 한 곳만 고치면 모든 페이지에 반영됩니다. (화면 폭 1400px 이상에서 표시)
- 상단 메뉴와 연락처(footer)는 페이지마다 들어 있으므로, 수정할 때는 모든 HTML 파일에서 함께 바꿔 주세요.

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
