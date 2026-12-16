/* ============================================
   CalcSpace — Головний файл скриптів
   ============================================ */

document.addEventListener('DOMContentLoaded', function() {
  initFAQ();
  initSearch();
  initLang();
  initLiveCalc();
});

/* ===== ЖИВИЙ ПЕРЕРАХУНОК =====
   Кожен калькулятор має кнопку .calc-btn з onclick. Викликаємо той самий
   обробник при завантаженні та при зміні полів; alert під час автоматичного
   перерахунку вимикаємо, щоб не заважати введенню. */
function initLiveCalc() {
  document.querySelectorAll('.calc-card').forEach(function(card) {
    var btns = card.querySelectorAll('.calc-btn[onclick]');
    if (btns.length !== 1) return;
    var btn = btns[0];
    function run() {
      var a = window.alert;
      window.alert = function() {};
      try { btn.onclick.call(btn); } catch (e) {} finally { window.alert = a; }
    }
    var t;
    card.addEventListener('input', function(e) {
      if (!e.target.matches('input, select, textarea')) return;
      clearTimeout(t);
      t = setTimeout(run, 350);
    });
    card.addEventListener('change', function(e) {
      if (!e.target.matches('select, input[type="date"], input[type="radio"], input[type="checkbox"]')) return;
      clearTimeout(t);
      run();
    });
    card.addEventListener('keydown', function(e) {
      if (e.key === 'Enter' && e.target.matches('input')) { e.preventDefault(); btn.click(); }
    });
    btn.addEventListener('click', function() {
      var res = document.querySelector('.result-card');
      if (res && window.innerWidth < 900) res.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    run();
  });
}

/* ===== ПЕРЕМИКАЧ МОВИ (тап на мобільних) ===== */
function initLang() {
  var sw = document.querySelector('.lang-switcher');
  var btn = sw && sw.querySelector('.lang-current');
  if (!btn) return;
  btn.addEventListener('click', function(e) {
    e.stopPropagation();
    var open = sw.classList.toggle('open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  document.addEventListener('click', function(e) {
    if (!sw.contains(e.target)) { sw.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); }
  });
}

/* ===== ПОШУК КАЛЬКУЛЯТОРА (головна) ===== */
function initSearch() {
  var box = document.querySelector('.search-box');
  var input = box && box.querySelector('input');
  if (!input) return;
  var links = Array.prototype.slice.call(document.querySelectorAll('.cat-list a.cat-tag, .popular-card'));
  var items = links.map(function(a) {
    var name = (a.querySelector('.popular-name') || a).textContent.trim();
    return { name: name, key: name.toLowerCase(), href: a.getAttribute('href') };
  });
  var list = document.createElement('datalist');
  list.id = 'calcList';
  items.forEach(function(it) {
    var o = document.createElement('option');
    o.value = it.name;
    list.appendChild(o);
  });
  box.appendChild(list);
  input.setAttribute('list', 'calcList');

  function find(q) {
    q = q.trim().toLowerCase();
    if (!q) return null;
    var exact = items.filter(function(it) { return it.key === q; })[0];
    return exact || items.filter(function(it) { return it.key.indexOf(q) !== -1; })[0] || null;
  }
  function go(onlyExact) {
    var it = find(input.value);
    if (it && (!onlyExact || it.key === input.value.trim().toLowerCase())) {
      window.location.href = it.href;
    } else if (!onlyExact) {
      box.classList.add('no-match');
    }
  }
  input.addEventListener('input', function() { box.classList.remove('no-match'); });
  input.addEventListener('change', function() { go(true); });
  input.addEventListener('keydown', function(e) {
    if (e.key === 'Enter') { e.preventDefault(); go(false); }
  });
}

/* ===== БУРГЕР МЕНЮ ===== */
function toggleMenu() {
  const nav = document.getElementById('mainNav');
  const burger = document.getElementById('burger');
  if (nav) nav.classList.toggle('open');
  if (burger) {
    burger.classList.toggle('open');
    burger.setAttribute('aria-expanded', burger.classList.contains('open') ? 'true' : 'false');
  }
}

document.addEventListener('click', function(e) {
  const nav = document.getElementById('mainNav');
  const burger = document.getElementById('burger');
  if (!nav || !burger) return;
  if (!nav.contains(e.target) && !burger.contains(e.target)) {
    nav.classList.remove('open');
    burger.classList.remove('open');
    burger.setAttribute('aria-expanded', 'false');
  }
});

/* ===== FAQ АКОРДЕОН ===== */
function initFAQ() {
  document.querySelectorAll('.faq-question').forEach(function(question) {
    question.setAttribute('role', 'button');
    question.setAttribute('tabindex', '0');
    question.setAttribute('aria-expanded', 'false');
    function toggle() {
      const item = question.parentElement;
      const isOpen = item.classList.contains('open');
      document.querySelectorAll('.faq-item').forEach(function(i) {
        i.classList.remove('open');
        var q = i.querySelector('.faq-question');
        if (q) q.setAttribute('aria-expanded', 'false');
      });
      if (!isOpen) { item.classList.add('open'); question.setAttribute('aria-expanded', 'true'); }
    }
    question.addEventListener('click', toggle);
    question.addEventListener('keydown', function(e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); }
    });
  });
}

/* ===== ФОРМАТУВАННЯ ЧИСЕЛ ===== */
function formatNumber(num) {
  if (isNaN(num)) return '0';
  return Math.round(num).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
}

function parseNumber(str) {
  return parseFloat(String(str).replace(/\s/g, '').replace(',', '.')) || 0;
}

function formatCurrency(num, currency) {
  currency = currency || 'UAH';
  const symbols = { UAH: '₴', USD: '$', EUR: '€' };
  return (symbols[currency] || '') + ' ' + formatNumber(num);
}

function animateValue(element, start, end, duration) {
  const startTime = performance.now();
  function update(currentTime) {
    const elapsed = currentTime - startTime;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    element.textContent = formatNumber(start + (end - start) * eased);
    if (progress < 1) requestAnimationFrame(update);
  }
  requestAnimationFrame(update);
}