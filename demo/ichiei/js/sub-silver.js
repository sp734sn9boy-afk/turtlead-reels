// 一栄工務店 見本HP 下層4ページの動き（2026-12-16）
// top-silver.js（上の帯・メニュー・見出しの文字・写真の幕など）の後に読み込む。
// ここでは、ページの最初の画面の出方、よくある質問の開け閉め、見本フォーム、写真の拡大だけを足す。
// GSAPが読めないとき・動きを減らす設定の人は、何も隠さない（最初から全部見える）。
(function () {
  var d = document;
  var qa = function (s) { return Array.prototype.slice.call(d.querySelectorAll(s)); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // よくある質問：JSが動くときだけ閉じた状態から始める
  qa('.faq__q').forEach(function (q) {
    var a = d.getElementById(q.getAttribute('aria-controls'));
    if (!a) return;
    q.setAttribute('aria-expanded', 'false'); a.hidden = true; a.style.height = '0px';
    q.addEventListener('click', function () {
      var open = q.getAttribute('aria-expanded') !== 'true';
      q.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (reduce) { a.hidden = !open; a.style.height = open ? 'auto' : '0px'; return; }
      if (open) {
        a.hidden = false; a.style.height = '0px';
        requestAnimationFrame(function () { a.style.height = a.scrollHeight + 'px'; });
        a.addEventListener('transitionend', function f() { a.style.height = 'auto'; a.removeEventListener('transitionend', f); });
      } else {
        a.style.height = a.scrollHeight + 'px';
        requestAnimationFrame(function () { requestAnimationFrame(function () { a.style.height = '0px'; }); });
        a.addEventListener('transitionend', function f() { a.hidden = true; a.removeEventListener('transitionend', f); });
      }
    });
  });

  // 見本フォーム：送信しない
  qa('form[data-sample]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var m = f.querySelector('.form__msg');
      if (m) { m.classList.add('is-on'); m.focus(); }
    });
  });

  // 写真の拡大（施工実績）
  var lb = d.querySelector('.lb');
  if (lb) {
    var last;
    var open = function (el) {
      last = el;
      var img = el.querySelector('img');
      lb.querySelector('img').src = img.src; lb.querySelector('img').alt = img.alt;
      lb.querySelector('figcaption').textContent = el.getAttribute('data-lb');
      lb.classList.add('is-open'); lb.querySelector('button').focus();
    };
    var close = function () { lb.classList.remove('is-open'); if (last) last.focus(); };
    qa('[data-lb]').forEach(function (el) {
      el.addEventListener('click', function () { open(el); });
      el.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(el); } });
    });
    lb.querySelector('button').addEventListener('click', close);
    lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && lb.classList.contains('is-open')) close(); });
  }

  if (reduce || !window.gsap || !window.ScrollTrigger) return;
  var sumaho = window.matchMedia('(hover: none), (pointer: coarse), (max-width: 900px)').matches; // スマホではスクロール連動の演出をしない（2026-12-23）

  // ページの最初の画面：銀の英字がせり上がり、線が伸びる
  if (d.querySelector('.ph')) {
    var tl = gsap.timeline({ defaults: { ease: 'power3.out' }, delay: .1 });
    tl.from('.ph__bg img', { scale: 1.14, duration: 2.4, ease: 'power2.out' }, 0)
      .from('.ph__en .gyo > span', { yPercent: 105, duration: .85, stagger: .12, ease: 'power4.out' }, .1)
      .from('.ph__sen', { scaleX: 0, duration: .9, ease: 'power3.inOut' }, '-=.5')
      .from('.crumb, .ph__tag span', { y: 14, autoAlpha: 0, duration: .5, stagger: .06 }, '-=.7')
      .from('.ph__ttl .gyo', { yPercent: 60, autoAlpha: 0, duration: .6, stagger: .1 }, '-=.45')
      .from('.ph__lead, .ph__job, .ph__btns > *', { y: 18, autoAlpha: 0, duration: .55, stagger: .08 }, '-=.35')
      .from('.ph__real, .ph__no', { autoAlpha: 0, duration: .8 }, '-=.4');
    if (!sumaho) gsap.to('.ph__in', { yPercent: -18, autoAlpha: .3, ease: 'none', scrollTrigger: { trigger: '.ph', start: 'top top', end: 'bottom top', scrub: true } });
    if (!sumaho) gsap.to('.ph__bg', { yPercent: 14, ease: 'none', scrollTrigger: { trigger: '.ph', start: 'top top', end: 'bottom top', scrub: true } });
  }

  qa('.band__ji').forEach(function (j) {
    if (!sumaho) gsap.fromTo(j, { xPercent: 6 }, { xPercent: -8, ease: 'none', scrollTrigger: { trigger: j.parentNode, start: 'top bottom', end: 'bottom top', scrub: .6 } });
  });
})();
