/* Malaysia Pool Care homepage prototype behaviour */
(function () {
  'use strict';

  // [TBC: number]. Main WhatsApp number, digits only with country code (e.g. 60XXXXXXXXX).
  // Left empty on purpose: the brief says never invent it. While empty, links open
  // WhatsApp with the message prefilled but no recipient.
  var WHATSAPP_NUMBER = '';

  // Brief section 6, as written.
  var MESSAGES = {
    homeowner: "Hi, I need help with my pool. Problem: ___. Pool size: ___. Location: ___. I'll attach a photo.",
    contractor: "Hi, I'd like a quote. Company: ___. Products and quantities: ___. Delivery location: ___. Needed by: ___."
  };

  function waUrl(kind) {
    var text = encodeURIComponent(MESSAGES[kind] || MESSAGES.homeowner);
    return 'https://wa.me/' + WHATSAPP_NUMBER + '?text=' + text;
  }

  document.querySelectorAll('[data-wa]').forEach(function (a) {
    a.href = waUrl(a.getAttribute('data-wa'));
    a.target = '_blank';
    a.rel = 'noopener';
  });

  // Toast
  var toastEl = document.querySelector('[data-toast]');
  var toastTimer;
  function toast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add('is-visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('is-visible'); }, 3200);
  }

  // Links whose destination is not confirmed yet
  document.querySelectorAll('[data-tbc-link]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      toast('Destination not confirmed yet (TBC).');
    });
  });

  // Mobile menu
  var navToggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  navToggle.addEventListener('click', function () {
    var open = navToggle.getAttribute('aria-expanded') === 'true';
    navToggle.setAttribute('aria-expanded', String(!open));
    nav.classList.toggle('is-open', !open);
  });
  nav.addEventListener('click', function (e) {
    if (e.target.closest('a[href^="#"]') && !e.target.closest('[data-tbc-link]')) {
      navToggle.setAttribute('aria-expanded', 'false');
      nav.classList.remove('is-open');
    }
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && nav.classList.contains('is-open')) {
      navToggle.setAttribute('aria-expanded', 'false');
      nav.classList.remove('is-open');
      navToggle.focus();
    }
  });

  // Move focus to in-page section targets so keyboard users land there
  document.querySelectorAll('a[href^="#"]:not([href="#"])').forEach(function (a) {
    a.addEventListener('click', function () {
      var target = document.querySelector(a.getAttribute('href'));
      if (target) { setTimeout(function () { target.focus({ preventScroll: true }); }, 0); }
    });
  });

  // Add to cart: prototype only. The real build uses WooCommerce AJAX add-to-cart.
  // The count is kept in localStorage so it carries across prototype pages.
  var KEY = 'mpc-demo-cart';
  var count = parseInt(localStorage.getItem(KEY) || '0', 10) || 0;
  var countEl = document.querySelector('[data-cart-count]');
  var cartLink = document.querySelector('[data-cart-link]');
  function renderCount(bump) {
    countEl.textContent = count;
    cartLink.setAttribute('aria-label', 'Cart, ' + count + (count === 1 ? ' item' : ' items'));
    if (bump) { countEl.classList.remove('bump'); void countEl.offsetWidth; countEl.classList.add('bump'); }
  }
  renderCount(false);
  document.querySelectorAll('[data-add-to-cart]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var n = 1;
      var qtyInput = btn.hasAttribute('data-pdp-add') || btn.closest('.buy-bar') ? document.getElementById('pdp-qty') : null;
      if (qtyInput) n = Math.max(1, parseInt(qtyInput.value, 10) || 1);
      count += n;
      localStorage.setItem(KEY, String(count));
      renderCount(true);
      toast((n > 1 ? n + ' items' : 'Item') + ' added to cart (demo only).');
    });
  });

  // Sticky WhatsApp: hide while any cart control sits in the bottom band of the screen,
  // and while the hero or closing banner (which have their own WhatsApp links) are there
  var sticky = document.querySelector('.wa-sticky');
  if ('IntersectionObserver' in window && sticky) {
    var covering = new Set();
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) covering.add(en.target); else covering.delete(en.target);
      });
      sticky.classList.toggle('is-hidden', covering.size > 0);
    }, { rootMargin: '-' + Math.max(0, window.innerHeight - 96) + 'px 0px 0px 0px' });
    document.querySelectorAll('.btn-cart, .closing, .footer, .hero, .filters-open').forEach(function (el) { io.observe(el); });
  }


  // ---------------------------------------------------------------- inner pages
  function money(n) { return 'RM' + n.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }

  // Quantity steppers
  document.querySelectorAll('[data-qty]').forEach(function (q) {
    var input = q.querySelector('input');
    q.querySelectorAll('[data-qty-step]').forEach(function (b) {
      b.addEventListener('click', function () {
        var v = (parseInt(input.value, 10) || 1) + parseInt(b.getAttribute('data-qty-step'), 10);
        input.value = Math.min(99, Math.max(1, v));
        input.dispatchEvent(new Event('change', { bubbles: true }));
      });
    });
    input.addEventListener('change', function () {
      var v = parseInt(input.value, 10);
      if (!v || v < 1) input.value = 1;
      if (v > 99) input.value = 99;
    });
  });

  // Cart page: line totals, subtotal, remove
  var cartList = document.querySelector('[data-cart-list]');
  if (cartList) {
    var recalc = function () {
      var sub = 0, items = 0;
      cartList.querySelectorAll('[data-cart-item]').forEach(function (row) {
        var q = parseInt(row.querySelector('.qty__input').value, 10) || 1;
        var line = parseFloat(row.getAttribute('data-unit')) * q;
        row.querySelector('[data-line-total]').textContent = money(line);
        sub += line; items += q;
      });
      document.querySelector('[data-subtotal]').textContent = money(sub);
      document.querySelector('[data-total]').textContent = money(sub);
      count = items; localStorage.setItem(KEY, String(count)); renderCount(false);
      var empty = items === 0;
      document.querySelector('[data-cart-empty]').hidden = !empty;
      cartList.hidden = empty;
    };
    cartList.addEventListener('change', recalc);
    cartList.querySelectorAll('[data-remove]').forEach(function (b) {
      b.addEventListener('click', function () {
        b.closest('[data-cart-item]').remove();
        recalc();
        toast('Item removed.');
      });
    });
    recalc();
  }

  // Product gallery
  var galleryMain = document.querySelector('[data-gallery-main]');
  document.querySelectorAll('.pdp__thumb').forEach(function (t) {
    t.addEventListener('click', function () {
      galleryMain.src = t.getAttribute('data-src');
      galleryMain.alt = t.getAttribute('data-alt');
      document.querySelectorAll('.pdp__thumb').forEach(function (o) {
        o.classList.toggle('is-active', o === t);
        o.setAttribute('aria-pressed', String(o === t));
      });
    });
  });

  // Pack size changes the price (dummy prices)
  document.querySelectorAll('input[name="pack"]').forEach(function (r) {
    r.addEventListener('change', function () {
      var price = r.getAttribute('data-price');
      var was = r.getAttribute('data-was');
      var priceEl = document.querySelector('[data-price]');
      var wasEl = document.querySelector('[data-was]');
      var barPrice = document.querySelector('[data-buy-bar-price]');
      priceEl.textContent = price || 'Request a quote';
      wasEl.parentNode.hidden = !was;
      wasEl.textContent = was;
      if (barPrice) barPrice.textContent = price || 'Request a quote';
      document.querySelectorAll('[data-add-to-cart]').forEach(function (b) {
        b.disabled = !price;
        b.textContent = price ? 'Add to cart' : 'Ask for a quote below';
      });
    });
  });

  // Tabs (ARIA tabs pattern, arrow keys move between tabs)
  document.querySelectorAll('[data-tabs]').forEach(function (wrap) {
    var tabs = Array.prototype.slice.call(wrap.querySelectorAll('[role="tab"]'));
    function select(tab) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', String(on));
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
      });
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(t); });
      t.addEventListener('keydown', function (e) {
        var j = null;
        if (e.key === 'ArrowRight') j = (i + 1) % tabs.length;
        if (e.key === 'ArrowLeft') j = (i - 1 + tabs.length) % tabs.length;
        if (e.key === 'Home') j = 0;
        if (e.key === 'End') j = tabs.length - 1;
        if (j !== null) { e.preventDefault(); tabs[j].focus(); select(tabs[j]); }
      });
    });
  });

  // Sticky buy bar on phones: shows once the main Add to cart button scrolls away
  var buyBar = document.querySelector('[data-buy-bar]');
  var mainAdd = document.querySelector('[data-pdp-add]');
  if (buyBar && mainAdd && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      var en = entries[0];
      var show = !en.isIntersecting && en.boundingClientRect.top < 0;
      buyBar.classList.toggle('is-visible', show);
      buyBar.setAttribute('aria-hidden', String(!show));
      buyBar.querySelectorAll('a, button').forEach(function (el) { el.tabIndex = show ? 0 : -1; });
    }).observe(mainAdd);
  }

  // Shop filters drawer (mobile and tablet)
  var filters = document.querySelector('[data-filters]');
  if (filters) {
    var openBtn = document.querySelector('[data-filters-open]');
    var backdrop = document.querySelector('.filters-backdrop');
    var setFilters = function (open) {
      filters.classList.toggle('is-open', open);
      backdrop.hidden = !open;
      openBtn.setAttribute('aria-expanded', String(open));
      document.body.style.overflow = open ? 'hidden' : '';
      if (open) filters.querySelector('.filters__close').focus(); else openBtn.focus();
    };
    openBtn.addEventListener('click', function () { setFilters(true); });
    document.querySelectorAll('[data-filters-close]').forEach(function (b) {
      b.addEventListener('click', function () { if (filters.classList.contains('is-open')) setFilters(false); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && filters.classList.contains('is-open')) setFilters(false);
    });
    filters.addEventListener('change', function () { toast('Filters are a demo. WooCommerce will filter live.'); });
    document.querySelector('[data-filters-clear]').addEventListener('click', function () {
      filters.querySelectorAll('input').forEach(function (i) { if (i.type === 'checkbox') i.checked = false; else i.value = ''; });
    });
  }
  var sortSel = document.querySelector('[data-sort]');
  if (sortSel) sortSel.addEventListener('change', function () { toast('Sorting is a demo.'); });

  // Search page: show the searched term
  var termEl = document.querySelector('[data-search-term]');
  if (termEl) {
    var s = new URLSearchParams(location.search).get('s');
    if (s) { termEl.textContent = s; document.getElementById('search-input').value = s; }
  }

  // Guide topic filter
  document.querySelectorAll('[data-cat-filter]').forEach(function (b, _, all) {
    b.addEventListener('click', function () {
      var cat = b.getAttribute('data-cat-filter');
      all.forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); o.classList.toggle('is-active', o === b); });
      document.querySelectorAll('[data-post-grid] .post-card').forEach(function (card) {
        card.hidden = cat !== 'All' && card.getAttribute('data-cat') !== cat;
      });
    });
  });

  // Checkout: delivery method changes total and hides the address for store collection
  var ships = document.querySelectorAll('[data-ship]');
  if (ships.length) {
    var updateShip = function () {
      var r = document.querySelector('[data-ship]:checked');
      var cost = parseFloat(r.value);
      document.querySelector('[data-ship-cost]').textContent = cost ? money(cost) : 'Free';
      document.querySelector('[data-co-total]').textContent = money(175 + cost);
      var addr = document.querySelector('[data-address]');
      addr.hidden = !cost;
      addr.querySelectorAll('input[required], select[required], input[data-req]').forEach(function (i) {
        if (!cost) { i.removeAttribute('required'); i.setAttribute('data-req', ''); }
        else if (i.hasAttribute('data-req')) { i.setAttribute('required', ''); }
      });
    };
    ships.forEach(function (r) { r.addEventListener('change', updateShip); });
  }
  var checkout = document.querySelector('[data-checkout]');
  if (checkout) checkout.addEventListener('submit', function () { localStorage.setItem(KEY, '0'); });

  // Demo forms: validate, then confirm without sending anything
  document.querySelectorAll('[data-demo-form]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!f.reportValidity()) return;
      f.reset();
      toast('Sent (demo only). Nothing was submitted.');
    });
  });

  // Track order: reveal the sample result
  var track = document.querySelector('[data-track-form]');
  if (track) {
    track.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!track.reportValidity()) return;
      var res = document.querySelector('[data-track-result]');
      res.hidden = false;
      res.focus();
    });
  }


  // ---------------------------------------------------------------- reveal on scroll
  // Keep REVEAL in step with the selector list in styles.css.
  var REVEAL = '.hero__copy > *, .hero__media, .page-hero__inner > *, .shop-head > *, .cart-head > *, .trade-hero__inner > div > *, .trust__list li, .route-card, .section__title, .problem-card, .product-card, .review-card, .post-card, .post-feature, .guides-bar, .feature, .steps > li, .contact-card, .problem-block, .faq details, .help-band, .closing__inner, .ticks li, .form-card, .genuine, .split__media, .split .prose > p, .brand-row li, .store__info, .map-placeholder, .quote-layout > div > p, .contact-list li, .contractors__lead, .contractors .btn-row, .pdp__gallery, .pdp__info, .tabs, .article-head, .article-figure, .article-body, .toc, .stat, .table-wrap, .account-nav, .account-main__title, .cart-item, .summary, .checkout-login, .info-grid > *, .notice--wide, .shop-toolbar, .pagination, .search-guides, .legal-body, .confirm > *, .footer__grid > *';
  window.__revealReady = true;
  var root = document.documentElement;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || !('IntersectionObserver' in window)) {
    root.classList.remove('js-reveal');
  } else {
    var revealIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add('is-revealed');
        revealIO.unobserve(en.target);
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.06 });
    document.querySelectorAll(REVEAL).forEach(function (el) {
      // Stagger siblings that reveal together (cards in a row, hero lines)
      var i = 0, sib = el;
      while ((sib = sib.previousElementSibling)) { if (sib.matches(REVEAL)) i++; }
      el.style.setProperty('--reveal-delay', (i % 5) * 80 + 'ms');
      revealIO.observe(el);
    });
  }

})();
