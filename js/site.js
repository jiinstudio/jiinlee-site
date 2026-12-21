// Home: words of the intro darken one by one as the page scrolls.
(function () {
  var p = document.querySelector('[data-reveal]');
  if (!p) return;
  var w = p.querySelectorAll('.w'), n = w.length, ticking = false;
  function update() {
    ticking = false;
    // the intro stays pinned while its track scrolls; words fill over that distance
    var track = p.closest('.hero-track'), hero = p.closest('.intro-hero');
    var range = Math.max(200, track.offsetHeight - hero.offsetHeight - 40);
    var prog = Math.min(1, Math.max(0, (window.scrollY - track.offsetTop + 10) / range));
    for (var i = 0; i < n; i++) {
      var t = Math.min(1, Math.max(0, prog * n - i));
      w[i].style.opacity = (0.18 + 0.82 * t).toFixed(3);
    }
  }
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  update();
})();
// Lightbox for photo pages + carousels on Trust Lease. No dependencies.
(function () {
  var lb = document.querySelector('.lightbox');
  function open(src) { if (!lb) return; lb.querySelector('img').src = src; lb.classList.add('open'); document.body.style.overflow = 'hidden'; }
  function close() { if (!lb) return; lb.classList.remove('open'); lb.querySelector('img').removeAttribute('src'); document.body.style.overflow = ''; }
  if (lb) {
    lb.addEventListener('click', close);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    document.querySelectorAll('[data-full]').forEach(function (b) { b.addEventListener('click', function () { open(b.getAttribute('data-full')); }); });
  }
  document.querySelectorAll('[data-carousel]').forEach(function (c) {
    var track = c.querySelector('.track'), slides = track.children, i = 0;
    var prev = c.querySelector('.prev'), next = c.querySelector('.next'), thumbs = c.querySelectorAll('.thumbs button');
    function go(n) {
      i = Math.max(0, Math.min(slides.length - 1, n));
      track.style.transform = 'translateX(' + (-100 * i) + '%)';
      prev.disabled = i === 0; next.disabled = i === slides.length - 1;
      thumbs.forEach(function (t, k) { t.setAttribute('aria-current', k === i ? 'true' : 'false'); });
    }
    prev.addEventListener('click', function () { go(i - 1); });
    next.addEventListener('click', function () { go(i + 1); });
    thumbs.forEach(function (t, k) { t.addEventListener('click', function () { go(k); }); });
    Array.prototype.forEach.call(slides, function (s) { s.addEventListener('click', function () { open(s.src); }); });
    var x0 = null;
    track.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    track.addEventListener('touchend', function (e) { if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) go(i + (dx < 0 ? 1 : -1)); x0 = null; });
    go(0);
  });
})();
