const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// ---------- Hero entrance ----------
document.querySelectorAll('.hero .reveal').forEach((el, i) => el.style.setProperty('--d', i));
window.addEventListener('load', () => document.body.classList.add('is-loaded'));

// ---------- Mobile drawer (slides in from the right) ----------
const toggle = document.querySelector('.menu-toggle');
const drawer = document.getElementById('mobile-menu');
const rootEl = document.documentElement;
const isMenuOpen = () => rootEl.classList.contains('menu-open');

function setMenu(open) {
  rootEl.classList.toggle('menu-open', open);
  toggle.setAttribute('aria-expanded', String(open));
  drawer.inert = !open;
  if (open) setTimeout(() => drawer.querySelector('.drawer-close').focus({ preventScroll: true }), 60);
}
toggle.addEventListener('click', () => setMenu(true));
document.querySelectorAll('[data-drawer-close], .drawer a').forEach(el => el.addEventListener('click', () => {
  const wasOpen = isMenuOpen();
  setMenu(false);
  if (wasOpen && el.matches('[data-drawer-close]')) toggle.focus({ preventScroll: true });
}));
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && isMenuOpen()) { setMenu(false); toggle.focus(); }
});
// close if the screen grows past the drawer breakpoint
matchMedia('(min-width: 1321px)').addEventListener('change', e => e.matches && setMenu(false));

// ---------- Active nav link follows scroll ----------
const navLinks = [...document.querySelectorAll('.nav-links a[href^="#"]:not([href="#"])')];
const spyTargets = navLinks
  .filter(a => a.getAttribute('href') !== '#top')       // "#top" is the navbar itself
  .map(a => document.querySelector(a.getAttribute('href')))
  .filter(Boolean);
const setActive = id => navLinks.forEach(a => a.classList.toggle('active', a.getAttribute('href') === id));

const spy = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (entry.isIntersecting) setActive('#' + entry.target.id);
  });
}, { rootMargin: '-45% 0px -50% 0px' });
spyTargets.forEach(t => spy.observe(t));

// "Home" is active while the hero is on screen
const heroEl = document.querySelector('.hero');
if (heroEl) {
  const onHomeCheck = () => {
    if (window.scrollY < heroEl.offsetHeight - window.innerHeight / 2) setActive('#top');
  };
  window.addEventListener('scroll', onHomeCheck, { passive: true });
  onHomeCheck();
}

// ---------- Scroll reveal (staggered within each group) ----------
const revealEls = document.querySelectorAll('.fade-up');
const revealer = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (!entry.isIntersecting) return;
    const el = entry.target;
    const siblings = [...el.parentElement.querySelectorAll(':scope > .fade-up')];
    el.style.transitionDelay = `${Math.max(0, siblings.indexOf(el)) * 90}ms`;
    el.classList.add('in');
    revealer.unobserve(el);
  });
}, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });
revealEls.forEach(el => revealer.observe(el));

// ---------- Count-up stats ----------
function countUp(el) {
  const target = parseFloat(el.dataset.count);
  const decimals = parseInt(el.dataset.decimals || '0', 10);
  const suffix = el.dataset.suffix || '';
  if (reduceMotion) { el.textContent = target.toFixed(decimals) + suffix; return; }
  const start = performance.now();
  const dur = 1600;
  const tick = now => {
    const p = Math.min(1, (now - start) / dur);
    const eased = 1 - Math.pow(1 - p, 3);
    el.textContent = (target * eased).toFixed(decimals) + suffix;
    if (p < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
const counter = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (!entry.isIntersecting) return;
    countUp(entry.target);
    counter.unobserve(entry.target);
  });
}, { threshold: 0.6 });
document.querySelectorAll('[data-count]').forEach(el => counter.observe(el));

// ---------- Projects slider ----------
const track = document.querySelector('.projects-track');
const arrows = document.querySelectorAll('.slider-nav .arrow-btn');

function updateArrows() {
  const max = track.scrollWidth - track.clientWidth - 2;
  arrows[0].disabled = track.scrollLeft <= 2;
  arrows[1].disabled = track.scrollLeft >= max;
}
arrows.forEach(btn => btn.addEventListener('click', () => {
  const card = track.querySelector('.project');
  const step = card ? card.getBoundingClientRect().width + 20 : 300;
  track.scrollBy({ left: step * Number(btn.dataset.dir), behavior: reduceMotion ? 'auto' : 'smooth' });
}));
track.addEventListener('scroll', updateArrows, { passive: true });
window.addEventListener('resize', updateArrows);
updateArrows();

// Drag-to-scroll with the mouse (open hand = grab, closed hand while holding)
let drag = null;
let suppressClick = false;
track.addEventListener('pointerdown', e => {
  if (e.pointerType !== 'mouse' || e.button !== 0) return;
  drag = { x: e.clientX, left: track.scrollLeft, moved: false };
  track.classList.add('is-dragging');
  track.style.scrollSnapType = 'none';
  track.style.scrollBehavior = 'auto';
});
window.addEventListener('pointermove', e => {
  if (!drag) return;
  const dx = e.clientX - drag.x;
  if (Math.abs(dx) > 5) drag.moved = true;
  track.scrollLeft = drag.left - dx;
});
function endDrag() {
  if (!drag) return;
  suppressClick = drag.moved;          // a drag that moved must not count as a click
  track.classList.remove('is-dragging');
  track.style.scrollSnapType = '';
  track.style.scrollBehavior = '';
  drag = null;
  setTimeout(() => { suppressClick = false; }, 0);
}
window.addEventListener('pointerup', endDrag);
window.addEventListener('pointercancel', endDrag);
// swallow the click that the browser fires right after releasing a drag
track.addEventListener('click', e => {
  if (suppressClick) { e.preventDefault(); e.stopPropagation(); suppressClick = false; }
}, true);
track.addEventListener('dragstart', e => e.preventDefault());

// ---------- Gentle parallax on About images ----------
const parallaxEls = document.querySelectorAll('.parallax');
if (!reduceMotion && parallaxEls.length) {
  let ticking = false;
  const runParallax = () => {
    const vh = window.innerHeight;
    parallaxEls.forEach(el => {
      const r = el.parentElement.getBoundingClientRect();
      const offset = (r.top + r.height / 2 - vh / 2);
      el.style.transform = `translateY(${offset * parseFloat(el.dataset.speed)}px)`;
    });
    ticking = false;
  };
  window.addEventListener('scroll', () => {
    if (!ticking) { requestAnimationFrame(runParallax); ticking = true; }
  }, { passive: true });
  runParallax();
}

// ---------- Partner logos marquee (duplicate once for a seamless loop) ----------
const marqueeTrack = document.querySelector('.marquee-track');
if (marqueeTrack && !reduceMotion) {
  [...marqueeTrack.children].forEach(img => {
    const clone = img.cloneNode(true);
    clone.alt = '';
    clone.setAttribute('aria-hidden', 'true');
    marqueeTrack.appendChild(clone);
  });
}

// ---------- Enquiry popup (Enquire Now / Consult Now / Talk to an expert) ----------
const enquire = document.getElementById('enquire');
if (enquire) {
  document.querySelectorAll('[data-enquire]').forEach(btn => btn.addEventListener('click', e => {
    e.preventDefault();
    setMenu(false);
    enquire.showModal();
    enquire.querySelector('input').focus();
  }));
  enquire.querySelector('[data-close]').addEventListener('click', () => enquire.close());
  enquire.addEventListener('click', e => {           // close when the click lands outside the box (on the backdrop)
    const r = enquire.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) enquire.close();
  });
}

// ---------- Demo site: outside links don't navigate, they show a tooltip instead ----------
const demoTip = document.createElement('div');
demoTip.className = 'demo-tip';
demoTip.setAttribute('role', 'status');
demoTip.setAttribute('aria-live', 'polite');
demoTip.textContent = 'This is a demo site. This link goes live once the website is yours.';
document.body.appendChild(demoTip);
let demoTimer = null;
let demoTipY = 0;

function showDemoTip(link) {
  const r = link.getBoundingClientRect();
  demoTip.classList.remove('is-visible', 'is-below');
  demoTip.classList.toggle('on-dark', !!link.closest('.footer'));
  // measure, then place centred above the link (or below if there's no room)
  const tw = demoTip.offsetWidth, th = demoTip.offsetHeight, pad = 12;
  const vw = document.documentElement.clientWidth;
  const left = Math.min(Math.max(r.left + r.width / 2 - tw / 2, pad), vw - tw - pad);
  const below = r.top - th - 12 < pad;
  demoTipY = window.scrollY;
  demoTip.style.left = `${left}px`;
  demoTip.style.top = `${below ? r.bottom + 12 : r.top - th - 12}px`;
  demoTip.style.setProperty('--arrow-x', `${Math.min(Math.max(r.left + r.width / 2 - left, 16), tw - 16)}px`);
  demoTip.classList.toggle('is-below', below);
  void demoTip.offsetWidth;
  demoTip.classList.add('is-visible');
  clearTimeout(demoTimer);
  demoTimer = setTimeout(() => demoTip.classList.remove('is-visible'), 2600);
}
// capture phase, so the drawer stays open and no other click handler runs
['click', 'auxclick'].forEach(type => document.addEventListener(type, e => {
  const link = e.target.closest('a[data-demo]');
  if (!link) return;
  e.preventDefault();
  e.stopPropagation();
  showDemoTip(link);
}, true));
// hide once the page has really scrolled away (ignore tiny/settling scrolls)
window.addEventListener('scroll', () => {
  if (Math.abs(window.scrollY - demoTipY) > 60) demoTip.classList.remove('is-visible');
}, { passive: true });

// ---------- Callback form (demo: nothing is sent) ----------
const cbForm = document.querySelector('.callback-form');
if (cbForm) {
  cbForm.addEventListener('submit', e => {
    e.preventDefault();
    const msg = cbForm.querySelector('.form-msg');
    const fields = [...cbForm.querySelectorAll('input[required]')];
    fields.forEach(f => f.classList.toggle('invalid', !f.checkValidity()));
    const firstBad = fields.find(f => !f.checkValidity());
    if (firstBad) {
      msg.textContent = 'Please enter your name and a valid mobile number.';
      firstBad.focus();
      return;
    }
    // demo site: nothing is sent anywhere
    msg.textContent = 'Thanks! This is a demo site, so the form goes live once the website is yours.';
    cbForm.reset();
    setTimeout(() => enquire?.close(), 2500);
  });
  cbForm.addEventListener('input', e => e.target.classList.remove('invalid'));
}


// ---------- FAQ accordion (smooth open/close, one at a time) ----------
const faqItems = [...document.querySelectorAll('.faq-item')];
const FAQ_EASE = 'cubic-bezier(.65,0,.35,1)';
const FAQ_MS = reduceMotion ? 0 : 520;

function faqAnimate(item, opening) {
  const body = item.querySelector('.faq-answer');
  // closed <details> content still reports a layout height, so a closed item starts from 0;
  // an open (or mid-animation) item starts from whatever height it has right now
  const start = item.open ? body.getBoundingClientRect().height : 0;
  item._anim?.cancel();
  item.classList.toggle('is-open', opening);
  if (opening) item.open = true;
  const end = opening ? body.scrollHeight : 0;
  const anim = body.animate(
    [{ height: `${start}px`, opacity: opening ? 0 : 1 },
     { height: `${end}px`,   opacity: opening ? 1 : 0 }],
    { duration: FAQ_MS, easing: FAQ_EASE }
  );
  item._anim = anim;
  const done = () => {
    if (item._anim !== anim) return;          // a newer click took over
    if (!opening) item.open = false;
    item._anim = null;
  };
  anim.onfinish = done;
  setTimeout(done, FAQ_MS + 60);              // safety net if the finish event is skipped
}

faqItems.forEach(item => {
  item.querySelector('summary').addEventListener('click', e => {
    e.preventDefault();
    const opening = !item.classList.contains('is-open');
    if (opening) faqItems.forEach(o => o !== item && o.classList.contains('is-open') && faqAnimate(o, false));
    faqAnimate(item, opening);
  });
});

// ---------- Testimonial rotator (auto-advances every 5s, pauses on hover/focus) ----------
const rotator = document.querySelector('.testi-rotator');
if (rotator) {
  const slides = [...rotator.querySelectorAll('.testi-slide')];
  const dots = [...rotator.querySelectorAll('.testi-dot')];
  const MS = 5000;
  rotator.style.setProperty('--testi-ms', MS + 'ms');
  let idx = 0, timer = null, paused = false;

  const show = i => {
    idx = (i + slides.length) % slides.length;
    slides.forEach((s, k) => { s.classList.toggle('is-active', k === idx); s.setAttribute('aria-hidden', String(k !== idx)); });
    dots.forEach((d, k) => {
      d.classList.remove('is-active');
      if (k === idx) { void d.offsetWidth; d.classList.add('is-active'); }   // restart progress bar
    });
  };
  const start = () => { clearInterval(timer); if (!reduceMotion) timer = setInterval(() => { if (!paused) show(idx + 1); }, MS); };
  const setPaused = p => { paused = p; rotator.classList.toggle('is-paused', p); };

  dots.forEach((d, k) => d.addEventListener('click', () => { show(k); start(); }));
  rotator.addEventListener('mouseenter', () => setPaused(true));
  rotator.addEventListener('mouseleave', () => { setPaused(false); show(idx); start(); });
  rotator.addEventListener('focusin', () => setPaused(true));
  rotator.addEventListener('focusout', () => setPaused(false));
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { show(idx); start(); } });
  start();
}

// ---------- Sticky navbar: frosted background + border once the page scrolls ----------
const navbar = document.querySelector('.navbar');
const onNavScroll = () => navbar.classList.toggle('is-scrolled', window.scrollY > 12);
window.addEventListener('scroll', onNavScroll, { passive: true });
onNavScroll();

// ---------- "#top" links (logo, Home, Scroll to Top): the navbar is fixed, so scroll the window itself ----------
document.querySelectorAll('a[href="#top"]').forEach(a => a.addEventListener('click', e => {
  e.preventDefault();
  setMenu(false);
  window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' });
  history.replaceState(null, '', location.pathname + location.search);
}));

// ---------- Footer year (always the current year) ----------
const yearEl = document.getElementById('year');
if (yearEl) yearEl.textContent = new Date().getFullYear();

// ---------- 3D design vs actual site slider ----------
document.querySelectorAll('.ba-slider').forEach(slider => {
  const range = slider.querySelector('.ba-range');
  const set = () => slider.style.setProperty('--pos', `${range.value}%`);
  range.addEventListener('input', set);
  set();
});
