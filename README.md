# 게임 클라이언트 개발자 포트폴리오

> 구현 다음의 불편까지 고민하는 개발자

GitHub Pages로 배포되는 정적 포트폴리오 사이트입니다. 빌드 과정 없이 HTML/CSS/JS만으로 구성되어 있습니다.

## 컨셉 — 패치노트

| 단계 | 의미 |
| --- | --- |
| `v1.0 구현` | 기능을 만든다 |
| `불편 발견` | 직접 써 보며 플레이어·팀원·미래의 나가 겪을 불편을 찾는다 |
| `v1.1 개선` | 불편을 줄이고, 결과를 수치로 남긴다 |

## 구조

```
index.html              홈 (첫 화면 소개 + 연락처)
about.html              About me (소개 · 일하는 방식 · 기술 · 경험)
projects.html           프로젝트 목록 (팀/개인 필터)
projects/project.html   프로젝트 상세 템플릿 (프로젝트마다 복사해서 사용)
assets/css/style.css    전체 스타일 (라이트/다크 테마 변수 포함)
assets/js/main.js       테마 전환, 스크롤 애니메이션, 목차 강조, 프로젝트 필터
assets/fonts/pretendard Pretendard 폰트 (OFL)
assets/img/             이미지·GIF를 넣을 폴더
```

> 연락처(footer)와 상단 메뉴는 페이지마다 복사되어 있으므로, 수정할 때는 모든 HTML 파일에서 함께 바꿔 주세요.

## 내용 채우기

보라색 점선으로 표시된 곳이 **채워야 할 내용**입니다.

- `class="todo"` — 짧은 텍스트 자리. 내용을 넣고 `<span class="todo ...">` 태그를 지웁니다.
- `class="todo-block"` — 문단 자리. `<p>` 문단으로 교체합니다.
- `class="ph-media"` — 이미지/영상 자리. `<img src="assets/img/...">` 등으로 교체합니다.

남은 항목 찾기:

```bash
grep -rn "todo\|ph-media" --include=*.html .
```

## 로컬에서 보기

```bash
python3 -m http.server 8000
```
