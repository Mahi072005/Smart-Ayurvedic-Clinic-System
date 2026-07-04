/* ═══════════════════════════════════════════════════
   SHARED JS — Dr. Ela's Clinic
   Include on every page AFTER the body content
═══════════════════════════════════════════════════ */

/* PAGE LOADER */
window.addEventListener('load', function () {
  setTimeout(function () {
    var loader = document.getElementById('pageLoader');
    if (loader) loader.classList.add('done');
  }, 700);
});

/* NAVBAR SCROLL */
var hdr = document.getElementById('siteHeader');
var scrollTopBtn = document.getElementById('scrollTop');
window.addEventListener('scroll', function () {
  if (hdr) hdr.classList.toggle('scrolled', window.scrollY > 60);
  if (scrollTopBtn) scrollTopBtn.classList.toggle('show', window.scrollY > 400);
}, { passive: true });

/* MOBILE NAV */
var ham = document.getElementById('hamburger');
var mob = document.getElementById('mobileNav');

if (ham && mob) {
  ham.addEventListener('click', function () {
    ham.classList.toggle('open');
    mob.classList.toggle('open');
    document.body.style.overflow = mob.classList.contains('open') ? 'hidden' : '';
  });
  var closeNavBtn = document.getElementById('closeNav');
  if (closeNavBtn) closeNavBtn.addEventListener('click', closeMob);
}

function closeMob() {
  if (ham) ham.classList.remove('open');
  if (mob) mob.classList.remove('open');
  document.body.style.overflow = '';
}

/* ACTIVE NAV LINK */
(function () {
  var path = window.location.pathname.split('/').pop() || 'index.html';
  var links = document.querySelectorAll('.nav-links > li > a');
  links.forEach(function (link) {
    var href = link.getAttribute('href');
    if (href && (href === path || href === './' + path)) {
      link.classList.add('active');
    }
  });
})();

/* INTERSECTION OBSERVER — scroll reveals */
var io = new IntersectionObserver(function (entries) {
  entries.forEach(function (e) {
    if (e.isIntersecting) {
      e.target.classList.add('visible');
      io.unobserve(e.target);
    }
  });
}, { threshold: 0.12 });

document.querySelectorAll('.reveal, .reveal-left, .reveal-right, .stagger').forEach(function (el) {
  io.observe(el);
});

/* SCROLL TO TOP */
if (scrollTopBtn) {
  scrollTopBtn.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });
}