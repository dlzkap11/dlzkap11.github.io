"""포트폴리오 HTML 생성 스크립트.
공통 head / nav / footer 를 한 곳에서 만들어 각 페이지에 넣습니다.

사용법 (저장소 루트에서):
    python3 tools/build.py .                 모든 페이지 다시 만들기
    python3 tools/build.py . projects        프로젝트 목록 · 상세 · projects.js만
    python3 tools/build.py . about letter    About me, 자기소개서만

주의: 다시 만든 페이지는 HTML을 직접 고친 내용이 덮어써집니다.
      HTML에서 직접 채운 페이지는 이 스크립트의 같은 자리도 함께 고치거나, 그 페이지는 빼고 실행하세요.
필요: Python 3, Pillow (pip install pillow)"""
import sys, os, re, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mdpage

OUT = sys.argv[1]
ONLY = set(sys.argv[2:]) or {'about', 'projects', 'letter'}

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
  <meta name="description" content="구현 다음의 불편까지 고민하는 게임 개발자 포트폴리오" />
  <link rel="stylesheet" href="{root}assets/fonts/pretendard/pretendard.css" />
  <link rel="stylesheet" href="{root}assets/css/style.css" />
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
    return f'''<body data-root="{root}" data-page="{page}"{pid}>
  <!--
    ※ 편집 안내
    - 보라색 점선 상자(class="todo", "todo-block", "ph-media")가 채워야 할 자리입니다.
    - 내용을 채운 뒤에는 todo 관련 class를 지우고 일반 텍스트/이미지로 바꿔 주세요.
    - 오른쪽 프로젝트 바로가기는 assets/js/projects.js 한 곳에서 관리합니다.
  -->'''

def nav(root, active):
    def link(href, label, key):
        cur = ' class="is-active" aria-current="page"' if key == active else ''
        return f'<a href="{root}{href}"{cur}>{label}</a>'
    return f'''
  <!-- ===== 상단 내비게이션 ===== -->
  <header class="nav">
    <div class="nav__inner container">
      <a href="{root}index.html" class="nav__logo" aria-label="홈으로">
        <span class="nav__mark">v1.1</span>
        <span class="nav__name">{T('이름')}</span>
      </a>

      <nav class="nav__links" aria-label="주요 메뉴">
        {link('index.html', 'About me', 'about')}
        {link('projects.html', '프로젝트', 'projects')}
        {link('cover-letter.html', '자기소개서', 'letter')}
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
          <div><dt>이메일</dt><dd>{T('이메일 주소', sm=False, dark=True)} <button class="copy-btn" type="button" data-copy="" aria-label="이메일 복사">복사</button></dd></div>
          <div><dt>전화</dt><dd>{T('전화번호', sm=False, dark=True)}</dd></div>
        </dl>
        <ul class="footer__links">
          <li><a href="#">GitHub {T('링크', dark=True)}</a></li>
          <li><a href="#">블로그 {T('링크', dark=True)}</a></li>
        </ul>
      </div>

      <div class="footer__bottom">
        <span>© 2026 {T('이름', dark=True)}</span>
        <a href="#top" class="to-top">맨 위로 ↑</a>
      </div>
    </div>
  </footer>

  <div class="toast" id="toast" role="status" aria-live="polite"></div>
  <script src="{root}assets/js/projects.js"></script>
  <script src="{root}assets/js/main.js"></script>
</body>
</html>
'''

GITHUB_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-3.2 19.5c.5.1.7-.2.7-.5v-1.7c-2.8.6-3.4-1.3-3.4-1.3-.4-1.2-1.1-1.5-1.1-1.5-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.5 2.3 1.1 2.9.8.1-.6.3-1.1.6-1.3-2.2-.3-4.6-1.1-4.6-5a3.9 3.9 0 0 1 1-2.7 3.6 3.6 0 0 1 .1-2.7s.8-.3 2.8 1a9.6 9.6 0 0 1 5 0c2-1.3 2.8-1 2.8-1 .4 1 .2 1.9.1 2.7a3.9 3.9 0 0 1 1 2.7c0 3.9-2.4 4.7-4.6 5 .4.3.7.9.7 1.9V21c0 .3.2.6.7.5A10 10 0 0 0 12 2z"/></svg>'
BLOG_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16v16H4z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8 9h8M8 13h8M8 17h5" stroke="currentColor" stroke-width="2"/></svg>'

# =====================================================================
# About me (index.html)
# =====================================================================
def page_index():
    root = ''
    edu_rows = ''.join(f'''
              <li class="edu__item">
                <span class="edu__date">{T('YYYY.MM – YYYY.MM')}</span>
                <div class="edu__body">
                  <strong>{T(name)}</strong>
                  <p>{T(desc)}</p>
                </div>
              </li>''' for name, desc in [('학교 이름 · 전공', '졸업 / 재학 상태')])
    course_rows = ''.join(f'''
              <li class="edu__item">
                <span class="edu__date">{T('YYYY.MM – YYYY.MM')}</span>
                <div class="edu__body">
                  <strong>{T('교육 과정 이름')}</strong>
                  <p>{T('기관 · 무엇을 배웠는지 한 줄')}</p>
                </div>
              </li>''' for _ in range(2))

    # 기술: 포트폴리오(tools/src/*.md)에 있는 내용만. where = (표시 이름, 링크)
    P1, P2 = 'projects/pomunculus.html', 'projects/udtt.html'
    def skill_group(title, rows):
        lis = ''
        for n, u, where in rows:
            chips = ''.join(f'<a href="{href}">{label}</a>' for label, href in where)
            lis += f'''
                <li>
                  <div class="skill__top"><strong class="skill__name">{n}</strong><span class="skill__where">{chips}</span></div>
                  <p class="skill__use">{u}</p>
                </li>'''
        return f'''
            <div class="skill-group reveal">
              <h3>{title}</h3>
              <ul>{lis}
              </ul>
            </div>'''

    skills = ''.join([
        skill_group('Engine', [
            ('Unity 6', '두 프로젝트의 클라이언트 개발. 플레이어 조작 · 포션 시스템, 맵 에디터 · 맵 시스템을 만들었습니다.', [('Pomunculus', P1), ('U.D.T.T', P2)]),
            ('에디터 확장', '인스펙터에서 포션 효과를 골라 조합하는 [효과 추가] 메뉴를 만들어, 포션 52종 중 51종을 코드 수정 없이 완성했습니다.', [('Pomunculus 01', P1 + '#work-1')]),
            ('물리 (Rigidbody · SphereCast)', '포물선 투척과 조준선. 조준선과 실제 착탄 지점의 오차를 원인별로 보정했습니다.', [('Pomunculus 03', P1 + '#work-3')]),
            ('Tilemap · Rule Tile', '규칙 타일맵과 그림 타일맵을 나눠, 칸 종류는 규칙 타일로 판단하고 그림은 룰 타일이 고르게 했습니다.', [('U.D.T.T 02', P2 + '#work-2')]),
        ]),
        skill_group('Language · Design', [
            ('C#', '추상 클래스와 SerializeReference로, 효과를 클래스 하나씩 추가하는 포션 효과 구조를 만들었습니다.', [('Pomunculus 01', P1 + '#work-1')]),
            ('제네릭 FSM', '플레이어 6개 상태를 상태 머신으로 나누고, 그 위에 선입력과 후딜레이 캔슬을 얹었습니다.', [('Pomunculus 02', P1 + '#work-2')]),
            ('MVP 패턴', '플레이어와 HUD를 분리해, UI를 고치거나 추가해도 플레이어 코드는 그대로 두게 했습니다.', [('Pomunculus 04', P1 + '#work-4')]),
            ('A* 경로 탐색', '시작점에서 도착점까지 경로를 찾고, 꺾이는 지점만 남겨 적 이동에 썼습니다.', [('U.D.T.T 02', P2 + '#work-2')]),
        ]),
        skill_group('Network · Backend', [
            ('Photon PUN 2', '방장이 고른 맵을 방 속성으로 모든 플레이어에게 맞추고, 투사체는 발사 값만 보내 각 화면이 같은 궤적을 계산하게 했습니다.', [('U.D.T.T 01', P2 + '#work-1'), ('Pomunculus 03', P1 + '#work-3')]),
            ('Firebase', 'Authentication으로 이메일 가입 · 로그인 · 인증을 만들고, 유저가 만든 맵을 문자열로 저장 · 게시했습니다.', [('U.D.T.T 01', P2 + '#work-1'), ('U.D.T.T 03', P2 + '#work-3')]),
        ]),
        skill_group('Tools · Collaboration', [
            (T('도구 (예: Git)'), T('어떻게 썼는지 한 줄'), []),
            (T('도구'), T('어떻게 썼는지 한 줄'), []),
        ]),
    ])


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

          <p class="hero__who reveal">{T('이름', sm=False)} <span class="hero__role">/ 게임 개발자</span></p>
          <p class="hero__lead reveal">
            기능이 동작하는 것에서 멈추지 않고,<br />
            그 기능을 <strong>쓰는 사람</strong>이 어디서 멈칫하는지까지 봅니다.
          </p>

          <dl class="profile reveal">
            <div><dt>이메일</dt><dd>{T('이메일 주소')} <button class="copy-btn copy-btn--light" type="button" data-copy="" aria-label="이메일 복사">복사</button></dd></div>
            <div><dt>전화</dt><dd>{T('전화번호')}</dd></div>
          </dl>

          <ul class="link-row reveal" aria-label="외부 링크">
            <li><a class="chip-link" href="#">{GITHUB_SVG}GitHub {T('링크')}</a></li>
            <li><a class="chip-link" href="#">{BLOG_SVG}블로그 {T('링크')}</a></li>
            <li><a class="chip-link chip-link--dark" href="cover-letter.html">자기소개서 읽기 →</a></li>
          </ul>
        </div>

        <!-- 증명사진 -->
        <figure class="photo reveal">
          <span class="photo__sticker">v1.1</span>
          <div class="ph-media ph-media--portrait" data-label="증명사진 (3:4)"></div>
          <figcaption>
            <strong>{T('이름')}</strong>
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
          <li><a href="#skills">기술</a></li>
        </ol>
      </aside>

      <div class="about-content">
        <!-- 01 학력 · 교육 -->
        <section class="a-sec" id="education">
          <div class="section__head reveal">
            <span class="section__no">01</span>
            <h2 class="section__title">학력 · 교육</h2>
          </div>
          <div class="edu">
            <div class="edu__group reveal">
              <h3>학력</h3>
              <ol>{edu_rows}
              </ol>
            </div>
            <div class="edu__group reveal">
              <h3>교육</h3>
              <ol>{course_rows}
              </ol>
            </div>
          </div>
        </section>

        <!-- 02 프로젝트: assets/js/projects.js 내용으로 채워집니다 -->
        <section class="a-sec" id="projects">
          <div class="section__head reveal">
            <span class="section__no">02</span>
            <h2 class="section__title">프로젝트</h2>
            <a class="section__more" href="projects.html">전체 보기 →</a>
          </div>
          <div class="proj-box reveal">
            <ol class="prows" data-project-rows></ol>
          </div>
        </section>

        <!-- 03 기술 -->
        <section class="a-sec" id="skills">
          <div class="section__head reveal">
            <span class="section__no">03</span>
            <h2 class="section__title">기술</h2>
            <p class="section__desc">써 본 것보다, 써서 무엇을 해결했는지를 함께 적습니다.</p>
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
         metrics={1: [('51 / 52종', '코드 수정 없이 데이터로 완성한 포션')],
                  3: [('12.7~20.9cm → 0.5cm', '평지 10m 착탄 오차 (빈 병, 각 5회 측정)')]}),
    dict(slug='udtt', md='udtt.md',
         thumb='UDTT_InGameMap', banner='UDTT_InGameMap',
         metrics={}),
    None,  # 세 번째 프로젝트 자리 (projects/project-3.html)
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
              <img src="{p_img(pr, pr['thumb'])}" alt="" loading="lazy" />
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
    ctx = mdpage.Ctx(pr['slug'], root)
    banner = f'''<div class="d-banner reveal">
        <img class="d-banner__bg" src="{root}{p_img(pr, pr['banner'])}" alt="" />
        <div class="d-banner__inner">
          <span class="d-banner__status">{html.escape(d['role'])}</span>
          <h1 class="d-banner__title">{html.escape(d['title'])}</h1>
          <p class="d-banner__summary">{mdpage.inline(o.get('게임', ''))}</p>
          <div class="d-banner__btns">
            <a class="btn btn--light btn--sm" href="{root}{pr['pdf']}" target="_blank" rel="noopener">PDF로 보기 ↗</a>
            <a class="btn btn--glass btn--sm" href="#">{GH_TODO(dark=True)}</a>
          </div>
        </div>
      </div>'''
    tech = ''.join(f'<li>{html.escape(t)}</li>' for t in p_tech(d))
    toc_cards = ''.join(f'''
            <a class="toc-card" href="#work-{c['no']}">
              <span class="toc-card__no">{c['no']:02d}</span>
              <strong>{html.escape(c['title'])}</strong>
              <span>{mdpage.inline(d['toc'].get(c['no'], ''))}</span>
            </a>''' for c in d['chapters'])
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
            <div class="overview-row"><span class="overview-row__k">링크</span><div class="d-links"><a href="#">{GH_TODO()}</a><a href="{root}{pr['pdf']}" target="_blank" rel="noopener">포트폴리오 PDF ↗</a></div></div>
          </div>
          <div class="toc-cards reveal">{toc_cards}
          </div>
        </section>'''
    works = ''.join(f'''

        <section class="d-sec" id="work-{c['no']}">
          <h2 class="d-sec__title"><span class="section__no">{c['no']:02d}</span>{html.escape(c['title'])}</h2>
          {f'<p class="d-sec__sub">{mdpage.inline(c["sub"])}</p>' if c['sub'] else ''}
          {mdpage.render_chapter(c, ctx, pr['metrics'].get(c['no']))}
        </section>''' for c in d['chapters'])
    toc_items = [('overview', '프로젝트 개요')] + [(f"work-{c['no']}", f'<span class="toc-no">{c["no"]:02d}</span>{html.escape(c["title"])}') for c in d['chapters']]
    return detail_shell(k, d['title'], banner, toc_items, overview + works)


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
def letter_q(no, sid, title, question, guide_items, note='', after=''):
    guide = ''.join(f'<li>{g}</li>' for g in guide_items)
    note_html = f'<p class="todo-block__note">{note}</p>' if note else ''
    return f"""
        <section class="lq reveal" id="{sid}" data-count>
          <header class="lq__head">
            <h2 class="lq__title"><span class="lq__no">{no}</span>{title}</h2>
            <span class="count" aria-live="polite"></span>
          </header>
          <p class="lq__question">{question}</p>
          <div class="lq__body essay__body">
            <p class="lq__subtitle">{T('[소제목] 이 글을 한 줄로 요약하는 제목', sm=False)}</p>
            <div class="todo-block">
              <b>채워야 할 내용 · 아래 순서로 문단을 나눠 이어서 작성</b>
              <ol class="guide">{guide}</ol>
              {note_html}
            </div>
          </div>{after}
        </section>"""

def page_letter():
    root = ''
    q1 = letter_q('01', 'intro-me', '자기소개', '나는 어떤 개발자인가', [
        '<b>한 줄 정체성</b> — 내가 어떤 관점으로 개발하는 사람인지',
        '<b>게임 개발 동기</b> — 이 정체성이 생긴 계기를 장면 위주로 짧게',
        '<b>현재 위치</b> — 주력 분야, 주로 쓰는 기술, 지금 파고 있는 것',
    ], note='여기서 내세운 키워드가 03 개발자로서의 역량까지 이어지게 써 주세요.')
    q2 = letter_q('02', 'motivation', '지원동기', '왜 이런 회사인가', [
        '<b>이런 회사를 찾는 이유</b> — 좋아하는 게임·장르, 공감하는 개발 방식 등 구체적인 근거',
        '<b>기여할 수 있는 지점</b> — 내 강점이 팀의 어떤 일에 쓰일 수 있는지',
        '<b>입사 후 포부</b> — 단기적으로 적응하고 기여할 것 → 장기적으로 성장할 방향',
    ], note='공개 사이트이므로 회사 이름 없이 일반형으로 씁니다.')
    q3 = letter_q('03', 'competency', '개발자로서의 역량', '무엇을 할 수 있는가', [
        '<b>강점 한 줄</b> — 01 자기소개의 정체성과 이어지는 강점',
        '<b>문제 해결 사례</b> (가장 길게) — 문제 상황 → 가설 → 시도 → 원인 발견 → 해결과 결과 → 배운 점',
        '<b>협업 · AI 활용</b> — 사례 안에 녹이거나 짧게 덧붙이기. AI 결과를 어떻게 검증하고 판단했는지',
        '<b>약점과 보완 노력</b> — 짧게, 지금 하고 있는 노력까지',
    ], after=f"""
          <a class="lq__link" href="projects/pomunculus.html#work-1">관련 포트폴리오 보기 → {T('연결할 프로젝트 · 작업')}</a>""")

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
          <li><a href="#intro-me"><span class="toc-no">01</span>자기소개</a></li>
          <li><a href="#motivation"><span class="toc-no">02</span>지원동기</a></li>
          <li><a href="#competency"><span class="toc-no">03</span>개발자로서의 역량</a></li>
        </ol>
      </aside>

      <!-- 문항마다 하나의 글: 작성할 때는 todo-block을 <p>문단</p> 여러 개로 바꿔 넣으세요 -->
      <article class="letter-paper">{q1}
{q2}
{q3}
      </article>
    </div>
  </main>"""
    return head('자기소개서 | 포트폴리오', root) + '\n' + body_open(root, 'letter') + nav(root, 'letter') + '\n' + main + '\n' + footer(root)

os.makedirs(os.path.join(OUT, 'projects'), exist_ok=True)

w = lambda rel, txt: open(os.path.join(OUT, rel), 'w', encoding='utf-8').write(txt)
if 'about' in ONLY:
    w('index.html', page_index())
if 'letter' in ONLY:
    w('cover-letter.html', page_letter())
if 'projects' in ONLY:
    w('projects.html', page_projects())
    w('assets/js/projects.js', write_projects_js())
    for k, pr in enumerate(PROJECTS):
        w(p_href(k), page_detail(k) if pr else page_detail_placeholder(k))
print('ok:', ', '.join(sorted(ONLY)))
