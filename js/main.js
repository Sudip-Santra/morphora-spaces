const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// ---------- Hero entrance ----------
document.querySelectorAll('.hero .reveal').forEach((el, i) => el.style.setProperty('--d', i));
window.addEventListener('load', () => document.body.classList.add('is-loaded'));

// ---------- Mobile menu ----------
const toggle = document.querySelector('.menu-toggle');
const menu = document.getElementById('mobile-menu');

function setMenu(open) {
  toggle.setAttribute('aria-expanded', String(open));
  toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  menu.hidden = !open;
}
toggle.addEventListener('click', () => setMenu(menu.hidden));
menu.querySelectorAll('a').forEach(a => a.addEventListener('click', () => setMenu(false)));
document.addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });
window.addEventListener('resize', () => { if (window.innerWidth > 900) setMenu(false); });

// ---------- Active nav link follows scroll ----------
const navLinks = [...document.querySelectorAll('.nav-links a')];
const spyTargets = navLinks
  .map(a => document.querySelector(a.getAttribute('href')))
  .filter(Boolean);

const spy = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (!entry.isIntersecting) return;
    const id = '#' + entry.target.id;
    navLinks.forEach(a => a.classList.toggle('active', a.getAttribute('href') === id));
  });
}, { rootMargin: '-45% 0px -50% 0px' });
spyTargets.forEach(t => spy.observe(t));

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

// Drag-to-scroll with the mouse
let drag = null;
track.addEventListener('pointerdown', e => {
  if (e.pointerType !== 'mouse') return;
  drag = { x: e.clientX, left: track.scrollLeft, moved: false };
  track.style.scrollSnapType = 'none';
  track.style.scrollBehavior = 'auto';
});
window.addEventListener('pointermove', e => {
  if (!drag) return;
  const dx = e.clientX - drag.x;
  if (Math.abs(dx) > 4) drag.moved = true;
  track.scrollLeft = drag.left - dx;
});
window.addEventListener('pointerup', () => {
  if (!drag) return;
  track.style.scrollSnapType = '';
  track.style.scrollBehavior = '';
  drag = null;
});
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

// ---------- Newsletter ----------
const form = document.querySelector('.newsletter');
form.addEventListener('submit', e => {
  e.preventDefault();
  const input = form.querySelector('input');
  const msg = form.querySelector('.newsletter-msg');
  if (!input.checkValidity()) {
    msg.textContent = 'Please enter a valid email address.';
    input.focus();
    return;
  }
  msg.textContent = 'Thanks — you’re on the list!';
  form.reset();
});

// ---------- Footer year ----------
document.getElementById('year').textContent = new Date().getFullYear();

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
