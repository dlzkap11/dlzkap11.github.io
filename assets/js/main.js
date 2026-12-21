(function () {
  'use strict';

  var root = document.documentElement;

  /* ---------- 테마 전환 ---------- */
  var themeBtn = document.getElementById('themeToggle');
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      localStorage.setItem('theme', next);
    });
  }

  /* ---------- 스크롤 시 내비게이션 테두리 ---------- */
  var nav = document.querySelector('.nav');
  function onScroll() {
    if (nav) nav.classList.toggle('is-scrolled', window.scrollY > 8);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---------- 현재 섹션 메뉴 강조 ---------- */
  var navLinks = Array.prototype.slice.call(document.querySelectorAll('.side-toc a[href^="#"]'));
  var sections = navLinks
    .map(function (a) { return document.querySelector(a.getAttribute('href')); })
    .filter(Boolean);

  if ('IntersectionObserver' in window && sections.length) {
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var id = '#' + entry.target.id;
        navLinks.forEach(function (a) {
          a.classList.toggle('is-active', a.getAttribute('href') === id);
        });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    sections.forEach(function (s) { spy.observe(s); });
  }

  /* ---------- 스크롤 등장 애니메이션 ---------- */
  var reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    reveals.forEach(function (el, i) {
      // 같은 묶음 안의 요소들은 살짝 시차를 두고 등장
      var siblings = el.parentElement ? el.parentElement.querySelectorAll(':scope > .reveal') : [];
      var idx = Array.prototype.indexOf.call(siblings, el);
      if (idx > 0) el.style.transitionDelay = Math.min(idx * 80, 320) + 'ms';
      io.observe(el);
    });
  } else {
    reveals.forEach(function (el) { el.classList.add('is-visible'); });
  }

  /* ---------- 프로젝트 목록 (assets/js/projects.js) ---------- */
  var list = window.PROJECTS || [];
  var base = document.body.getAttribute('data-root') || '';
  var esc = function (v) { return String(v).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var orTodo = function (v, label) { return v ? esc(v) : '<span class="todo todo--sm">' + label + '</span>'; };
  var thumbHtml = function (p, i, cls) {
    return p.thumb
      ? '<span class="' + cls + '"><img src="' + base + esc(p.thumb) + '" alt="" loading="lazy" /></span>'
      : '<span class="' + cls + ' is-empty"><span class="' + cls + '__no">' + String(i + 1).padStart(2, '0') + '</span></span>';
  };

  /* About me > 프로젝트 */
  var rows = document.querySelector('[data-project-rows]');
  if (rows && list.length) {
    rows.innerHTML = list.map(function (p, i) {
      return '<li><a class="prow" href="' + base + esc(p.href) + '">' +
        thumbHtml(p, i, 'pthumb') +
        '<span class="prow__date">' + orTodo(p.period, 'YYYY.MM – YYYY.MM') + '</span>' +
        '<span class="prow__body"><strong>' + orTodo(p.title, '프로젝트 이름') + '</strong>' +
        '<span class="prow__desc">' + orTodo(p.summary, '한 줄 소개') + '</span></span>' +
        '<span class="prow__go">포트폴리오 보기 <i aria-hidden="true">→</i></span>' +
        '</a></li>';
    }).join('');
  }

  /* ---------- 오른쪽 프로젝트 바로가기 ---------- */
  if (list.length) {
    var current = document.body.getAttribute('data-project') || '';
    var dock = document.createElement('nav');
    dock.className = 'quicknav';
    dock.setAttribute('aria-label', '프로젝트 바로가기');
    var html = '<a class="quicknav__head" href="' + base + 'projects.html">' +
      '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>' +
      '<span>프로젝트</span></a><ul>';
    list.forEach(function (p, i) {
      var id = (p.href.split('/').pop() || '').replace('.html', '');
      var thumb = p.thumb
        ? '<img src="' + base + esc(p.thumb) + '" alt="" loading="lazy" />'
        : '<span class="quicknav__ph">' + String(i + 1).padStart(2, '0') + '</span>';
      var title = orTodo(p.title, '이름');
      html += '<li><a class="quicknav__item' + (id === current ? ' is-current' : '') + '" href="' + base + p.href + '"' +
        (id === current ? ' aria-current="page"' : '') + '>' +
        '<span class="quicknav__thumb">' + thumb + '</span>' +
        '<span class="quicknav__title">' + title + '</span></a></li>';
    });
    html += '</ul><a class="quicknav__contact" href="#contact">' +
      '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M4 7l8 6 8-6"/></svg>' +
      '<span>Contact</span></a>';
    dock.innerHTML = html;
    document.body.appendChild(dock);
  }

  /* ---------- 뒤로가기 ---------- */
  document.querySelectorAll('[data-back]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      // 이 사이트 안에서 넘어왔으면 이전 페이지로, 아니면 프로젝트 목록으로
      var fromSite = document.referrer && document.referrer.indexOf(location.host) !== -1;
      if (fromSite && history.length > 1) history.back();
      else location.href = btn.getAttribute('data-fallback') || '../index.html';
    });
  });

  /* ---------- 이미지 크게 보기 (프로젝트 상세) ---------- */
  var zooms = document.querySelectorAll('[data-zoom]');
  if (zooms.length) {
    var box = document.createElement('div');
    box.className = 'lightbox';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-modal', 'true');
    box.innerHTML = '<img alt="" /><p></p>';
    document.body.appendChild(box);
    var boxImg = box.querySelector('img'), boxCap = box.querySelector('p');
    var close = function () { box.classList.remove('is-open'); };
    zooms.forEach(function (a) {
      a.addEventListener('click', function (e) {
        e.preventDefault();
        var img = a.querySelector('img');
        boxImg.src = a.getAttribute('href');
        boxImg.alt = img ? img.alt : '';
        boxCap.textContent = img ? img.alt : '';
        box.classList.add('is-open');
      });
    });
    box.addEventListener('click', close);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
  }

  /* ---------- 자기소개서: 글자 수 ---------- */
  var countables = document.querySelectorAll('[data-count]');
  if (countables.length) {
    // '채워야 할 내용' 표시와 소제목은 빼고, 본문만 셉니다.
    var measure = function (el) {
      var text = '';
      el.querySelectorAll('.essay__body').forEach(function (body) {
        var clone = body.cloneNode(true);
        clone.querySelectorAll('.todo, .todo-block, .count, .lq__subtitle, .lq__h, .lq__ref').forEach(function (n) { n.remove(); });
        text += ' ' + clone.textContent;
      });
      return {
        withSpace: text.replace(/\s+/g, ' ').trim().length,
        noSpace: text.replace(/\s/g, '').length
      };
    };
    var fmt = function (c) { return '공백 포함 ' + c.withSpace.toLocaleString() + '자 · 제외 ' + c.noSpace.toLocaleString() + '자'; };
    var total = { withSpace: 0, noSpace: 0 };
    countables.forEach(function (el) {
      var c = measure(el);
      el._count = c;
      var slot = el.querySelector('.count');
      if (slot) slot.textContent = fmt(c);
      total.withSpace += c.withSpace; total.noSpace += c.noSpace;
    });
    document.querySelectorAll('[data-section]').forEach(function (sec) {
      var sum = { withSpace: 0, noSpace: 0 };
      sec.querySelectorAll('[data-count]').forEach(function (el) { sum.withSpace += el._count.withSpace; sum.noSpace += el._count.noSpace; });
      var slot = sec.querySelector('[data-section-count]');
      if (slot) slot.textContent = '(' + fmt(sum) + ')';
    });
    var totalSlot = document.getElementById('totalCount');
    if (totalSlot) totalSlot.textContent = '전체 ' + fmt(total);

    var toggle = document.getElementById('countToggle');
    var setCount = function (on) {
      document.body.classList.toggle('show-count', on);
      if (toggle) toggle.setAttribute('aria-pressed', String(on));
      localStorage.setItem('showCount', on ? '1' : '0');
    };
    setCount(localStorage.getItem('showCount') === '1');
    if (toggle) toggle.addEventListener('click', function () { setCount(!document.body.classList.contains('show-count')); });
  }

  /* ---------- 자기소개서 "관련 작업" · 기술에서 왔을 때 되돌아가기 ---------- */
  var from = new URLSearchParams(location.search).get('from');
  if (from && /^(qa-)?(ref|skill|case)-[\w-]+$/.test(from) && /\/projects\//.test(location.pathname)) {
    // qa- 로 시작하면 게임 QA 페이지(qa.html)에서 온 것
    var isQa = from.indexOf('qa-') === 0;
    var kind = from.replace(/^qa-/, '');
    var backPage = isQa ? '../qa.html' : '../index.html';
    var back = document.createElement('a');
    back.className = 'back-to-letter';
    back.href = new URL(backPage + '#' + from, location.href).href;
    back.innerHTML = '<span aria-hidden="true">←</span> ' + (kind.indexOf('skill-') === 0 ? '기술로' : kind.indexOf('case-') === 0 ? 'QA 관점으로 본 작업으로' : '자기소개서로') + ' 돌아가기';
    back.addEventListener('click', function (e) {
      // 자기소개서에서 바로 왔으면 브라우저 뒤로 가기: 보던 스크롤 위치 그대로 돌아간다
      var ref = document.referrer ? new URL(document.referrer) : null;
      var fromAbout = ref && ref.host === location.host && (isQa
        ? new URL(backPage, location.href).pathname === ref.pathname
        : new URL('../index.html', location.href).pathname.replace(/index\.html$/, '') === ref.pathname.replace(/index\.html$/, ''));
      if (fromAbout && history.length > 1) { e.preventDefault(); history.back(); }
    });
    document.body.appendChild(back);
  }

  /* ---------- 인쇄 / PDF 저장 ---------- */
  var printBtn = document.getElementById('printBtn');
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });
})();
