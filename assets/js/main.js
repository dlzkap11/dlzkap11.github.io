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

  /* ---------- 오른쪽 프로젝트 바로가기 ---------- */
  var list = window.PROJECTS || [];
  if (list.length) {
    var base = document.body.getAttribute('data-root') || '';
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
        ? '<img src="' + base + p.thumb + '" alt="" loading="lazy" />'
        : '<span class="quicknav__ph">' + String(i + 1).padStart(2, '0') + '</span>';
      var title = p.title ? p.title : '<span class="todo todo--sm">이름</span>';
      html += '<li><a class="quicknav__item' + (id === current ? ' is-current' : '') + '" href="' + base + p.href + '"' +
        (id === current ? ' aria-current="page"' : '') + '>' +
        '<span class="quicknav__thumb">' + thumb + '</span>' +
        '<span class="quicknav__title">' + title + '</span></a></li>';
    });
    dock.innerHTML = html + '</ul>';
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

  /* ---------- 이메일 복사 ---------- */
  var toast = document.getElementById('toast');
  function showToast(msg) {
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add('is-show');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(function () { toast.classList.remove('is-show'); }, 1800);
  }
  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var text = btn.getAttribute('data-copy');
      if (!text) { showToast('이메일 주소를 먼저 채워 주세요'); return; }
      if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(function () { showToast('복사했습니다'); });
      }
    });
  });
})();
