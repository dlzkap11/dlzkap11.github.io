"""포트폴리오 HTML 생성 스크립트.
공통 head / nav / footer 를 한 곳에서 만들어 각 페이지에 넣습니다.

사용법 (저장소 루트에서):
    python3 tools/build.py .                 모든 페이지 다시 만들기
    python3 tools/build.py . projects        프로젝트 목록 · 상세 · projects.js만
    python3 tools/build.py . about letter    About me, 자기소개서만
    python3 tools/build.py . qa              게임 QA 사이트(qa/)만

CSS · JS를 고친 뒤에는 전체를 다시 만들어야 모든 페이지의 버전 표시(?v=)가 바뀝니다.
주의: 다시 만든 페이지는 HTML을 직접 고친 내용이 덮어써집니다.
      HTML에서 직접 채운 페이지는 이 스크립트의 같은 자리도 함께 고치거나, 그 페이지는 빼고 실행하세요.
필요: Python 3, Pillow (pip install pillow)"""
import sys, os, re, html, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mdpage

OUT = sys.argv[1]
ONLY = set(sys.argv[2:]) or {'about', 'qa', 'projects', 'letter'}

# 페이지 위치에서 저장소 루트(assets/)까지 더 올라갈 경로. 게임 QA 사이트(qa/)를 만들 때만 '../'.
UP = ''
DESC = '구현 다음의 불편까지 고민하는 게임 개발자 포트폴리오'

def asset_v(rel):
    """파일 내용으로 만든 버전 표시. 파일이 바뀌면 주소가 바뀌어 브라우저가 옛 캐시를 쓰지 않는다."""
    if rel.endswith('projects.js'):
        data = write_projects_js().encode('utf-8')
    else:
        data = open(os.path.join(OUT, rel), 'rb').read()
    return hashlib.md5(data).hexdigest()[:8]

def T(text, sm=True, dark=False):
    cls = 'todo' + (' todo--sm' if sm else '') + (' todo--dark' if dark else '')
    return f'<span class="{cls}">{text}</span>'

def head(title, root):
    return f'''<!DOCTYPE html>
<html lang="ko" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title}</title>
  <meta name="description" content="{DESC}" />
  <link rel="stylesheet" href="{root}{UP}assets/fonts/pretendard/pretendard.css" />
  <link rel="stylesheet" href="{root}{UP}assets/css/style.css?v={asset_v('assets/css/style.css')}" />
  <script>
    // 페이지가 그려지기 전에 저장된 테마를 적용해 깜빡임을 막습니다.
    (function () {{
      document.documentElement.classList.add('js');
      var t = localStorage.getItem('theme');
      if (!t) t = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
      document.documentElement.setAttribute('data-theme', t);
    }})();
  </script>
</head>'''

def body_open(root, page, project_id=''):
    pid = f' data-project="{project_id}"' if project_id else ''
    return f'''<body data-root="{root}" data-assets="{root}{UP}" data-page="{page}"{pid}>
  <!--
    ※ 편집 안내
    - 보라색 점선 상자(class="todo", "todo-block", "ph-media")가 채워야 할 자리입니다.
    - 내용을 채운 뒤에는 todo 관련 class를 지우고 일반 텍스트/이미지로 바꿔 주세요.
    - 오른쪽 프로젝트 바로가기는 assets/js/projects.js 한 곳에서 관리합니다.
  -->'''

# 인적사항 (공통)
NAME = '권민수'
EMAIL = 'dlzkap11@gmail.com'
PHONE = '010-3706-4513'
GITHUB = 'https://github.com/dlzkap11'

def nav(root, active, home='index.html'):
    def link(href, label, key):
        cur = ' class="is-active" aria-current="page"' if key == active else ''
        return f'<a href="{root}{href}"{cur}>{label}</a>'
    return f'''
  <!-- ===== 상단 내비게이션 ===== -->
  <header class="nav">
    <div class="nav__inner container">
      <a href="{root}{home}" class="nav__logo" aria-label="홈으로">
        <svg class="nav__mark" viewBox="0 0 24 24" aria-hidden="true"><path d="M3.5 10.5 12 3.5l8.5 7"/><path d="M5.5 9v10.5a1 1 0 0 0 1 1h4v-6h3v6h4a1 1 0 0 0 1-1V9"/></svg>
        <span class="nav__name">Home</span>
      </a>

      <nav class="nav__links" aria-label="주요 메뉴">
        {link(home, 'About me', 'about')}
        {link('projects.html', '프로젝트', 'projects')}
      </nav>

      <div class="nav__actions">
        <button class="icon-btn" id="themeToggle" type="button" aria-label="다크 모드 전환">
          <svg class="i-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>
          <svg class="i-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
        </button>
      </div>
    </div>
  </header>'''

def footer(root):
    return f'''
  <!-- ===== CONTACT / FOOTER ===== -->
  <footer class="footer" id="contact">
    <div class="container">
      <p class="footer__kicker">Contact</p>

      <div class="footer__grid">
        <dl class="footer__contact">
          <div><dt>이메일</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
          <div><dt>전화</dt><dd>{PHONE}</dd></div>
        </dl>
        <ul class="footer__links">
          <li><a href="{GITHUB}" target="_blank" rel="noopener">GitHub ↗</a></li>
        </ul>
      </div>

      <div class="footer__bottom">
        <div class="footer__credit">
          <span>© 2026 {NAME}</span>
          <span class="footer__made">이 사이트는 Claude Code와 함께 만들었습니다.</span>
        </div>
        <a href="#top" class="to-top">맨 위로 ↑</a>
      </div>
    </div>
  </footer>

  <script src="{root}{UP}assets/js/projects.js?v={asset_v('assets/js/projects.js')}"></script>
  <script src="{root}{UP}assets/js/main.js?v={asset_v('assets/js/main.js')}"></script>
</body>
</html>
'''

GITHUB_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-3.2 19.5c.5.1.7-.2.7-.5v-1.7c-2.8.6-3.4-1.3-3.4-1.3-.4-1.2-1.1-1.5-1.1-1.5-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.5 2.3 1.1 2.9.8.1-.6.3-1.1.6-1.3-2.2-.3-4.6-1.1-4.6-5a3.9 3.9 0 0 1 1-2.7 3.6 3.6 0 0 1 .1-2.7s.8-.3 2.8 1a9.6 9.6 0 0 1 5 0c2-1.3 2.8-1 2.8-1 .4 1 .2 1.9.1 2.7a3.9 3.9 0 0 1 1 2.7c0 3.9-2.4 4.7-4.6 5 .4.3.7.9.7 1.9V21c0 .3.2.6.7.5A10 10 0 0 0 12 2z"/></svg>'

# 학력 · 교육: 한 카드에 함께, 최신순. (기간, 구분, 이름, 설명)
EDU = [
    ('2026.06 – 2026.12', '교육', 'Unity 부트캠프', '디벨로켓 게임 아카데미 · 수료 예정'),
    ('2017.03 – 2024.08', '학력', '청운대학교 · 컴퓨터공학', '졸업'),
]
EDU_ROWS = ''.join(f'''
              <li class="edu__item">
                <span class="edu__date">{date}</span>
                <div class="edu__body">
                  <span class="edu__kind">{kind}</span>
                  <strong>{name}</strong>
                  <p>{desc}</p>
                </div>
              </li>''' for date, kind, name, desc in EDU)

# 기술: 포트폴리오(tools/src/*.md)에 있는 내용만. where = (표시 이름, 링크)
P1, P2 = 'projects/pomunculus.html', 'projects/udtt.html'
DEV_SKILLS = [
    ('Engine', [
        ('Unity 6', '프로젝트 클라이언트 개발', [('Pomunculus', P1), ('U.D.T.T', P2)]),
        ('에디터 확장', '인스펙터에서 포션 효과 조합', [('Pomunculus 01', P1 + '#work-1')]),
        ('물리 (Rigidbody · SphereCast)', '포물선 투척 · 착탄 오차 보정', [('Pomunculus 03', P1 + '#work-3')]),
        ('Tilemap · Rule Tile', '타일 기반 맵 구성', [('U.D.T.T 02', P2 + '#work-2')]),
    ]),
    ('Language · Design', [
        ('C#', '추상 클래스 · SerializeReference 기반 효과 구조', [('Pomunculus 01', P1 + '#work-1')]),
        ('제네릭 FSM', '플레이어 상태 · 선입력 · 캔슬', [('Pomunculus 02', P1 + '#work-2')]),
        ('MVP 패턴', '플레이어와 HUD 분리', [('Pomunculus 04', P1 + '#work-4')]),
        ('A* 경로 탐색', '적 이동 경로 탐색', [('U.D.T.T 02', P2 + '#work-2')]),
    ]),
    ('Network · Backend', [
        ('Photon PUN 2', '맵 선택 · 투사체 동기화', [('U.D.T.T 01', P2 + '#work-1'), ('Pomunculus 03', P1 + '#work-3')]),
        ('Firebase', '회원가입 · 로그인, 유저 맵 저장', [('U.D.T.T 01', P2 + '#work-1'), ('U.D.T.T 03', P2 + '#work-3')]),
    ]),
    ('Tools · Collaboration', [
        ('Git · GitHub', '버전 관리', []),
        ('Claude Code', '코드 리뷰 · 원인 분석', []),
    ]),
]

def with_from(href, sid):
    """프로젝트 링크에 ?from=을 붙여, 상세 페이지에서 돌아오기 버튼을 띄운다."""
    path, _, frag = href.partition('#')
    return f'{path}?from={sid}' + (f'#{frag}' if frag else '')

def skills_html(prefix, groups):
    """기술 목록. prefix는 항목 id 앞부분."""
    no = 0; out = ''
    for title, rows in groups:
        lis = ''
        for n, u, where in rows:
            no += 1
            sid = f'{prefix}{no}'
            chips = ''.join(f'<a href="{with_from(href, sid)}">{label}</a>' for label, href in where)
            lis += f'''
                <li id="{sid}">
                  <div class="skill__top"><strong class="skill__name">{n}</strong><span class="skill__where">{chips}</span></div>
                  <p class="skill__use">{u}</p>
                </li>'''
        out += f'''
            <div class="skill-group reveal">
              <h3>{title}</h3>
              <ul>{lis}
              </ul>
            </div>'''
    return out

# =====================================================================
# About me (index.html)
# =====================================================================
def page_index():
    root = ''
    edu_rows = EDU_ROWS
    skills = skills_html('skill-', DEV_SKILLS)

    main = f'''
  <main id="top">
    <!-- ===== HERO: 인적사항 ===== -->
    <section class="hero hero--profile" id="home">
      <div class="container hero__grid">
        <div class="hero__copy">
          <p class="eyebrow reveal"><span class="dot"></span><span>게임 개발자 포트폴리오</span></p>

          <h1 class="hero__title reveal">
            <span class="line"><span class="done">구현</span> 다음의</span>
            <span class="line"><mark class="friction">불편</mark>까지</span>
            <span class="line">고민하는 개발자</span>
          </h1>

          <p class="hero__who reveal">{NAME} <span class="hero__role">/ 게임 개발자</span></p>
          <p class="hero__lead reveal">
            기능이 동작하는 것에서 멈추지 않고,<br />
            그 기능을 <strong>쓰는 사람</strong>이 어디서 멈칫하는지까지 봅니다.
          </p>

          <dl class="profile reveal">
            <div><dt>이메일</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
            <div><dt>전화</dt><dd>{PHONE}</dd></div>
          </dl>

          <ul class="link-row reveal" aria-label="외부 링크">
            <li><a class="chip-link" href="{GITHUB}" target="_blank" rel="noopener">{GITHUB_SVG}GitHub</a></li>
          </ul>
        </div>

        <!-- 증명사진 -->
        <figure class="photo reveal">
          <span class="photo__sticker">v1.1</span>
          <img class="photo__img" src="{root}{UP}assets/img/profile/photo.webp" alt="{NAME} 증명사진" width="257" height="343" />
          <figcaption>
            <strong>{NAME}</strong>
            <span>GAME DEVELOPER</span>
          </figcaption>
        </figure>
      </div>
    </section>

    <!-- ===== 본문 + 왼쪽 목차 ===== -->
    <div class="container about-layout">
      <aside class="side-toc" aria-label="목차">
        <p class="side-toc__title">목차</p>
        <ol>
          <li><a href="#education">학력 · 교육</a></li>
          <li><a href="#projects">프로젝트</a></li>
          <li><a href="#letter">자기소개서</a></li>
          <li><a href="#skills">기술</a></li>
        </ol>
      </aside>

      <div class="about-content">
        <!-- 01 학력 · 교육 -->
        <section class="a-sec" id="education">
          <div class="section__head reveal">
            <h2 class="section__title">학력 · 교육</h2>
          </div>
          <div class="edu reveal">
            <ol>{edu_rows}
            </ol>
          </div>
        </section>

        <!-- 02 프로젝트: assets/js/projects.js 내용으로 채워집니다 -->
        <section class="a-sec" id="projects">
          <div class="section__head reveal">
            <h2 class="section__title">프로젝트</h2>
            <a class="section__more" href="projects.html">전체 보기 →</a>
          </div>
          <div class="proj-box reveal">
            <ol class="prows" data-project-rows></ol>
          </div>
        </section>

        <!-- 03 자기소개서: 본문은 LETTER_* 에서 -->
        <section class="a-sec" id="letter">
          <div class="section__head reveal">
            <h2 class="section__title">자기소개서</h2>
          </div>
          <article class="letter-paper reveal">{letter_essay('01', 'a-intro', '자기소개', LETTER_INTRO)}
{letter_essay('02', 'a-competency', '개발자로서의 역량', LETTER_COMPETENCY)}
{letter_essay('03', 'a-motivation', '지원동기', LETTER_MOTIVATION)}
          </article>
        </section>

        <!-- 04 기술 -->
        <section class="a-sec" id="skills">
          <div class="section__head reveal">
            <h2 class="section__title">기술</h2>
          </div>
          <div class="skills">{skills}
          </div>
        </section>

      </div>
    </div>
  </main>'''
    return head('About me | 구현 다음의 불편까지 고민하는 개발자', root) + '\n' + body_open(root, 'about') + nav(root, 'about') + '\n' + main + '\n' + footer(root)

# =====================================================================
# 프로젝트 목록 (projects.html)
# =====================================================================
# =====================================================================
# 프로젝트 데이터 — 최신순. 새 프로젝트는 맨 앞에 넣는다.
# 내용은 src/*.md (포트폴리오 원문)에서 읽는다. 문장은 바꾸지 않는다.
# =====================================================================
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
mdpage.IMG_DIR = os.path.join(OUT, 'assets/img/projects')
PROJECTS = [
    dict(slug='pomunculus', md='pomunculus.md',
         thumb='Thumbnail', banner='PotionEffects_DelayedBurst_Gathered',
         github='https://github.com/dlzkap11/Pomunculus',
         itch='https://devel-rocket.itch.io/pomunculus',
         metrics={1: [('51 / 52종', '코드 수정 없이 데이터로 완성한 포션')],
                  3: [('12.7~20.9cm → 0.5cm', '평지 10m 착탄 오차 (빈 병, 각 5회 측정)')]}),
    dict(slug='udtt', md='udtt.md',
         thumb='UDTT_InGameMap', banner='UDTT_InGameMap',
         github='https://github.com/dlzkap11/DEVELROCKET_NETWORK_TeamProject',
         metrics={}),
    # None,  # 세 번째 프로젝트 자리. 지금은 내려 둠. 주석을 풀고 다시 만들면 projects/project-3.html로 돌아온다
]
for pr in PROJECTS:
    if pr:
        pr['doc'] = mdpage.parse(os.path.join(SRC, pr['md']))
        pr['href'] = f"projects/{pr['slug']}.html"
        pr['pdf'] = f"assets/pdf/{pr['slug']}.pdf"

def p_href(k):
    return PROJECTS[k]['href'] if PROJECTS[k] else f'projects/project-{k + 1}.html'

def p_period(doc):
    return doc['overview'].get('기간', '').replace('-', '.').replace(' ~ ', ' – ')

def p_img(pr, name):
    return f"assets/img/projects/{pr['slug']}/{name}.webp"

def p_tech(doc):
    return [t.strip().strip('`') for t in doc['overview'].get('핵심 기술', '').split('·') if t.strip()]

def write_projects_js():
    def js(v): return "'" + v.replace('\\', '\\\\').replace("'", "\\'") + "'"
    rows = []
    for k, pr in enumerate(PROJECTS):
        if pr:
            d = pr['doc']
            rows.append(f"  {{ title: {js(d['title'])}, period: {js(p_period(d))}, summary: {js(d['overview'].get('게임', ''))}, thumb: {js(p_img(pr, pr['thumb']))}, href: {js(pr['href'])} }}")
        else:
            rows.append(f"  {{ title: '', period: '', summary: '', thumb: '', href: {js(p_href(k))} }}")
    return '''/*
  프로젝트 목록 — 여기 한 곳만 고치면 아래 두 곳에 함께 반영됩니다.
    1) 오른쪽 "프로젝트 바로가기" (모든 페이지)
    2) About me > 프로젝트

  - 순서는 최신순입니다. 새 프로젝트는 맨 앞에 넣어 주세요.
  - title   : 프로젝트 이름
  - period  : 기간 (예: 2026.06.01 – 2026.08.31)
  - summary : 한 줄 소개
  - thumb   : 썸네일 이미지 경로 (assets/img/ 아래)
  - href    : 상세 페이지 경로
  비워 둔 값은 '채워야 할 내용'으로 표시됩니다.
*/
window.PROJECTS = [
''' + ',\n'.join(rows) + '\n];\n'

GH_TODO = lambda dark=False: f'GitHub {T("링크", dark=dark)}'

# =====================================================================
# 프로젝트 목록 (projects.html)
# =====================================================================
def page_projects():
    root = ''
    cards = []
    for k, pr in enumerate(PROJECTS):
        href = p_href(k)
        if pr:
            d = pr['doc']; o = d['overview']
            tags = ''.join(f'<li>{html.escape(t)}</li>' for t in p_tech(d))
            cards.append(f'''
          <article class="project reveal">
            <a class="project__media" href="{href}" aria-label="{html.escape(d['title'])} 상세 보기">
              <img src="{UP}{p_img(pr, pr['thumb'])}" alt="" loading="lazy" />
            </a>
            <div class="project__body">
              <p class="project__label">{html.escape(d['role'])} · {html.escape(o.get('팀', ''))}</p>
              <h3 class="project__title">{html.escape(d['title'])}</h3>
              <p class="project__period"><b>기간</b> {p_period(d)}</p>
              <p class="project__summary">{mdpage.inline(o.get('게임', ''))}</p>
              <ul class="tags">{tags}</ul>
              <a class="project__more" href="{href}">프로젝트 보기 <span>↗</span></a>
            </div>
          </article>''')
        else:
            cards.append(f'''
          <article class="project reveal">
            <a class="project__media" href="{href}" aria-label="프로젝트 {k + 1} 상세 보기">
              <div class="ph-media" data-label="썸네일 (16:9)"></div>
            </a>
            <div class="project__body">
              <p class="project__label">{T('담당 · 팀 구성')}</p>
              <h3 class="project__title">{T('프로젝트 이름', sm=False)}</h3>
              <p class="project__period"><b>기간</b> {T('YYYY.MM.DD – YYYY.MM.DD')}</p>
              <p class="project__summary">{T('어떤 게임인지 한 문장')}</p>
              <ul class="tags"><li>{T('핵심 기술')}</li><li>{T('핵심 기술')}</li></ul>
              <a class="project__more" href="{href}">프로젝트 보기 <span>↗</span></a>
            </div>
          </article>''')
    main = f'''
  <main id="top">
    <section class="page-head">
      <div class="container">
        <p class="page-head__kicker reveal">Projects</p>
        <h1 class="page-head__title reveal">프로젝트</h1>
      </div>
    </section>

    <section class="section section--first" id="project-list">
      <div class="container">
        <div class="projects">{''.join(cards)}
        </div>
      </div>
    </section>
  </main>'''
    return head('프로젝트 | 포트폴리오', root) + '\n' + body_open(root, 'projects') + nav(root, 'projects') + '\n' + main + '\n' + footer(root)

# =====================================================================
# 게임 QA 사이트의 프로젝트 상세 페이지 — 문장은 원문 그대로, 순서와 강조만 바꾼다.
#   order   : 장 순서 (장 번호는 PDF와 맞게 원래 번호를 그대로 쓴다)
#   summary : 장 맨 위 요약 세 칸 (문제, 대응, 결과와 남은 한계). 원문에서 발췌한 문장
# 장 안은 기능 설명 → 결과 → 구현 내용 순서이고, 기술 선택 이유는 접어 둔다.
# =====================================================================
QA_SUB_ORDER = ['기능 설명', '결과', '구현 내용', '기술 선택 이유']
QA_SUB_FOLD = ('기술 선택 이유',)
QA_NX_LABEL = ('Known issues', '알려진 이슈')
QA_DETAIL = {
    'pomunculus': dict(order=[3, 2, 1, 4], summary={
        3: ['처음에는 조준선과 실제 포션이 조금씩, 일정하지 않게 어긋났다.',
            '증상으로 원인을 나눠 각각 보정했다.',
            '평지 10m 착탄 오차를 **12.7~20.9cm → 0.5cm**로 줄였다 (빈 병, 각 5회 측정).<br />한계: 벽을 아슬아슬하게 스치면 물리 엔진의 접촉 여유(`contactOffset`) 때문에 결과가 달라질 수 있다.'],
        2: ['던지는 동작 중에 누른 입력이 버려지거나, 동작이 끝날 때까지 움직일 수 없으면 조작이 답답하게 느껴질 수 있다.',
            '속박 등으로 움직일 수 없을 때는 이동 명령을 지워서, 풀린 뒤 갑자기 걷지 않게 한다.',
            '한계: 타이밍이 애니메이션과 별개의 값이라, 애니메이션을 바꾸면 직접 맞춰야 한다.<br />한계: 발사 전에 피격되면 포션은 남지만 스태미나는 돌려받지 못한다.'],
        1: ['포션마다 코드를 짜면 종류가 늘수록 감당하기 어렵다.',
            '`Apply`를 구현하지 않은 효과는 컴파일 단계에서 잡힌다.',
            '게임 포션 52종 중 **51종을 코드 수정 없이** 데이터로 완성했다. 나머지 1종은 기본 피해만 주는 빈 병이다.'],
    }),
    'udtt': dict(order=[1, 2, 3], summary={
        1: ['그런데 길이 끊긴 맵이 게임에 들어오거나 플레이어마다 다른 맵이 열리면 게임이 성립하지 않는다.',
            '**길이 끊긴 맵은 게임에 들어가지 않는다.** 게시할 때와 방장이 맵을 고를 때 두 번 검사한다.',
            '한계: 검사는 길이 이어졌는지만 본다. 게시 전에 만든 사람이 직접 클리어해야 공개되게 했다면, 유저 맵의 최소한의 품질을 보장할 수 있었다.'],
        2: ['적·타워·카메라를 맡은 팀원들이 모두 맵 정보를 써야 했다.',
            '그래서 칸의 종류를 타일 데이터로 정하고, 경로와 칸 종류를 물어볼 수 있는 함수를 `MapManager`에 모았다.',
            '다음 단계: 작업을 정리하면서, 타워 디펜스에서는 최단 경로가 좋은 경로가 아니라는 것을 알게 됐다. 맵을 그린 사람이 길을 돌아가게 만들어도 A\\*는 지름길을 고른다.'],
    }),
}
QA = False  # 게임 QA 사이트를 만드는 중이면 True

# 게임 QA 사이트 Pomunculus 상세에 넣는 시스템 기획서 (기획서의 '시스템' 시트, 직접 작성한 부분).
# 원문은 tools/src/pomunculus-system.json. 문장은 그대로, 담당·비고 열은 넣지 않는다.
import json
SYSTEM_SPEC = {'pomunculus': 'pomunculus-system.json'}
STATUS_CLS = {'검증됨': 'ok', '가설': 'hyp', '팀 결정': 'team'}

def system_spec_html(slug):
    data = json.load(open(os.path.join(SRC, SYSTEM_SPEC[slug]), encoding='utf-8'))
    def cell(v):
        return html.escape(v or '').replace('\n', '<br />')
    def badge(v):
        return f'<span class="st st--{STATUS_CLS.get(v, "etc")}">{cell(v)}</span>'
    names = {x['id']: x['name'] for x in data['systems']}
    srows = ''.join(f"<tr><td>{x['id']}</td><td>{cell(x['name'])}</td><td>{cell(x['goal'])}</td><td>{cell(x['action'])}</td><td>{badge(x['status'])}</td></tr>" for x in data['systems'])
    groups = ''
    for sid in [x['id'] for x in data['systems']]:
        rs = [r for r in data['rules'] if r['sys'] == sid]
        if not rs: continue
        trs = ''.join(f"<tr><td>{r['id']}</td><td>{cell(r['cond'])}</td><td>{cell(r['result'])}</td><td>{cell(r['exc'])}</td><td>{cell(r['check'])}</td><td>{badge(r['status'])}</td></tr>" for r in rs)
        groups += f'''
            <details class="spec-group">
              <summary><span class="spec-group__id">{sid}</span><strong>{cell(names[sid])}</strong><span class="spec-group__n">규칙 {len(rs)}개</span></summary>
              <div class="w-table w-table--spec"><table><thead><tr><th>ID</th><th>조건 (만약)</th><th>결과 (이면)</th><th>예외 · 실패</th><th>검증</th><th>상태</th></tr></thead><tbody>{trs}</tbody></table></div>
            </details>'''
    return f'''

        <section class="d-sec" id="system">
          <h2 class="d-sec__title">시스템 기획서</h2>
          <p class="d-sec__sub">프로젝트 기획서의 시스템 시트 (직접 작성)</p>
          <div class="w-sub"><h3 class="w-h">시스템 개요</h3>
            <div class="w-table w-table--spec reveal"><table><thead><tr><th>ID</th><th>시스템</th><th>목적</th><th>플레이어 행동</th><th>상태</th></tr></thead><tbody>{srows}</tbody></table></div>
          </div>
          <div class="w-sub"><h3 class="w-h">규칙 <small class="w-h__note">조건 → 결과 → 예외 · 실패</small></h3>
            <div class="spec-groups reveal">{groups}
            </div>
          </div>
        </section>'''

def qa_summary(lines):
    ks = ['문제', '대응', '결과와 남은 한계']
    cells = ''.join(f'<div><dt>{k}</dt><dd>{mdpage.inline(v).replace("&lt;br /&gt;", "<br />")}</dd></div>' for k, v in zip(ks, lines))
    return f'<dl class="qa-sum reveal">{cells}</dl>'

# =====================================================================
# 프로젝트 상세 (projects/<slug>.html)
# =====================================================================
def detail_shell(k, title, banner_html, toc_items, content):
    root = '../'
    def pager_item(j, label, cls=''):
        if j < 0 or j >= len(PROJECTS):
            return '<span class="d-pager__item d-pager__item--empty" aria-hidden="true"></span>'
        name = html.escape(PROJECTS[j]['doc']['title']) if PROJECTS[j] else T('프로젝트 이름')
        return f'<a href="{root}{p_href(j)}" class="d-pager__item{cls}"><small>{label}</small>{name}</a>'
    toc = ''.join(f'\n          <li><a href="#{a}">{t}</a></li>' for a, t in toc_items)
    main = f'''
  <main id="top">
    <!-- 뒤로가기 / Home -->
    <div class="container d-actions">
      <button class="btn btn--ghost btn--sm" type="button" data-back data-fallback="../projects.html">← 뒤로가기</button>
      <a class="btn btn--ghost btn--sm" href="../index.html">⌂ Home</a>
    </div>

    <!-- 대표 배너 -->
    <section class="container">
      {banner_html}
    </section>

    <div class="container d-layout">
      <aside class="side-toc" aria-label="프로젝트 목차">
        <p class="side-toc__title">목차</p>
        <ol>{toc}
        </ol>
      </aside>

      <div class="d-content">{content}

        <nav class="d-pager" aria-label="다른 프로젝트">
          {pager_item(k - 1, '← 더 최근 프로젝트')}
          {pager_item(k + 1, '이전 프로젝트 →', ' d-pager__item--next')}
        </nav>
      </div>
    </div>
  </main>'''
    slug = PROJECTS[k]['slug'] if PROJECTS[k] else f'project-{k + 1}'
    return head(f'{title} | 포트폴리오', root) + '\n' + body_open(root, 'detail', slug) + nav(root, 'projects') + '\n' + main + '\n' + footer(root)


def page_detail(k):
    pr = PROJECTS[k]; d = pr['doc']; o = d['overview']; root = '../'
    ctx = mdpage.Ctx(pr['slug'], root + UP)
    itch = pr.get('itch')
    itch_btn = f'\n            <a class="btn btn--glass btn--sm" href="{itch}" target="_blank" rel="noopener">itch.io에서 플레이 ↗</a>' if itch else ''
    itch_link = f'<a href="{itch}" target="_blank" rel="noopener">itch.io ↗</a>' if itch else ''
    pdf_btn = f'<a class="btn btn--light btn--sm" href="{root}{UP}{pr["pdf"]}" target="_blank" rel="noopener">PDF로 보기 ↗</a>\n            '
    pdf_link = '' if QA else f'<a href="{root}{UP}{pr["pdf"]}" target="_blank" rel="noopener">포트폴리오 PDF ↗</a>'
    qa = QA_DETAIL.get(pr['slug']) if QA else None
    chapters = d['chapters']
    if qa:
        chapters = sorted(chapters, key=lambda c: qa['order'].index(c['no']))
    banner = f'''<div class="d-banner reveal">
        <img class="d-banner__bg" src="{root}{UP}{p_img(pr, pr['banner'])}" alt="" />
        <div class="d-banner__inner">
          <span class="d-banner__status">{html.escape(d['role'])}</span>
          <h1 class="d-banner__title">{html.escape(d['title'])}</h1>
          <p class="d-banner__summary">{mdpage.inline(o.get('게임', ''))}</p>
          <div class="d-banner__btns">
            {'' if QA else pdf_btn}<a class="btn btn--glass btn--sm" href="{pr['github']}" target="_blank" rel="noopener">GitHub ↗</a>{itch_btn}
          </div>
        </div>
      </div>'''
    tech = ''.join(f'<li>{html.escape(t)}</li>' for t in p_tech(d))
    toc_cards = ''.join(f'''
            <a class="toc-card" href="#work-{c['no']}">
              <span class="toc-card__no">{c['no']:02d}</span>
              <strong>{html.escape(c['title'])}</strong>
              <span>{mdpage.inline(d['toc'].get(c['no'], ''))}</span>
            </a>''' for c in chapters)
    overview = f'''
        <!-- 프로젝트 개요 -->
        <section class="d-sec" id="overview">
          <h2 class="d-sec__title">프로젝트 개요</h2>
          <dl class="facts facts--3 reveal">
            <div><dt>기간</dt><dd>{p_period(d)}</dd></div>
            <div><dt>팀</dt><dd>{mdpage.inline(o.get('팀', ''))}</dd></div>
            <div><dt>환경</dt><dd>{mdpage.inline(o.get('환경', ''))}</dd></div>
          </dl>
          <div class="overview-rows reveal">
            <div class="overview-row"><span class="overview-row__k">담당</span><div>{mdpage.inline(o.get('담당', ''))}</div></div>
            <div class="overview-row"><span class="overview-row__k">핵심 기술</span><ul class="tags">{tech}</ul></div>
            <div class="overview-row"><span class="overview-row__k">링크</span><div class="d-links"><a href="{pr['github']}" target="_blank" rel="noopener">GitHub ↗</a>{itch_link}{pdf_link}</div></div>
          </div>
          <div class="toc-cards reveal">{toc_cards}
          </div>
        </section>'''
    works = ''.join(f'''

        <section class="d-sec" id="work-{c['no']}">
          <h2 class="d-sec__title"><span class="section__no">{c['no']:02d}</span>{html.escape(c['title'])}</h2>
          {f'<p class="d-sec__sub">{mdpage.inline(c["sub"])}</p>' if c['sub'] else ''}
          {qa_summary(qa['summary'][c['no']]) + chr(10) + ' ' * 10 if qa and c['no'] in qa['summary'] else ''}{mdpage.render_chapter(c, ctx, pr['metrics'].get(c['no']), **(dict(order=QA_SUB_ORDER, fold=QA_SUB_FOLD) if qa else {}))}
        </section>''' for c in chapters)
    spec = system_spec_html(pr['slug']) if QA and pr['slug'] in SYSTEM_SPEC else ''
    toc_items = [('overview', '프로젝트 개요')] + ([('system', '시스템 기획서')] if spec else []) + [(f"work-{c['no']}", f'<span class="toc-no">{c["no"]:02d}</span>{html.escape(c["title"])}') for c in chapters]
    return detail_shell(k, d['title'], banner, toc_items, overview + spec + works)


def page_detail_placeholder(k):
    banner = f'''<div class="d-banner reveal">
        <div class="ph-media" data-label="대표 이미지 (배너 배경)"></div>
        <div class="d-banner__inner">
          <span class="d-banner__status">{T('담당 (예: 플레이어 · 포션 시스템 담당)', dark=True)}</span>
          <h1 class="d-banner__title">{T('프로젝트 이름', sm=False, dark=True)}</h1>
          <p class="d-banner__summary">{T('어떤 게임인지 한 문장', dark=True)}</p>
          <div class="d-banner__btns">
            <a class="btn btn--light btn--sm" href="#">PDF로 보기 {T('링크')}</a>
            <a class="btn btn--glass btn--sm" href="#">{GH_TODO(dark=True)}</a>
          </div>
        </div>
      </div>'''
    subs = [('기능 설명', '무엇을 만들었고, 왜 필요했는지 + 대표 이미지'),
            ('구현 내용', '설계 한 줄 + 핵심 구조 · 코드'),
            ('기술 선택 이유', '다른 방법과 비교해 고른 이유'),
            ('결과', '나아진 점 (가능하면 수치) + 한계 · 다음 단계')]
    def work(no):
        inner = ''.join(f'''
          <div class="w-sub"><h3 class="w-h">{h}</h3><div class="todo-block todo-block--sm"><b>채워야 할 내용</b><p>{hint}</p></div></div>''' for h, hint in subs)
        return f'''

        <section class="d-sec" id="work-{no}">
          <h2 class="d-sec__title"><span class="section__no">{no:02d}</span>{T('작업 이름', sm=False)}</h2>
          <p class="d-sec__sub">{T('한 줄 부제')}</p>{inner}
        </section>'''
    overview = f'''
        <!-- 프로젝트 개요 -->
        <section class="d-sec" id="overview">
          <h2 class="d-sec__title">프로젝트 개요</h2>
          <dl class="facts facts--3 reveal">
            <div><dt>기간</dt><dd>{T('YYYY.MM.DD – YYYY.MM.DD')}</dd></div>
            <div><dt>팀</dt><dd>{T('구성 · 인원')}</dd></div>
            <div><dt>환경</dt><dd>{T('엔진 · 언어 · 도구')}</dd></div>
          </dl>
          <div class="overview-rows reveal">
            <div class="overview-row"><span class="overview-row__k">담당</span><div>{T('맡은 범위')}</div></div>
            <div class="overview-row"><span class="overview-row__k">핵심 기술</span><ul class="tags"><li>{T('기술')}</li><li>{T('기술')}</li></ul></div>
            <div class="overview-row"><span class="overview-row__k">링크</span><div class="d-links"><a href="#">{GH_TODO()}</a><a href="#">포트폴리오 PDF {T('링크')}</a></div></div>
          </div>
        </section>'''
    toc_items = [('overview', '프로젝트 개요')] + [(f'work-{n}', f'<span class="toc-no">{n:02d}</span>{T("작업 이름")}') for n in (1, 2, 3)]
    return detail_shell(k, f'프로젝트 {k + 1}', banner, toc_items, overview + ''.join(work(n) for n in (1, 2, 3)))

# =====================================================================
# 자기소개서 (cover-letter.html) — 문항마다 하나의 글, 문단으로 구분
# =====================================================================
def letter_q(no, sid, title, guide_items, note=''):
    guide = ''.join(f'<li>{g}</li>' for g in guide_items)
    note_html = f'<p class="todo-block__note">{note}</p>' if note else ''
    return f"""
        <section class="lq reveal" id="{sid}" data-count>
          <header class="lq__head">
            <h2 class="lq__title">{title}</h2>
            <span class="count" aria-live="polite"></span>
          </header>
          <div class="lq__body essay__body">
            <div class="todo-block">
              <b>채워야 할 내용 · 아래 순서로 문단을 나누고, 문단마다 소제목을 붙여 작성</b>
              <ol class="guide">{guide}</ol>
              {note_html}
            </div>
          </div>
        </section>"""

# 자기소개서 문단 끝 "관련 작업" 링크. 문단에 키워드가 들어 있으면 그 문단 뒤에 붙는다.
# (키워드, 프로젝트 slug, 프로젝트 이름, [(링크 글, 상세 페이지 장 id)])
LETTER_REFS = [
    ('후딜레이 캔슬', 'pomunculus', 'Pomunculus', [('플레이어 조작감', 'work-2'), ('UI 구조', 'work-4')]),
    ('적분 오차', 'pomunculus', 'Pomunculus', [('포물선 투척과 조준선', 'work-3')]),
    ('SerializeReference', 'pomunculus', 'Pomunculus', [('포션 효과 시스템', 'work-1')]),
]

def letter_ref(para):
    """문단에 맞는 관련 작업 링크. ?from=에 돌아올 자리를 담아, 프로젝트 페이지에서 되돌아오기 버튼을 띄운다."""
    for key, slug, name, links in LETTER_REFS:
        if key in para:
            rid = 'ref-' + slug + '-' + links[0][1]
            items = '<span aria-hidden="true">·</span>'.join(f'<a href="projects/{slug}.html?from={rid}#{wid}">{name} · {t}</a>' for t, wid in links)
            return f'\n            <p class="lq__ref" id="{rid}"><span class="lq__ref-k">관련 작업</span>{items}</p>'
    return ''

def letter_essay(no, sid, title, blocks, subtitle=''):
    """작성한 문항: 문단 소제목(h3)과 문단(p)으로 이뤄진 글."""
    sub = f'\n            <p class="lq__subtitle">{subtitle}</p>' if subtitle else ''
    body = ''.join(f'\n            <h3 class="lq__h">{h}</h3>' + ''.join(f'\n            <p>{para}</p>' + letter_ref(para) for para in paras) for h, paras in blocks)
    return f"""
        <section class="lq reveal" id="{sid}" data-count>
          <header class="lq__head">
            <h2 class="lq__title">{title}</h2>
            <span class="count" aria-live="polite"></span>
          </header>
          <div class="lq__body essay__body">{sub}{body}
          </div>
        </section>"""

# 자기소개서 본문. 문단 소제목, 문단 순서대로.
LETTER_INTRO = [
    ('즐기면서도 고칠 점을 찾는 플레이어', [
        '저는 평소에도 불편한 게 보이면 더 편하게 바꿀 방법을 찾아보곤 합니다. 게임을 할 때도 마찬가지여서, 플레이하다 불편한 부분을 만나면 어떻게 바꾸면 좋을지 생각합니다. 그래서인지 업데이트 소식을 보면 편의성 패치를 먼저 보는 편입니다.',
    ]),
    ('쓰는 사람의 불편까지 챙기는 개발자', [
        '개발할 때도 기능이 동작하는 데서 멈추지 않고, 그 기능을 쓰는 사람이 겪을 불편까지 고민합니다. 팀 프로젝트로 만든 생존 액션 게임에서는 포션을 던진 뒤에도 바로 위험을 피할 수 있도록, 남은 동작을 끊고 회피할 수 있는 후딜레이 캔슬 기능을 넣었습니다. 또 팀원들이 각자 만든 팝업 UI를 한 곳에서 관리하도록 만들어, 어떤 팝업이든 같은 방식과 순서로 열리고 닫히도록 일관성을 맞췄습니다. 플레이어가 쓰는 기능이든 팀원이 쓰는 구조든, 쓰는 사람을 먼저 떠올리며 만들려고 합니다.',
    ]),
]
LETTER_MOTIVATION = [
    ('즐기는 사람에서 만드는 사람으로', [
        '고등학교 때 한 강연에서, 게임을 만드는 사람은 플레이어에게 즐거움을 주는 데서 즐거움을 느낀다는 말을 들었습니다. 그 말을 듣고, 제가 게임에서 느꼈던 재미를 이제는 누군가에게 주고 싶다고 생각했습니다. 그때부터 게임 개발자를 꿈꾸게 됐습니다.',
    ]),
    ('만드는 재미, 다듬는 재미', [
        '막연했던 꿈은 직접 게임을 만들면서 구체적인 방향이 됐습니다. 새 기능을 만들어 의도대로 동작하게 하는 것도 즐거웠지만, 이미 만든 기능을 더 편하게 다듬는 일도 그만큼 재미있었습니다. 평소 불편을 그냥 넘기지 못하던 습관이 개발에서는 플레이어를 위한 고민이 됐고, 그렇게 다듬은 부분이 플레이어가 느낄 재미로 이어진다고 생각합니다.',
    ]),
    ('함께 고민하며 만드는 개발자', [
        '입사 후에는 먼저 팀의 코드와 작업 방식을 익히고, 맡은 기능을 팀원이 이어 쓰기 쉬운 구조로 만드는 데 집중하겠습니다. 장기적으로는 주어진 일을 잘 해내는 데서 그치지 않고, 어떤 게임을 만들지 함께 고민하는 개발자가 되고 싶습니다. 기능이 무엇을 위해 필요한지 먼저 이해하고, 더 나은 방법이 보이면 기획과 이야기하며 게임을 만들어 가겠습니다. 플레이어가 불편 없이 즐기는 게임을 만들고 싶은 것처럼, 함께 일하는 사람에게도 일하기 편한 동료가 되는 것이 목표입니다.',
    ]),
]
LETTER_COMPETENCY = [
    ('원인을 끝까지 좁혀 가는 문제 해결', [
        '문제가 생기면 원인을 하나씩 나눠 확인합니다. 포션 투척 기능을 테스트하던 중, 조준선은 벽을 넘어가는데 포션은 벽에 걸려 터지는 문제를 발견했습니다. 먼저 투사체의 콜라이더를 확인해 보니 박스 모양이라 구로 바꿨지만 어긋남이 남아, 나머지 원인은 AI와 함께 분석했습니다.',
        '분석 결과, 원인은 물리 스텝마다 쌓이는 적분 오차와 충돌 검사의 두께 차이였습니다. 원리를 이해한 뒤 발사 속도를 반 스텝만큼 보정하고 충돌 검사를 SphereCast로 바꿔, 벽 근처에서도 조준선과 실제 포션이 같은 곳에서 끝나게 했습니다. 이후 작업을 정리하면서, 처음부터 투사체도 조준선과 같은 공식으로 판정했다면 문제 자체가 생기지 않았다는 것을 알게 됐습니다. 다음에 비슷한 기능을 만들 때는 이 방식을 먼저 검토하려고 합니다.',
    ]),
    ('재미를 기준으로 의견을 맞추는 협업', [
        '협업할 때는 편의 기능도 게임의 재미를 해치지 않는지 팀원과 함께 확인합니다. 저희 포션 제작은 정해진 레시피가 아니라, 재료가 가진 원소 수치의 합으로 결과가 정해지는 방식이었습니다. 저는 한 번 만든 포션은 재료를 자동으로 골라 주자고 제안했지만, 팀원은 플레이어가 발견하지 않은 조합까지 자동으로 만들어지면 조합하는 재미가 줄어든다고 봤습니다. 논의 끝에, 플레이어가 직접 찾아낸 레시피만 저장해 다시 쓸 수 있게 하는 것으로 정했습니다.',
    ]),
    ('배우는 데 쓰고 판단은 직접 하는 AI 활용', [
        '조준선 문제에서처럼 AI는 답을 그대로 받기보다, 모르는 것을 배우고 판단할 재료를 얻는 데 씁니다. 포션 효과 설계를 묻다가 SerializeReference를 알게 됐습니다. 장판은 바닥에 남아 다른 효과를 계속 주는 효과라, 효과 안에 효과를 담을 수 있는 이 방식이 맞다고 판단해 구조를 바꿨습니다. 처음 써 본 커스텀 에디터도 동작 원리를 이해할 때까지 질문하며 익혔습니다.',
    ]),
]

def page_letter():
    root = ''
    q1 = letter_essay('01', 'intro-me', '자기소개', LETTER_INTRO)
    q2 = letter_essay('02', 'competency', '개발자로서의 역량', LETTER_COMPETENCY)
    q3 = letter_essay('03', 'motivation', '지원동기', LETTER_MOTIVATION)

    main = f"""
  <main id="top">
    <section class="page-head page-head--letter">
      <div class="container">
        <p class="page-head__kicker reveal">Cover Letter</p>
        <h1 class="page-head__title reveal">자기소개서</h1>

        <!-- 작성 도구 -->
        <div class="letter-tools reveal">
          <button class="tool-btn" type="button" id="countToggle" aria-pressed="false">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7V5h16v2M9 19h6M12 5v14"/></svg>
            글자 수 보기
          </button>
          <span class="count count--total" id="totalCount"></span>
          <button class="tool-btn" type="button" id="printBtn">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9V3h12v6M6 18H4v-7h16v7h-2M8 14h8v7H8z"/></svg>
            인쇄 / PDF 저장
          </button>
        </div>
      </div>
    </section>

    <div class="container letter-layout">
      <aside class="side-toc" aria-label="목차">
        <p class="side-toc__title">목차</p>
        <ol>
          <li><a href="#intro-me">자기소개</a></li>
          <li><a href="#competency">개발자로서의 역량</a></li>
          <li><a href="#motivation">지원동기</a></li>
        </ol>
      </aside>

      <!-- 문항마다 하나의 글. 본문은 build.py의 LETTER_INTRO / LETTER_MOTIVATION / LETTER_COMPETENCY에서 고칩니다 -->
      <article class="letter-paper">{q1}
{q2}
{q3}
      </article>
    </div>
  </main>"""
    return head('자기소개서 | 포트폴리오', root) + '\n' + body_open(root, 'letter') + nav(root, 'letter') + '\n' + main + '\n' + footer(root)

# =====================================================================
# 게임 QA 지원용 사이트 (qa/) — About me(qa/index.html), 프로젝트 목록, 상세 페이지를 따로 만든다.
# 구성과 디자인은 개발자 사이트와 같다. 기술은 QA와 관련된 항목만 둔다.
# =====================================================================
# QA 기술: 로고와 이름만 보여 준다. (분류, [(이름, 아이콘, 색, 도구 분류)])
#   아이콘은 tools/icons/: *.path는 Simple Icons(CC0) 모양, *.svg는 색이 든 로고 그대로(C#: Devicon, MIT).
#   색이 None이면 글자색(다크 모드에서 바뀜)
ICON_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons')
QA_TECH = [
    ('기술', [('C#', 'csharp', None, ''), ('Unity', 'unity', None, '')]),
    ('도구', [('GitHub', 'github', None, '버전 관리'), ('Jira', 'jira', '#0052CC', '이슈 관리'), ('Google Sheets', 'googlesheets', '#34A853', '문서 관리')]),
    ('AI', [('Claude', 'claude', '#D97757', '')]),
]

def tech_icon(icon, color):
    svg = os.path.join(ICON_DIR, icon + '.svg')
    if os.path.exists(svg):
        # 색이 들어 있는 로고 그대로 (C#: Devicon, MIT)
        data = open(svg, encoding='utf-8').read().strip()
        return data.replace('<svg ', '<svg class="tech__logo tech__logo--color" aria-hidden="true" ', 1)
    style = f' style="color:{color}"' if color else ''
    d = open(os.path.join(ICON_DIR, icon + '.path'), encoding='utf-8').read().strip()
    return f'<svg class="tech__logo" viewBox="0 0 24 24"{style} aria-hidden="true"><path d="{d}" /></svg>'

def qa_tech_html():
    out = ''
    for title, items in QA_TECH:
        lis = ''.join(f'''
                <li class="tech__item">{tech_icon(icon, color)}<span class="tech__text">{f'<small>{kind}</small>' if kind else ''}<strong>{name}</strong></span></li>''' for name, icon, color, kind in items)
        out += f'''
            <div class="tech-group reveal">
              <h3>{title}</h3>
              <ul class="tech">{lis}
              </ul>
            </div>'''
    return out

# QA 사이트 자기소개서 "QA로서의 역량". (문단 소제목, [문단…])
QA_LETTER_COMPETENCY = [
    ('원인을 좁히고 고쳐진 것까지 확인하기', [
        '팀 프로젝트 Pomunculus에서 포션 투척을 테스트하던 중, 조준선은 벽을 넘어가는데 포션은 벽에 걸려 터지는 문제를 발견했습니다. 포션의 충돌 모양을 바꿔도 어긋남이 남아 원인을 더 나눠 보니, 충돌 검사 두께의 차이와 멀리 던질수록 커지는 계산 오차가 함께 있었습니다. 각각 고친 뒤 같은 조건에서 여러 번 던져 조준선과 포션이 같은 곳에서 끝나는 것을 확인했습니다.',
    ]),
    ('예외까지 먼저 정리하기', [
        '같은 프로젝트에서 시스템 기획서를 쓰며 기능의 규칙을 조건, 결과, 예외로 나눠 정리했습니다. "클릭하면 포션을 던진다"에서 끝내지 않고 장착한 포션이 없거나 스태미나가 부족하면 어떻게 되는지, 제작한 포션을 넣을 자리가 없으면 어디로 가는지까지 정했습니다. 이렇게 예외를 먼저 떠올리는 습관은 기획 문서를 검토하고 테스트 케이스를 만드는 일에도 도움이 될 것입니다.',
    ]),
    ('재미를 기준으로 의견 맞추기', [
        '편리한 기능이 항상 더 재미있는 게임을 만드는 것은 아니라는 점도 배웠습니다. 저는 한 번 만든 포션의 재료를 자동으로 골라 주자고 제안했지만, 팀원은 조합을 발견하는 재미가 줄어든다고 봤습니다. 논의 끝에 플레이어가 직접 찾아낸 레시피만 저장하도록 정했습니다. QA로서도 게임이 주려는 재미를 기준으로 소통하겠습니다.',
    ]),
]

def page_qa():
    root = ''
    letter = (
        letter_q('01', 'qa-intro', '자기소개', [
            '어떤 사람인지 (게임을 하며 불편을 찾는 습관 등)',
            'QA라는 직무로 방향을 정하게 된 계기',
        ]) + '\n' +
        letter_essay('02', 'qa-competency', 'QA로서의 역량', QA_LETTER_COMPETENCY) + '\n' +
        letter_q('03', 'qa-motivation', '지원동기', [
            '게임 QA에 지원하는 이유',
            '개발 경험이 QA 업무에 어떻게 도움이 되는지',
            '입사 후 목표',
        ], note='공개 사이트이므로 회사 이름 없는 일반형으로 씁니다.')
    )
    main = f'''
  <main id="top">
    <!-- ===== HERO: 인적사항 ===== -->
    <section class="hero hero--profile" id="home">
      <div class="container hero__grid">
        <div class="hero__copy">
          <p class="eyebrow reveal"><span class="dot"></span><span>게임 QA 포트폴리오</span></p>

          <h1 class="hero__title reveal">
            <span class="line">게임의</span>
            <span class="line"><mark class="friction">품질</mark>을</span>
            <span class="line">책임지는 QA</span>
          </h1>

          <p class="hero__who reveal">{NAME} <span class="hero__role">/ 게임 QA</span></p>
          <p class="hero__lead reveal">{T('소개 두 줄')}</p>

          <dl class="profile reveal">
            <div><dt>이메일</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
            <div><dt>전화</dt><dd>{PHONE}</dd></div>
          </dl>

          <ul class="link-row reveal" aria-label="외부 링크">
            <li><a class="chip-link" href="{GITHUB}" target="_blank" rel="noopener">{GITHUB_SVG}GitHub</a></li>
          </ul>
        </div>

        <!-- 증명사진 -->
        <figure class="photo reveal">
          <span class="photo__sticker">v1.1</span>
          <img class="photo__img" src="{root}{UP}assets/img/profile/photo.webp" alt="{NAME} 증명사진" width="257" height="343" />
          <figcaption>
            <strong>{NAME}</strong>
            <span>GAME QA</span>
          </figcaption>
        </figure>
      </div>
    </section>

    <!-- ===== 본문 + 왼쪽 목차 ===== -->
    <div class="container about-layout">
      <aside class="side-toc" aria-label="목차">
        <p class="side-toc__title">목차</p>
        <ol>
          <li><a href="#education">학력 · 교육</a></li>
          <li><a href="#projects">프로젝트</a></li>
          <li><a href="#letter">자기소개서</a></li>
          <li><a href="#skills">기술</a></li>
        </ol>
      </aside>

      <div class="about-content">
        <!-- 01 학력 · 교육 -->
        <section class="a-sec" id="education">
          <div class="section__head reveal">
            <h2 class="section__title">학력 · 교육</h2>
          </div>
          <div class="edu reveal">
            <ol>{EDU_ROWS}
            </ol>
          </div>
        </section>

        <!-- 02 프로젝트: assets/js/projects.js 내용으로 채워집니다 -->
        <section class="a-sec" id="projects">
          <div class="section__head reveal">
            <h2 class="section__title">프로젝트</h2>
            <a class="section__more" href="projects.html">전체 보기 →</a>
          </div>
          <div class="proj-box reveal">
            <ol class="prows" data-project-rows></ol>
          </div>
        </section>

        <!-- 03 자기소개서 (QA용) -->
        <section class="a-sec" id="letter">
          <div class="section__head reveal">
            <h2 class="section__title">자기소개서</h2>
          </div>
          <article class="letter-paper reveal">{letter}
          </article>
        </section>

        <!-- 04 기술 -->
        <section class="a-sec" id="skills">
          <div class="section__head reveal">
            <h2 class="section__title">기술</h2>
          </div>
          <div class="techs">{qa_tech_html()}
          </div>
        </section>

      </div>
    </div>
  </main>'''
    return head('About me | 게임 QA 포트폴리오', root) + '\n' + body_open(root, 'about') + nav(root, 'about') + '\n' + main + '\n' + footer(root)

os.makedirs(os.path.join(OUT, 'projects'), exist_ok=True)

w = lambda rel, txt: open(os.path.join(OUT, rel), 'w', encoding='utf-8').write(txt)
if 'about' in ONLY:
    w('index.html', page_index())
if 'letter' in ONLY:
    # 자기소개서는 About me(index.html#letter)로 합쳤다. 예전 주소는 그쪽으로 넘긴다.
    w('cover-letter.html', '''<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <title>자기소개서 | 포트폴리오</title>
  <meta http-equiv="refresh" content="0; url=index.html#letter" />
  <link rel="canonical" href="index.html#letter" />
  <script>location.replace('index.html' + (location.hash || '#letter'));</script>
</head>
<body><p><a href="index.html#letter">자기소개서는 About me 페이지로 옮겼습니다.</a></p></body>
</html>
''')
if 'projects' in ONLY:
    w('projects.html', page_projects())
    w('assets/js/projects.js', write_projects_js())
    for k, pr in enumerate(PROJECTS):
        w(p_href(k), page_detail(k) if pr else page_detail_placeholder(k))
if 'qa' in ONLY:
    # 게임 QA 사이트: 같은 페이지를 qa/ 아래에 만든다. assets/는 저장소 루트의 것을 함께 쓴다.
    UP = '../'
    DESC = '게임 QA 포트폴리오'
    QA = True
    mdpage.NX_LABEL = QA_NX_LABEL
    os.makedirs(os.path.join(OUT, 'qa/projects'), exist_ok=True)
    w('qa/index.html', page_qa())
    w('qa/projects.html', page_projects())
    for k, pr in enumerate(PROJECTS):
        w('qa/' + p_href(k), page_detail(k) if pr else page_detail_placeholder(k))
print('ok:', ', '.join(sorted(ONLY)))
