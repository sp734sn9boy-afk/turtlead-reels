/* 髙山自動車板金塗装 HP見本  動き（GSAP＋ScrollTrigger） */
(function () {
  window.__tkReady = true;
  var d = document, root = d.documentElement;

  /* ---- メニュー（下から出る） ---- */
  var sheet = d.getElementById('menu');
  var opener = d.querySelector('.d-menu');
  function openMenu() {
    if (!sheet) return;
    sheet.hidden = false;
    opener && opener.setAttribute('aria-expanded', 'true');
    d.body.style.overflow = 'hidden';
    var first = sheet.querySelector('.sheet-close');
    first && first.focus();
  }
  function closeMenu() {
    if (!sheet || sheet.hidden) return;
    sheet.hidden = true;
    opener && opener.setAttribute('aria-expanded', 'false');
    d.body.style.overflow = '';
    opener && opener.focus();
  }
  opener && opener.addEventListener('click', openMenu);
  if (sheet) {
    sheet.addEventListener('click', function (e) {
      if (e.target.closest('[data-close]')) closeMenu();
      if (e.target.closest('.sheet-nav a') && e.target.closest('a').getAttribute('href').indexOf('#') > -1) closeMenu();
    });
    d.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') closeMenu();
      if (e.key === 'Tab' && !sheet.hidden) {
        var f = sheet.querySelectorAll('a,button');
        var a = f[0], z = f[f.length - 1];
        if (e.shiftKey && d.activeElement === a) { e.preventDefault(); z.focus(); }
        else if (!e.shiftKey && d.activeElement === z) { e.preventDefault(); a.focus(); }
      }
    });
  }

  /* ---- FAX番号のコピー ---- */
  d.querySelectorAll('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var t = b.getAttribute('data-copy');
      var done = function () { var o = b.textContent; b.textContent = 'コピーしました'; b.classList.add('done'); setTimeout(function () { b.textContent = o; b.classList.remove('done'); }, 1800); };
      if (navigator.clipboard) navigator.clipboard.writeText(t).then(done, done); else done();
    });
  });

  /* ---- ページ上部の電話ボタンが画面下（カプセルの位置）にある間は、カプセルを下へ隠す（重なり防止） ---- */
  var dock = d.querySelector('.dock');
  var heroBtns = d.querySelector('.hero .btns, .khero .bigtel');
  if (dock && heroBtns) {
    var ticking = false;
    var check = function () {
      ticking = false;
      if (getComputedStyle(dock).display === 'none') return;
      var r = heroBtns.getBoundingClientRect(), zone = window.innerHeight - 110;
      dock.classList.toggle('is-off', r.bottom > zone && r.top < window.innerHeight);
    };
    var onScroll = function () { if (!ticking) { ticking = true; requestAnimationFrame(check); } };
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    check();
  }

  /* ---- 動き ---- */
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || !window.gsap || !window.ScrollTrigger) { root.classList.remove('js'); return; }

  try {
    gsap.registerPlugin(ScrollTrigger);
    var ease = 'power3.out';

    // ページ上の赤い線（読み進めた分だけ塗られる）
    gsap.to('.paintline', { scaleX: 1, ease: 'none', scrollTrigger: { trigger: d.body, start: 'top top', end: 'bottom bottom', scrub: .3 } });

    // ヒーロー：写真がテープをはがすように現れる → キャッチが下から
    var heroPh = d.querySelector('.hero .rv-wipe');
    var tl = gsap.timeline({ defaults: { ease: ease } });
    if (heroPh) {
      tl.to(heroPh, { clipPath: 'inset(0 0% 0 0)', duration: 1.1, ease: 'power4.inOut' })
        .from('.hero-tape', { x: -40, opacity: 0, duration: .6 }, '-=.4');
    }
    if (d.querySelector('.hero-catch')) {
      tl.to('.hero-catch .ln > span', { y: 0, duration: .9, stagger: .14 }, heroPh ? '-=.7' : 0);
    }

    // 下層ページのヒーロー写真（スクロールしなくても見える位置）
    gsap.utils.toArray('.rv-wipe').forEach(function (el) {
      if (el === heroPh) return;
      gsap.to(el, { clipPath: 'inset(0 0% 0 0)', duration: 1.1, ease: 'power4.inOut', scrollTrigger: { trigger: el, start: 'top 92%', once: true } });
    });

    // テープの小見出し：貼るように左から
    gsap.utils.toArray('.rv-tape').forEach(function (el) {
      gsap.to(el, { clipPath: 'inset(0 0% 0 0)', duration: .7, ease: 'power2.out', scrollTrigger: { trigger: el, start: 'top 90%', once: true } });
    });

    // 見出し・文章：ふわっと上がる
    gsap.utils.toArray('.rv').forEach(function (el) {
      gsap.to(el, { opacity: 1, y: 0, duration: .9, ease: ease, scrollTrigger: { trigger: el, start: 'top 90%', once: true } });
    });

    // まとまり：順番に
    gsap.utils.toArray('.rv-stag').forEach(function (g) {
      gsap.to(g.children, { opacity: 1, y: 0, duration: .7, ease: ease, stagger: .09, scrollTrigger: { trigger: g, start: 'top 88%', once: true } });
    });

    // 写真のパララックス
    gsap.utils.toArray('.px > img').forEach(function (img) {
      gsap.fromTo(img, { yPercent: -6 }, { yPercent: 6, ease: 'none', scrollTrigger: { trigger: img.parentNode, start: 'top bottom', end: 'bottom top', scrub: true } });
    });

    // 磨いた塗装面に光が走る（スクロール連動）
    gsap.utils.toArray('.gloss, .keystrip').forEach(function (band) {
      var hl = band.querySelector('.gloss-hl');
      if (!hl) return;
      gsap.fromTo(hl, { xPercent: -130 }, { xPercent: 300, ease: 'none', scrollTrigger: { trigger: band, start: 'top bottom', end: 'bottom top', scrub: .6 } });
    });

    // 流れの矢印：のびる
    var wide = window.matchMedia('(min-width:1000px)').matches;
    gsap.utils.toArray('.flow li').forEach(function (li, i) {
      var ic = li.querySelector('.flow-ic');
      var ar = li.querySelector('.flow-arrow');
      var t = gsap.timeline({ scrollTrigger: { trigger: li, start: 'top 85%', once: true } });
      t.from(ic, { scale: .4, opacity: 0, duration: .5, ease: 'back.out(2)', delay: wide ? i * .15 : 0 })
       .from(li.querySelector('div'), { opacity: 0, y: 16, duration: .5 }, '-=.25');
      if (ar) t.from(ar, wide ? { scaleX: 0, duration: .5 } : { scaleY: 0, duration: .5 }, '-=.2');
    });

    // チェックリスト：チェックが入っていく
    var cl = d.querySelector('.checklist');
    if (cl) {
      gsap.to(cl.querySelectorAll('.cbox path'), { strokeDashoffset: 0, duration: .45, stagger: .28, ease: 'power2.out', scrollTrigger: { trigger: cl, start: 'top 75%', once: true } });
    }

    // 色見本チップ：少し回転しながら並ぶ
    gsap.utils.toArray('.chips .chip-sw').forEach(function (sw) {
      gsap.from(sw, { rotation: -4, transformOrigin: '0% 100%', duration: .8, ease: 'back.out(1.6)', scrollTrigger: { trigger: sw, start: 'top 90%', once: true } });
    });

    // カプセルが下から出る
    if (dock && !dock.classList.contains('is-off')) gsap.from(dock, { y: 90, opacity: 0, duration: .7, delay: .5, ease: 'back.out(1.4)', clearProps: 'transform,opacity' });

    window.addEventListener('load', function () { ScrollTrigger.refresh(); });
  } catch (err) {
    root.classList.remove('js');
  }
})();
