#!/usr/bin/env python3
"""Generate the inner pages of the Malaysia Pool Care prototype.

Shared header, footer and product cards live here so every page stays in step.
index.html (the homepage) is hand-written and is not touched by this script.

Run:  python3 tools/build_pages.py
All copy on these pages is dummy text unless it comes from homepage-brief.md.
"""
import hashlib
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs"

# ---------------------------------------------------------------- dummy copy
L_SHORT = "Lorem ipsum dolor sit amet, consectetur adipiscing elit."
L_MED = ("Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod "
         "tempor incididunt ut labore et dolore magna aliqua.")
L_LONG = ("Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor "
          "incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud "
          "exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.")
L_LONG2 = ("Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu "
           "fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa "
           "qui officia deserunt mollit anim id est laborum.")

# ---------------------------------------------------------------- icons
def icon(name, cls=""):
    paths = {
        "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
        "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>',
        "cart": '<path d="M3 4h2l2.4 11h11l2-8H6.2"/><circle cx="9" cy="19.5" r="1.5"/><circle cx="17" cy="19.5" r="1.5"/>',
        "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
        "close": '<path d="M6 6l12 12M18 6 6 18"/>',
        "shield": '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
        "pin": '<path d="M12 21s7-6 7-12a7 7 0 0 0-14 0c0 6 7 12 7 12z"/><circle cx="12" cy="9" r="2.5"/>',
        "box": '<path d="M20 7 12 3 4 7v10l8 4 8-4z"/><path d="m4 7 8 4 8-4M12 11v10"/>',
        "truck": '<path d="M3 6h11v10H3zM14 9h4l3 3v4h-7"/><circle cx="7" cy="18" r="1.8"/><circle cx="17" cy="18" r="1.8"/>',
        "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
        "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "chat": '<path d="M4 20l1.2-3.6A8 8 0 1 1 8 19z"/>',
        "filter": '<path d="M4 6h16M7 12h10M10 18h4"/>',
        "chev": '<path d="m9 6 6 6-6 6"/>',
        "chev-left": '<path d="m15 6-6 6 6 6"/>',
        "trash": '<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>',
        "alert": '<path d="M12 3 2 20h20z"/><path d="M12 10v4M12 17h.01"/>',
        "check": '<path d="m5 12 5 5 9-10"/>',
        "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
        "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
        "store": '<path d="M4 10v10h16V10M3 10l2-6h14l2 6zM9 20v-6h6v6"/>',
        "doc": '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h7"/>',
        "wrench": '<path d="M14.5 6.5a4 4 0 0 0 5 5L12 19a2.1 2.1 0 0 1-3-3z"/><path d="M14.5 6.5 17 4l3 3-2.5 2.5"/>',
        "drop": '<path d="M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11z"/>',
    }
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 24 24" aria-hidden="true">{paths[name]}</svg>'

# Official WhatsApp glyph (Simple Icons, CC0)
WA_ICON = '<svg class="wa-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>'

# ---------------------------------------------------------------- products (dummy data)
# The real build renders these from WooCommerce. Prices, stock and pack sizes are dummy.
PRODUCTS = [
    dict(id="tcca5", name="MY-CHLOR TCCA 90G 5KG", brand="MY-CHLOR", img="tcca-5kg.jpg", w=479, h=480, price="100.00", was="150.00", stock="in", cat="Chemicals", pack="5KG"),
    dict(id="kit", name="MPCare 2in1 Test Kit", brand="MPCare", img="test-kit.jpg", w=480, h=434, price="30.00", was="75.00", stock="in", cat="Testing", pack="1 kit"),
    dict(id="clar1", name="MY-CHLOR Pool Clarifier 1KG", brand="MY-CHLOR", img="clarifier-1kg.jpg", w=480, h=480, price="15.00", was="22.00", stock="in", cat="Chemicals", pack="1KG"),
    dict(id="ph1", name="MY-CHLOR pH UP 1KG", brand="MY-CHLOR", img="ph-up-1kg.jpg", w=480, h=480, price="10.00", was="15.00", stock="in", cat="Chemicals", pack="1KG"),
    dict(id="alg", name="MY-CHLOR Algaecide 1L", brand="MY-CHLOR", img="algaecide.jpg", w=480, h=480, price="28.00", was="", stock="low", cat="Chemicals", pack="1L"),
    dict(id="clar5", name="MY-CHLOR Pool Clarifier 5KG", brand="MY-CHLOR", img="clarifier-5kg.jpg", w=480, h=480, price="62.00", was="", stock="in", cat="Chemicals", pack="5KG"),
    dict(id="brush", name="Pool Wall Brush 18 inch", brand="MPCare", img="wall-brush.jpg", w=480, h=445, price="45.00", was="", stock="in", cat="Cleaning", pack="1 piece"),
    dict(id="putty", name="Emerkit Pool Putty Epoxy AB Set", brand="Emerkit", img="putty.jpg", w=480, h=428, price="", was="", stock="quote", cat="Repair", pack="1 set"),
    dict(id="pump", name="Waterco Pool Pump 1HP", brand="Waterco", img="pump.jpg", w=480, h=320, price="1,250.00", was="", stock="low", cat="Equipment", pack="1 unit"),
    dict(id="drum", name="MY-CHLOR TCCA 90G 50KG Drum", brand="MY-CHLOR", img="hero.jpg", w=800, h=800, price="", was="", stock="quote", cat="Drums and bulk", pack="50KG"),
    dict(id="ph5", name="MY-CHLOR pH UP 5KG", brand="MY-CHLOR", img="ph-up-1kg.jpg", w=480, h=480, price="42.00", was="48.00", stock="out", cat="Chemicals", pack="5KG"),
    dict(id="alg5", name="MY-CHLOR Algaecide 5L", brand="MY-CHLOR", img="algaecide.jpg", w=480, h=480, price="110.00", was="", stock="in", cat="Chemicals", pack="5L"),
]
P = {p["id"]: p for p in PRODUCTS}

STOCK_LABEL = {"in": "In stock", "low": "Low stock", "out": "Out of stock", "quote": "Price on request"}


def price_html(p):
    if not p["price"]:
        return '<p class="product-card__price"><span class="price-quote">Request a quote</span></p>'
    was = f' <del><span class="visually-hidden">Was </span>RM{p["was"]}</del>' if p["was"] else ""
    return f'<p class="product-card__price"><span class="price-now">RM{p["price"]}</span>{was}</p>'


def product_card(p):
    badge = '<span class="badge badge--sale">Sale</span>' if p["was"] and p["stock"] != "out" else ""
    if p["stock"] == "quote":
        btn = '<a class="btn btn--secondary btn--block" href="#" data-wa="contractor">Request a quote</a>'
    elif p["stock"] == "out":
        btn = '<button type="button" class="btn btn--block btn--disabled" disabled>Out of stock</button>'
    else:
        btn = '<button type="button" class="btn btn--primary btn--block btn-cart" data-add-to-cart>Add to cart</button>'
    return f'''<li class="product-card" data-cat="{p["cat"]}">
            <a class="product-card__img" href="product.html" tabindex="-1" aria-hidden="true">{badge}<img src="assets/{p["img"]}" width="{p["w"]}" height="{p["h"]}" alt="" loading="lazy"></a>
            <p class="product-card__brand">{p["brand"]}</p>
            <h3 class="product-card__name"><a href="product.html">{p["name"]}</a></h3>
            <p class="product-card__meta">Pack size: {p["pack"]}</p>
            {price_html(p)}
            <p class="product-card__stock product-card__stock--{p["stock"]}">{STOCK_LABEL[p["stock"]]}</p>
            {btn}
          </li>'''


def product_grid(ids, cls="product-grid"):
    return f'<ul class="{cls}">\n          ' + "\n          ".join(product_card(P[i]) for i in ids) + "\n        </ul>"

# ---------------------------------------------------------------- layout
NAV = [
    ("Shop", "shop.html", "shop"),
    ("Fix a Problem", "fix-a-problem.html", "fix"),
    ("Contractors", "contractors.html", "contractors"),
    ("Pool Guides", "guides.html", "guides"),
    ("About", "about.html", "about"),
    ("Contact", "contact.html", "contact"),
]


def header(active):
    items = []
    for label, href, key in NAV:
        cur = ' aria-current="page"' if key == active else ""
        items.append(f'<li><a href="{href}"{cur}>{label}</a></li>')
    nav = "\n          ".join(items)
    return f'''  <div class="topbar">
    <ul class="container topbar__list">
      <li>Genuine pool supplies</li>
      <li>Delivery across Malaysia</li>
      <li><a href="#" data-wa="homeowner">WhatsApp <span data-dummy>012-345 6789</span></a></li>
    </ul>
  </div>

  <header class="header">
    <div class="container header__inner">
      <a class="brand" href="index.html">
        <img src="assets/logo.jpg" width="640" height="163" alt="Malaysia Pool Care home">
      </a>

      <nav id="site-nav" class="nav" aria-label="Main">
        <ul class="nav__list">
          {nav}
        </ul>
      </nav>

      <div class="header__actions">
        <form class="search" role="search" action="search.html" method="get">
          <label class="visually-hidden" for="search-input">Search products</label>
          <input id="search-input" type="search" name="s" placeholder="Search products">
          <button type="submit" class="icon-btn" aria-label="Search">
            {icon("search")}
          </button>
        </form>
        <a class="icon-btn" href="account.html" aria-label="My account">
          {icon("user")}
        </a>
        <a class="icon-btn cart-link" href="cart.html" aria-label="Cart, 0 items" data-cart-link>
          {icon("cart")}
          <span class="cart-count" data-cart-count>0</span>
        </a>
        <button type="button" class="icon-btn nav-toggle" aria-expanded="false" aria-controls="site-nav" aria-label="Menu">
          {icon("menu", "nav-toggle__open")}
          {icon("close", "nav-toggle__close")}
        </button>
      </div>
    </div>
  </header>
'''


FOOTER = f'''  <footer class="footer">
    <div class="container footer__grid">
      <div>
        <img class="footer__logo" src="assets/logo.jpg" width="640" height="163" alt="" loading="lazy">
        <p class="footer__name">Malaysia Pool Care</p>
        <address>LOT 420, Jalan Perusahaan 2, Bandar Baru Sungai Buloh, 47000 Sungai Buloh, Selangor, Malaysia</address>
      </div>
      <div>
        <p class="footer__heading">Contact</p>
        <dl class="footer__contact">
          <div><dt>Phone</dt><dd><a href="tel:+60361413135">+603-6141 3135</a></dd></div>
          <div><dt>Email</dt><dd><a href="mailto:malaysiapoolcare@gmail.com">malaysiapoolcare@gmail.com</a></dd></div>
          <div><dt>Hours</dt><dd>Monday to Friday, 9am to 6pm; Saturday, 9am to 2pm</dd></div>
        </dl>
      </div>
      <nav aria-labelledby="footer-links-title">
        <p class="footer__heading" id="footer-links-title">Useful links</p>
        <ul class="footer__links">
          <li><a href="about.html">About</a></li>
          <li><a href="contact.html">Contact</a></li>
          <li><a href="how-to-order.html">How to Order</a></li>
          <li><a href="track-order.html">Track Order</a></li>
          <li><a href="refunds-returns.html">Refunds and Returns</a></li>
          <li><a href="privacy-policy.html">Privacy Policy</a></li>
          <li><a href="terms-conditions.html">Terms and Conditions</a></li>
        </ul>
      </nav>
      <div>
        <p class="footer__heading">Follow us</p>
        <ul class="footer__links">
          <li><a href="https://www.facebook.com/malaysiapoolcaresupply">Facebook</a></li>
          <li><a href="https://www.instagram.com/malaysiapoolcare/">Instagram</a></li>
          <li><a href="https://www.youtube.com/channel/UCGqrDUO2BXIoHy5loSGFK0A">YouTube</a></li>
        </ul>
      </div>
    </div>
  </footer>
'''

WA_STICKY = f'''  <a class="wa-sticky" href="#" data-wa="homeowner" aria-label="WhatsApp us">
    {WA_ICON}
    <span>WhatsApp</span>
  </a>
'''


def page(slug, title, desc, active, body, sticky_wa=True, extra_end=""):
    return f'''<!DOCTYPE html>
<html lang="en-MY">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | Malaysia Pool Care</title>
  <meta name="description" content="{desc}">
  <!-- Prototype only: keep out of search results -->
  <meta name="robots" content="noindex, nofollow">
  <script>document.documentElement.classList.add('js-reveal');setTimeout(function(){{if(!window.__revealReady)document.documentElement.classList.remove('js-reveal')}},2500)</script>
  <link rel="stylesheet" href="styles.css">
</head>
<body class="page-{slug}">
  <!-- Generated by tools/build_pages.py. Edit the script, not this file. All body copy is dummy text. -->
  <a class="skip-link" href="#main">Skip to content</a>

{header(active)}
  <main id="main">
{body}
  </main>

{FOOTER}
{WA_STICKY if sticky_wa else ""}{extra_end}
  <div class="toast" role="status" aria-live="polite" data-toast></div>

  <script src="app.js"></script>
</body>
</html>
'''


def crumbs(items):
    """items: list of (label, href or None)."""
    out = []
    for label, href in items:
        if href:
            out.append(f'<li><a href="{href}">{label}</a></li>')
        else:
            out.append(f'<li aria-current="page">{label}</li>')
    return f'''    <nav class="container breadcrumbs" aria-label="Breadcrumb">
      <ol>{"".join(out)}</ol>
    </nav>'''


def page_hero(title, lead, crumb_items, extra=""):
    return f'''    <section class="page-hero">
{crumbs(crumb_items)}
      <div class="container page-hero__inner">
        <h1>{title}</h1>
        <p class="page-hero__lead">{lead}</p>
        {extra}
      </div>
    </section>'''


def help_band(title="Not sure which product you need?", text="WhatsApp us a photo of your pool and we'll point you to the right product."):
    return f'''    <section class="section section--tight">
      <div class="container">
        <div class="help-band">
          <div>
            <h2>{title}</h2>
            <p>{text}</p>
          </div>
          <div class="btn-row">
            <a class="btn btn--primary" href="#" data-wa="homeowner">WhatsApp us</a>
            <a class="btn btn--secondary" href="contact.html">Contact us</a>
          </div>
        </div>
      </div>
    </section>'''


def qty(label_id, value=1):
    return f'''<div class="qty" data-qty>
              <button type="button" class="qty__btn" data-qty-step="-1" aria-label="Decrease quantity">&minus;</button>
              <input id="{label_id}" class="qty__input" type="number" inputmode="numeric" min="1" max="99" value="{value}">
              <button type="button" class="qty__btn" data-qty-step="1" aria-label="Increase quantity">+</button>
            </div>'''


def faq(items):
    return "\n".join(f'''          <details>
            <summary>{q}</summary>
            <p>{a}</p>
          </details>''' for q, a in items)

# ================================================================= PAGES

CUR = ' aria-current="page"'


def shop_page(search=False):
    cats = [("All products", 48, True), ("Chemicals", 18, False), ("Testing", 5, False), ("Cleaning", 9, False),
            ("Equipment", 8, False), ("Repair", 3, False), ("Drums and bulk", 5, False)]
    chips = "".join(
        f'<li><a class="chip{" is-active" if a else ""}" href="shop.html"{CUR if a else ""}>{c}</a></li>'
        for c, n, a in cats)
    cat_checks = "".join(
        f'<li><label class="check"><input type="checkbox" data-filter> <span>{c}</span> <span class="check__count">{n}</span></label></li>'
        for c, n, a in cats[1:])
    brands = [("MY-CHLOR", 21), ("MPCare", 8), ("Waterco", 6), ("Pentair", 4), ("Hayward", 4), ("Emerkit", 2)]
    brand_checks = "".join(
        f'<li><label class="check"><input type="checkbox" data-filter> <span>{b}</span> <span class="check__count">{n}</span></label></li>'
        for b, n in brands)
    packs = "".join(f'<li><label class="chip chip--check"><input type="checkbox" data-filter> <span>{s}</span></label></li>'
                    for s in ["1KG", "5KG", "10KG", "40KG", "50KG", "1L", "5L"])

    if search:
        head = f'''{crumbs([("Home", "index.html"), ("Search results", None)])}
    <section class="container shop-head">
      <h1>Search results for &ldquo;<span data-search-term>chlorine</span>&rdquo;</h1>
      <p class="shop-head__lead">8 products and 3 guides match your search.</p>
    </section>'''
    else:
        head = f'''{crumbs([("Home", "index.html"), ("Shop", None)])}
    <section class="container shop-head">
      <h1>Shop pool supplies</h1>
      <p class="shop-head__lead">{L_MED}</p>
      <ul class="chips" aria-label="Categories">{chips}</ul>
    </section>'''

    ids = ["tcca5", "kit", "clar1", "ph1", "alg", "clar5", "brush", "putty", "pump", "drum", "ph5", "alg5"]
    if search:
        ids = ["tcca5", "drum", "kit", "clar1", "ph1", "alg", "clar5", "alg5"]

    guide_results = ""
    if search:
        guide_results = f'''
        <section class="search-guides" aria-labelledby="sg-title">
          <h2 id="sg-title" class="subhead">Guides</h2>
          <ul class="link-list">
            <li><a href="guide.html"><span class="link-list__cat">Chemicals</span>How to choose the right chlorine for your pool</a></li>
            <li><a href="guide.html"><span class="link-list__cat">Safety</span>Storing pool chemicals safely at home</a></li>
            <li><a href="guide.html"><span class="link-list__cat">Water care</span>Why your chlorine stops working</a></li>
          </ul>
        </section>'''

    count_txt = "Showing 1&ndash;8 of 8 products" if search else "Showing 1&ndash;12 of 48 products"
    pagination = "" if search else f'''
        <nav class="pagination" aria-label="Pagination">
          <a class="pagination__link pagination__link--arrow is-disabled" aria-disabled="true">{icon("chev-left")}<span class="visually-hidden">Previous page</span></a>
          <a class="pagination__link is-current" aria-current="page" href="shop.html">1</a>
          <a class="pagination__link" href="shop.html">2</a>
          <a class="pagination__link" href="shop.html">3</a>
          <span class="pagination__gap">&hellip;</span>
          <a class="pagination__link" href="shop.html">4</a>
          <a class="pagination__link pagination__link--arrow" href="shop.html">{icon("chev")}<span class="visually-hidden">Next page</span></a>
        </nav>'''

    body = f'''{head}

    <div class="container shop-layout">
      <aside class="filters" id="filters" aria-labelledby="filters-title" data-filters>
        <div class="filters__head">
          <h2 id="filters-title" class="filters__title">Filter</h2>
          <button type="button" class="icon-btn filters__close" data-filters-close aria-label="Close filters">{icon("close")}</button>
        </div>
        <div class="filters__body">
          <details class="filter-group" open>
            <summary>Category</summary>
            <ul class="check-list">{cat_checks}</ul>
          </details>
          <details class="filter-group" open>
            <summary>Brand</summary>
            <ul class="check-list">{brand_checks}</ul>
          </details>
          <details class="filter-group" open>
            <summary>Price (RM)</summary>
            <div class="price-range">
              <label><span class="visually-hidden">Minimum price</span><input type="number" inputmode="numeric" placeholder="Min" min="0"></label>
              <span aria-hidden="true">&ndash;</span>
              <label><span class="visually-hidden">Maximum price</span><input type="number" inputmode="numeric" placeholder="Max" min="0"></label>
            </div>
          </details>
          <details class="filter-group" open>
            <summary>Pack size</summary>
            <ul class="chips chips--wrap">{packs}</ul>
          </details>
          <details class="filter-group" open>
            <summary>Availability</summary>
            <ul class="check-list">
              <li><label class="check"><input type="checkbox" data-filter> <span>In stock only</span></label></li>
              <li><label class="check"><input type="checkbox" data-filter> <span>On sale</span></label></li>
            </ul>
          </details>
        </div>
        <div class="filters__foot">
          <button type="button" class="btn btn--secondary" data-filters-clear>Clear all</button>
          <button type="button" class="btn btn--primary" data-filters-close>Show results</button>
        </div>
      </aside>
      <div class="filters-backdrop" data-filters-close hidden></div>

      <div class="shop-main">
        <div class="shop-toolbar">
          <p class="shop-toolbar__count">{count_txt}</p>
          <div class="shop-toolbar__actions">
            <button type="button" class="btn btn--secondary btn--sm filters-open" data-filters-open aria-controls="filters" aria-expanded="false">{icon("filter")} Filter</button>
            <label class="select-wrap">
              <span class="visually-hidden">Sort products</span>
              <select data-sort>
                <option>Sort: Popular</option>
                <option>Sort: Newest</option>
                <option>Price: low to high</option>
                <option>Price: high to low</option>
              </select>
            </label>
          </div>
        </div>
        {product_grid(ids, "product-grid product-grid--shop")}
        {pagination}{guide_results}
      </div>
    </div>

{help_band()}
'''
    if search:
        return page("search", "Search results", "Search results.", "", body)
    return page("shop", "Shop Pool Supplies", "Shop pool chemicals, equipment and accessories.", "shop", body)


def product_page():
    p = P["tcca5"]
    related = product_grid(["kit", "clar1", "ph1", "alg"])
    body = f'''{crumbs([("Home", "index.html"), ("Shop", "shop.html"), ("Chemicals", "shop.html"), (p["name"], None)])}

    <section class="container pdp" aria-labelledby="pdp-title">
      <div class="pdp__gallery" data-gallery>
        <div class="pdp__main">
          <span class="badge badge--sale">Save 33%</span>
          <img src="assets/tcca-5kg.jpg" width="479" height="480" alt="MY-CHLOR TCCA 90G 5KG tub, front label" data-gallery-main>
        </div>
        <ul class="pdp__thumbs" aria-label="Product images">
          <li><button type="button" class="pdp__thumb is-active" aria-pressed="true" data-src="assets/tcca-5kg.jpg" data-alt="MY-CHLOR TCCA 90G 5KG tub, front label"><img src="assets/tcca-5kg.jpg" width="479" height="480" alt=""><span class="visually-hidden">Image 1: front label</span></button></li>
          <li><button type="button" class="pdp__thumb" aria-pressed="false" data-src="assets/hero.jpg" data-alt="MY-CHLOR chlorine beside a swimming pool"><img src="assets/hero.jpg" width="800" height="800" alt="" loading="lazy"><span class="visually-hidden">Image 2: by the pool</span></button></li>
          <li><button type="button" class="pdp__thumb" aria-pressed="false" data-src="assets/clarifier-5kg.jpg" data-alt="Dummy image: replace with label close-up"><img src="assets/clarifier-5kg.jpg" width="480" height="480" alt="" loading="lazy"><span class="visually-hidden">Image 3: label close-up</span></button></li>
          <li><button type="button" class="pdp__thumb" aria-pressed="false" data-src="assets/tcca-5kg.jpg" data-alt="Dummy image: replace with seal close-up"><img src="assets/tcca-5kg.jpg" width="479" height="480" alt="" loading="lazy"><span class="visually-hidden">Image 4: seal</span></button></li>
        </ul>
      </div>

      <div class="pdp__info">
        <p class="product-card__brand">MY-CHLOR</p>
        <h1 id="pdp-title" class="pdp__title">{p["name"]}</h1>
        <p class="pdp__price"><span class="price-now" data-price>RM100.00</span> <del><span class="visually-hidden">Was </span><span data-was>RM150.00</span></del></p>
        <p class="product-card__stock product-card__stock--in">In stock, ready to ship from Sungai Buloh</p>
        <p class="pdp__short">{L_MED} Ut enim ad minim veniam, quis nostrud exercitation.</p>

        <form class="pdp__form" data-pdp-form>
          <fieldset class="variant">
            <legend>Pack size</legend>
            <div class="chips chips--wrap">
              <label class="chip chip--radio"><input type="radio" name="pack" value="1KG" data-price="RM25.00" data-was=""> <span>1KG</span></label>
              <label class="chip chip--radio"><input type="radio" name="pack" value="5KG" data-price="RM100.00" data-was="RM150.00" checked> <span>5KG</span></label>
              <label class="chip chip--radio"><input type="radio" name="pack" value="10KG" data-price="RM185.00" data-was=""> <span>10KG</span></label>
              <label class="chip chip--radio"><input type="radio" name="pack" value="50KG" data-price="" data-was=""> <span>50KG drum</span></label>
            </div>
          </fieldset>

          <div class="pdp__buy">
            <label class="visually-hidden" for="pdp-qty">Quantity</label>
            {qty("pdp-qty")}
            <button type="button" class="btn btn--primary btn-cart pdp__add" data-add-to-cart data-pdp-add>Add to cart</button>
          </div>
          <a class="btn btn--secondary btn--block pdp__ask" href="#" data-wa="homeowner">{WA_ICON} Ask about this product</a>
        </form>

        <ul class="pdp__perks">
          <li>{icon("truck")}<span>Delivery in <span data-dummy>3 to 5</span> working days across Malaysia</span></li>
          <li>{icon("store")}<span>Collect from our Sungai Buloh store</span></li>
          <li>{icon("shield")}<span>Genuine product, sealed by the maker</span></li>
        </ul>

        <div class="notice notice--warn" role="note">
          {icon("alert")}
          <div>
            <p class="notice__title">Safety first</p>
            <p>Never mix different pool chemicals, even two types of chlorine. Doing so can cause fire, an explosion or toxic gas.</p>
          </div>
        </div>

        <dl class="pdp__meta">
          <div><dt>SKU</dt><dd data-dummy>MYC-TCCA-05</dd></div>
          <div><dt>Category</dt><dd><a href="shop.html">Chemicals</a></dd></div>
          <div><dt>Brand</dt><dd><a href="shop.html">MY-CHLOR</a></dd></div>
        </dl>
      </div>
    </section>

    <section class="container pdp-tabs" aria-label="Product details">
      <div class="tabs" data-tabs>
        <div class="tabs__list" role="tablist" aria-label="Product details">
          <button type="button" role="tab" id="tab-desc" aria-controls="panel-desc" aria-selected="true">Description</button>
          <button type="button" role="tab" id="tab-use" aria-controls="panel-use" aria-selected="false" tabindex="-1">How to use</button>
          <button type="button" role="tab" id="tab-spec" aria-controls="panel-spec" aria-selected="false" tabindex="-1">Specifications</button>
          <button type="button" role="tab" id="tab-ship" aria-controls="panel-ship" aria-selected="false" tabindex="-1">Delivery and returns</button>
        </div>
        <div class="tabs__panel prose" role="tabpanel" id="panel-desc" aria-labelledby="tab-desc" tabindex="0">
          <p>{L_LONG}</p>
          <p>{L_LONG2}</p>
          <ul>
            <li>{L_SHORT}</li>
            <li>Sed do eiusmod tempor incididunt ut labore.</li>
            <li>Ut enim ad minim veniam, quis nostrud exercitation.</li>
          </ul>
        </div>
        <div class="tabs__panel prose" role="tabpanel" id="panel-use" aria-labelledby="tab-use" tabindex="0" hidden>
          <div class="notice notice--info" role="note">
            {icon("doc")}
            <div>
              <p class="notice__title">Dosage to be confirmed</p>
              <p>The correct dose must be confirmed with the supplier before this tab goes live. WhatsApp us your pool size for advice.</p>
            </div>
          </div>
          <ol>
            <li>{L_SHORT}</li>
            <li>Sed do eiusmod tempor incididunt ut labore et dolore.</li>
            <li>Ut enim ad minim veniam, quis nostrud exercitation ullamco.</li>
            <li>Duis aute irure dolor in reprehenderit in voluptate.</li>
          </ol>
        </div>
        <div class="tabs__panel" role="tabpanel" id="panel-spec" aria-labelledby="tab-spec" tabindex="0" hidden>
          <table class="spec-table">
            <tbody>
              <tr><th scope="row">Brand</th><td>MY-CHLOR</td></tr>
              <tr><th scope="row">Pack size</th><td>5KG</td></tr>
              <tr><th scope="row">Form</th><td data-dummy>Lorem ipsum</td></tr>
              <tr><th scope="row">Active ingredient</th><td data-dummy>Lorem ipsum dolor</td></tr>
              <tr><th scope="row">Suitable for</th><td data-dummy>Lorem ipsum, dolor sit amet</td></tr>
              <tr><th scope="row">Shelf life</th><td data-dummy>Lorem ipsum</td></tr>
            </tbody>
          </table>
        </div>
        <div class="tabs__panel prose" role="tabpanel" id="panel-ship" aria-labelledby="tab-ship" tabindex="0" hidden>
          <p>Delivery starts from <span data-dummy>RM10</span>. Heavy items and drums may be charged separately.</p>
          <p>{L_LONG}</p>
          <p><a href="refunds-returns.html">Read our refunds and returns policy</a></p>
        </div>
      </div>
    </section>

    <section class="section section--grey" aria-labelledby="related-title">
      <div class="container">
        <h2 id="related-title" class="section__title">You may also need</h2>
        {related}
      </div>
    </section>
'''
    sticky_bar = f'''  <div class="buy-bar" data-buy-bar aria-hidden="true">
    <div class="buy-bar__info">
      <p class="buy-bar__name">{p["name"]}</p>
      <p class="buy-bar__price" data-buy-bar-price>RM100.00</p>
    </div>
    <a class="icon-btn buy-bar__wa" href="#" data-wa="homeowner" aria-label="Ask on WhatsApp" tabindex="-1">{WA_ICON}</a>
    <button type="button" class="btn btn--primary btn-cart" data-add-to-cart tabindex="-1">Add to cart</button>
  </div>
'''
    return page("product", p["name"], "Dummy product description.", "shop", body, sticky_wa=False, extra_end=sticky_bar)


def cart_page():
    items = [(P["tcca5"], 1), (P["kit"], 2), (P["clar1"], 1)]
    rows = []
    for i, (p, q) in enumerate(items):
        price = float(p["price"].replace(",", ""))
        rows.append(f'''          <li class="cart-item" data-cart-item data-unit="{price:.2f}">
            <a class="cart-item__img" href="product.html" tabindex="-1" aria-hidden="true"><img src="assets/{p["img"]}" width="{p["w"]}" height="{p["h"]}" alt=""></a>
            <div class="cart-item__info">
              <p class="product-card__brand">{p["brand"]}</p>
              <h2 class="cart-item__name"><a href="product.html">{p["name"]}</a></h2>
              <p class="cart-item__meta">Pack size: {p["pack"]} &middot; RM{p["price"]} each</p>
              <p class="product-card__stock product-card__stock--in">In stock</p>
            </div>
            <div class="cart-item__qty">
              <label class="visually-hidden" for="cq{i}">Quantity for {p["name"]}</label>
              {qty(f"cq{i}", q)}
            </div>
            <p class="cart-item__total" data-line-total>RM{price * q:.2f}</p>
            <button type="button" class="icon-btn cart-item__remove" data-remove aria-label="Remove {p["name"]}">{icon("trash")}</button>
          </li>''')
    body = f'''{crumbs([("Home", "index.html"), ("Cart", None)])}
    <section class="container cart-head">
      <h1>Your cart</h1>
      <ol class="progress" aria-label="Checkout progress">
        <li class="is-current" aria-current="step"><span>1</span> Cart</li>
        <li><span>2</span> Checkout</li>
        <li><span>3</span> Done</li>
      </ol>
    </section>

    <div class="container cart-layout">
      <div>
        <ul class="cart-list" data-cart-list>
{chr(10).join(rows)}
        </ul>
        <div class="cart-empty" data-cart-empty hidden>
          <p>Your cart is empty.</p>
          <a class="btn btn--primary" href="shop.html">Shop pool supplies</a>
        </div>
        <div class="cart-actions">
          <form class="coupon" data-demo-form>
            <label for="coupon">Coupon code</label>
            <div class="coupon__row">
              <input id="coupon" type="text" autocomplete="off" placeholder="Enter code">
              <button type="submit" class="btn btn--secondary">Apply</button>
            </div>
          </form>
          <a class="text-link" href="shop.html">{icon("chev-left", "text-link__icon")} Continue shopping</a>
        </div>
      </div>

      <aside class="summary" aria-labelledby="summary-title">
        <h2 id="summary-title" class="summary__title">Order summary</h2>
        <dl class="summary__rows">
          <div><dt>Subtotal</dt><dd data-subtotal>RM175.00</dd></div>
          <div><dt>Delivery</dt><dd class="summary__muted">Calculated at checkout</dd></div>
          <div class="summary__total"><dt>Total</dt><dd data-total>RM175.00</dd></div>
        </dl>
        <a class="btn btn--primary btn--block btn-cart" href="checkout.html">Proceed to checkout</a>
        <p class="summary__secure">{icon("lock")} Secure checkout</p>
        <div class="summary__help">
          <p><strong>Buying in bulk?</strong> Send us your list for contractor pricing.</p>
          <a class="text-link" href="#" data-wa="contractor">Get a quote on WhatsApp</a>
        </div>
      </aside>
    </div>

    <section class="section section--grey" aria-labelledby="xsell-title">
      <div class="container">
        <h2 id="xsell-title" class="section__title">Often bought together</h2>
        {product_grid(["ph1", "alg", "brush", "clar5"])}
      </div>
    </section>
'''
    return page("cart", "Cart", "Your cart.", "", body)


def field(label, id_, type_="text", req=True, auto="", ph="", full=False, hint=""):
    r = " required" if req else ""
    a = f' autocomplete="{auto}"' if auto else ""
    p = f' placeholder="{ph}"' if ph else ""
    opt = "" if req else ' <span class="field__opt">(optional)</span>'
    h = f'<p class="field__hint" id="{id_}-hint">{hint}</p>' if hint else ""
    d = f' aria-describedby="{id_}-hint"' if hint else ""
    cls = "field field--full" if full else "field"
    return f'''<div class="{cls}">
              <label for="{id_}">{label}{opt}</label>
              <input id="{id_}" name="{id_}" type="{type_}"{r}{a}{p}{d}>
              {h}
            </div>'''


STATES = ["Johor", "Kedah", "Kelantan", "Kuala Lumpur", "Labuan", "Melaka", "Negeri Sembilan", "Pahang",
          "Penang", "Perak", "Perlis", "Putrajaya", "Sabah", "Sarawak", "Selangor", "Terengganu"]


def state_select(id_):
    opts = "".join(f"<option{' selected' if s == 'Selangor' else ''}>{s}</option>" for s in STATES)
    return f'''<div class="field">
              <label for="{id_}">State</label>
              <div class="select-wrap select-wrap--block"><select id="{id_}" name="{id_}" required autocomplete="address-level1">{opts}</select></div>
            </div>'''


def checkout_page():
    lines = [(P["tcca5"], 1, 100.00), (P["kit"], 2, 60.00), (P["clar1"], 1, 15.00)]
    lis = "".join(f'''
            <li class="mini-line">
              <span class="mini-line__img"><img src="assets/{p["img"]}" width="{p["w"]}" height="{p["h"]}" alt=""><span class="mini-line__qty">{q}</span></span>
              <span class="mini-line__name">{p["name"]}<span class="mini-line__meta">{p["pack"]}</span></span>
              <span class="mini-line__price">RM{t:.2f}</span>
            </li>''' for p, q, t in lines)
    body = f'''{crumbs([("Home", "index.html"), ("Cart", "cart.html"), ("Checkout", None)])}
    <section class="container cart-head">
      <h1>Checkout</h1>
      <ol class="progress" aria-label="Checkout progress">
        <li class="is-done"><span>{icon("check")}</span> Cart</li>
        <li class="is-current" aria-current="step"><span>2</span> Checkout</li>
        <li><span>3</span> Done</li>
      </ol>
    </section>

    <form class="container checkout-layout" action="order-received.html" method="get" data-checkout>
      <div class="checkout-main">
        <p class="checkout-login">Have an account? <a href="account.html">Log in</a> for faster checkout.</p>

        <fieldset class="form-card">
          <legend class="form-card__title"><span class="form-card__num">1</span> Contact details</legend>
          <div class="form-grid">
            {field("Full name", "name", auto="name")}
            {field("Phone number", "phone", "tel", auto="tel", ph="e.g. 012-345 6789")}
            {field("Email", "email", "email", auto="email", full=True, hint="We'll send your order confirmation here.")}
          </div>
        </fieldset>

        <fieldset class="form-card">
          <legend class="form-card__title"><span class="form-card__num">2</span> Delivery</legend>
          <div class="radio-cards">
            <label class="radio-card">
              <input type="radio" name="ship" value="10" data-ship checked>
              <span class="radio-card__body">
                <span class="radio-card__title">Standard delivery</span>
                <span class="radio-card__text"><span data-dummy>3 to 5</span> working days</span>
              </span>
              <span class="radio-card__price" data-dummy>RM10.00</span>
            </label>
            <label class="radio-card">
              <input type="radio" name="ship" value="0" data-ship>
              <span class="radio-card__body">
                <span class="radio-card__title">Collect from store</span>
                <span class="radio-card__text">Sungai Buloh, Selangor</span>
              </span>
              <span class="radio-card__price">Free</span>
            </label>
          </div>
          <div class="form-grid" data-address>
            {field("Address line 1", "addr1", auto="address-line1", full=True)}
            {field("Address line 2", "addr2", req=False, auto="address-line2", full=True)}
            {field("Postcode", "postcode", auto="postal-code")}
            {field("City", "city", auto="address-level2")}
            {state_select("state")}
          </div>
        </fieldset>

        <fieldset class="form-card">
          <legend class="form-card__title"><span class="form-card__num">3</span> Payment</legend>
          <div class="radio-cards" data-dummy>
            <label class="radio-card">
              <input type="radio" name="pay" value="fpx" checked>
              <span class="radio-card__body"><span class="radio-card__title">Online banking (FPX)</span><span class="radio-card__text">{L_SHORT}</span></span>
            </label>
            <label class="radio-card">
              <input type="radio" name="pay" value="card">
              <span class="radio-card__body"><span class="radio-card__title">Credit or debit card</span><span class="radio-card__text">{L_SHORT}</span></span>
            </label>
            <label class="radio-card">
              <input type="radio" name="pay" value="bank">
              <span class="radio-card__body"><span class="radio-card__title">Bank transfer</span><span class="radio-card__text">{L_SHORT}</span></span>
            </label>
          </div>
          <div class="field field--full">
            <label for="notes">Order notes <span class="field__opt">(optional)</span></label>
            <textarea id="notes" name="notes" rows="3" placeholder="e.g. gate code, delivery instructions"></textarea>
          </div>
        </fieldset>
      </div>

      <aside class="summary summary--sticky" aria-labelledby="co-summary-title">
        <h2 id="co-summary-title" class="summary__title">Your order</h2>
        <ul class="mini-lines">{lis}
        </ul>
        <dl class="summary__rows">
          <div><dt>Subtotal</dt><dd>RM175.00</dd></div>
          <div><dt>Delivery</dt><dd data-ship-cost>RM10.00</dd></div>
          <div class="summary__total"><dt>Total</dt><dd data-co-total>RM185.00</dd></div>
        </dl>
        <label class="check check--top">
          <input type="checkbox" required>
          <span>I have read and agree to the <a href="terms-conditions.html">terms and conditions</a>.</span>
        </label>
        <button type="submit" class="btn btn--primary btn--block btn-cart">Place order</button>
        <p class="summary__secure">{icon("lock")} Payments are processed securely</p>
      </aside>
    </form>
'''
    return page("checkout", "Checkout", "Checkout.", "", body, sticky_wa=False)


def order_received_page():
    body = f'''    <section class="container narrow confirm">
      <div class="confirm__icon">{icon("check")}</div>
      <h1>Thank you. Your order is in.</h1>
      <p class="confirm__lead">We've sent a confirmation to your email. {L_SHORT}</p>
      <ol class="progress progress--center" aria-label="Checkout progress">
        <li class="is-done"><span>{icon("check")}</span> Cart</li>
        <li class="is-done"><span>{icon("check")}</span> Checkout</li>
        <li class="is-current" aria-current="step"><span>3</span> Done</li>
      </ol>

      <dl class="order-facts">
        <div><dt>Order number</dt><dd data-dummy>#10482</dd></div>
        <div><dt>Date</dt><dd data-dummy>29 December 2026</dd></div>
        <div><dt>Total</dt><dd data-dummy>RM185.00</dd></div>
        <div><dt>Payment</dt><dd data-dummy>Online banking (FPX)</dd></div>
      </dl>

      <div class="form-card">
        <h2 class="form-card__title">What happens next</h2>
        <ol class="steps steps--compact">
          <li><h3>We pack your order</h3><p>{L_SHORT}</p></li>
          <li><h3>You get a tracking number</h3><p>{L_SHORT}</p></li>
          <li><h3>Delivery to your door</h3><p>Delivery in <span data-dummy>3 to 5</span> working days.</p></li>
        </ol>
      </div>

      <div class="btn-row btn-row--center">
        <a class="btn btn--primary" href="track-order.html">Track my order</a>
        <a class="btn btn--secondary" href="shop.html">Continue shopping</a>
      </div>
    </section>
'''
    return page("order-received", "Order received", "Order received.", "", body)


def account_page():
    body = f'''{page_hero("My account", "Log in to see your orders, addresses and saved details.", [("Home", "index.html"), ("My account", None)])}

    <section class="section section--tight">
      <div class="container auth-grid">
        <form class="form-card" action="account-dashboard.html" method="get" data-auth>
          <h2 class="form-card__title">Log in</h2>
          {field("Email or username", "login-email", auto="username", full=True)}
          {field("Password", "login-pass", "password", auto="current-password", full=True)}
          <div class="auth-row">
            <label class="check"><input type="checkbox"> <span>Remember me</span></label>
            <a href="#" data-tbc-link>Forgot password?</a>
          </div>
          <button type="submit" class="btn btn--primary btn--block">Log in</button>
        </form>

        <form class="form-card" data-demo-form>
          <h2 class="form-card__title">Create an account</h2>
          <p class="form-card__text">{L_MED}</p>
          {field("Email", "reg-email", "email", auto="email", full=True)}
          {field("Password", "reg-pass", "password", auto="new-password", full=True, hint="At least 8 characters.")}
          <label class="check check--top"><input type="checkbox"> <span>I'm a contractor and want trade pricing</span></label>
          <button type="submit" class="btn btn--secondary btn--block">Create account</button>
        </form>
      </div>
    </section>
'''
    return page("account", "My account", "Log in to your account.", "", body)


def account_dashboard_page():
    orders = [("#10482", "29 Dec 2026", "Processing", "processing", "RM185.00", 3),
              ("#10391", "12 Nov 2026", "Shipped", "shipped", "RM62.00", 1),
              ("#10255", "3 Oct 2026", "Completed", "done", "RM245.00", 4),
              ("#10120", "18 Aug 2026", "Completed", "done", "RM30.00", 1)]
    rows = "".join(f'''
              <tr>
                <th scope="row"><a href="#" data-tbc-link>{o}</a></th>
                <td data-label="Date">{d}</td>
                <td data-label="Status"><span class="status status--{sk}">{s}</span></td>
                <td data-label="Total">{t} for {n} item{"s" if n > 1 else ""}</td>
                <td><a class="btn btn--secondary btn--sm" href="track-order.html">Track</a></td>
              </tr>''' for o, d, s, sk, t, n in orders)
    body = f'''{crumbs([("Home", "index.html"), ("My account", "account.html"), ("Dashboard", None)])}
    <div class="container account-layout">
      <nav class="account-nav" aria-label="Account">
        <p class="account-nav__hello">Hello, <strong data-dummy>Ahmad</strong></p>
        <ul>
          <li><a href="account-dashboard.html" aria-current="page">Orders</a></li>
          <li><a href="#" data-tbc-link>Addresses</a></li>
          <li><a href="#" data-tbc-link>Account details</a></li>
          <li><a href="#" data-tbc-link>Trade account</a></li>
          <li><a href="account.html">Log out</a></li>
        </ul>
      </nav>
      <div class="account-main">
        <h1 class="account-main__title">Your orders</h1>
        <div class="stat-row">
          <div class="stat"><p class="stat__label">Open orders</p><p class="stat__value" data-dummy>2</p></div>
          <div class="stat"><p class="stat__label">Default address</p><p class="stat__value stat__value--sm" data-dummy>Sungai Buloh, Selangor</p></div>
          <div class="stat"><p class="stat__label">Need help?</p><p class="stat__value stat__value--sm"><a href="#" data-wa="homeowner">WhatsApp us</a></p></div>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead><tr><th scope="col">Order</th><th scope="col">Date</th><th scope="col">Status</th><th scope="col">Total</th><th scope="col"><span class="visually-hidden">Actions</span></th></tr></thead>
            <tbody>{rows}
            </tbody>
          </table>
        </div>
        <div class="reorder">
          <h2 class="subhead">Buy again</h2>
          {product_grid(["tcca5", "kit", "clar1", "ph1"])}
        </div>
      </div>
    </div>
'''
    return page("account-dashboard", "My orders", "Your orders.", "", body)


PROBLEMS = [
    ("green", "Green water", "Test the water, then treat the algae.", "algaecide.jpg", 480, 480, ["kit", "tcca5", "alg"]),
    ("cloudy", "Cloudy water", "Check your filter and water balance first.", "clarifier-5kg.jpg", 480, 480, ["kit", "clar1"]),
    ("ph", "Low pH", "Bring your water back into balance.", "ph-up-1kg.jpg", 480, 480, ["ph1", "kit"]),
    ("dirty", "Dirty floor or walls", "Brush, vacuum and remove debris.", "wall-brush.jpg", 480, 445, ["brush"]),
    ("leaks", "Cracks or small leaks", "Find a repair product or ask us first.", "putty.jpg", 480, 428, ["putty"]),
    ("pump", "Pump or filter trouble", "Send us the model number or a photo.", "pump.jpg", 480, 320, ["pump"]),
]


def mini_product(p):
    pr = f'RM{p["price"]}' if p["price"] else "Request a quote"
    return f'''<li class="mini-product">
                <img src="assets/{p["img"]}" width="{p["w"]}" height="{p["h"]}" alt="" loading="lazy">
                <span><a href="product.html">{p["name"]}</a><span class="mini-product__price">{pr}</span></span>
              </li>'''


def fix_page():
    jump = "".join(f'<li><a class="chip" href="#{k}">{t}</a></li>' for k, t, *_ in PROBLEMS)
    blocks = []
    for k, t, txt, img, w, h, prods in PROBLEMS:
        mp = "\n              ".join(mini_product(P[i]) for i in prods)
        blocks.append(f'''      <article class="problem-block" id="{k}" tabindex="-1" aria-labelledby="{k}-title">
          <div class="problem-block__media"><img src="assets/{img}" width="{w}" height="{h}" alt="" loading="lazy"></div>
          <div class="problem-block__body">
            <h2 id="{k}-title">{t}</h2>
            <p class="problem-block__lead">{txt}</p>
            <h3 class="subhead">What to check</h3>
            <ol class="mini-steps">
              <li>{L_SHORT}</li>
              <li>Sed do eiusmod tempor incididunt ut labore et dolore.</li>
              <li>Ut enim ad minim veniam, quis nostrud exercitation.</li>
            </ol>
          </div>
          <div class="problem-block__shop">
            <h3 class="subhead">Products that help</h3>
            <ul class="mini-products">
              {mp}
            </ul>
            <a class="text-link" href="#" data-wa="homeowner">Still stuck? WhatsApp us a photo</a>
          </div>
        </article>''')
    body = f'''{page_hero("What's wrong with your pool?", "Pick the problem you can see. We'll show you what to check first and which products help.", [("Home", "index.html"), ("Fix a Problem", None)], f'<ul class="chips chips--wrap" aria-label="Jump to a problem">{jump}</ul>')}

    <section class="section section--tight">
      <div class="container problem-blocks">
{chr(10).join(blocks)}
      </div>
    </section>

    <section class="section section--tight">
      <div class="container">
        <div class="notice notice--warn notice--wide" role="note">
          {icon("alert")}
          <div>
            <p class="notice__title">Before you treat your pool</p>
            <p>Never mix different pool chemicals, even two types of chlorine. Doing so can cause fire, an explosion or toxic gas.</p>
          </div>
        </div>
      </div>
    </section>

{help_band("Can't see your problem here?", "Send us a photo of your pool and a short description. Our Sungai Buloh team will reply with what to do next.")}
'''
    return page("fix", "Fix a Problem", "Find the right product for your pool problem.", "fix", body)


def contractors_page():
    body = f'''    <section class="trade-hero section--blue">
{crumbs([("Home", "index.html"), ("Contractors", None)])}
      <div class="container trade-hero__inner">
        <div>
          <h1>Supplies that keep your jobs moving</h1>
          <p class="trade-hero__lead">Send us your product list, quantities and delivery location. We'll reply with price and availability within <span data-dummy>2</span> working hours.</p>
          <div class="btn-row">
            <a class="btn btn--white" href="#" data-wa="contractor">Send my list on WhatsApp</a>
            <a class="btn btn--outline-white" href="#quote">Use the quote form</a>
          </div>
        </div>
        <ul class="ticks">
          <li>Chlorine in 40KG and 50KG drums</li>
          <li>Pumps, filters, valves and fittings</li>
          <li><span data-dummy>Collection from Sungai Buloh or delivery to site</span></li>
          <li>Trade pricing from <span data-dummy>RM1,000 per order</span></li>
        </ul>
      </div>
    </section>

    <section class="section" aria-labelledby="how-title">
      <div class="container">
        <h2 id="how-title" class="section__title">How trade orders work</h2>
        <ol class="steps">
          <li><h3>Send your list</h3><p>{L_MED}</p></li>
          <li><h3>Get price and stock</h3><p>{L_MED}</p></li>
          <li><h3>Confirm and pay</h3><p>{L_MED}</p></li>
          <li><h3>Collect or we deliver</h3><p>{L_MED}</p></li>
        </ol>
      </div>
    </section>

    <section class="section section--grey" aria-labelledby="bulk-title">
      <div class="container">
        <h2 id="bulk-title" class="section__title">Popular with contractors</h2>
        {product_grid(["drum", "tcca5", "pump", "clar5"])}
        <div class="section__cta"><a class="btn btn--secondary" href="shop.html">See all bulk products</a></div>
      </div>
    </section>

    <section class="section" id="quote" tabindex="-1" aria-labelledby="quote-title">
      <div class="container quote-layout">
        <div>
          <h2 id="quote-title" class="section__title">Request a quote</h2>
          <p class="muted">{L_LONG}</p>
          <ul class="contact-list">
            <li>{WA_ICON}<span><strong>WhatsApp</strong><a href="#" data-wa="contractor"><span data-dummy>012-345 6789</span></a></span></li>
            <li>{icon("phone")}<span><strong>Phone</strong><a href="tel:+60361413135">+603-6141 3135</a></span></li>
            <li>{icon("clock")}<span><strong>Hours</strong>Monday to Friday, 9am to 6pm; Saturday, 9am to 2pm</span></li>
          </ul>
        </div>
        <form class="form-card" data-demo-form>
          <div class="form-grid">
            {field("Company name", "q-company", auto="organization")}
            {field("Your name", "q-name", auto="name")}
            {field("Phone number", "q-phone", "tel", auto="tel")}
            {field("Email", "q-email", "email", req=False, auto="email")}
            <div class="field field--full">
              <label for="q-list">Products and quantities</label>
              <textarea id="q-list" name="q-list" rows="5" required placeholder="e.g. 4 x TCCA 90G 50KG drum"></textarea>
            </div>
            {field("Delivery location", "q-loc", ph="Town or postcode")}
            {field("Needed by", "q-date", "date", req=False)}
            <div class="field field--full">
              <label for="q-file">Attach a list or photo <span class="field__opt">(optional)</span></label>
              <input id="q-file" name="q-file" type="file" class="file-input">
            </div>
          </div>
          <button type="submit" class="btn btn--primary">Send quote request</button>
        </form>
      </div>
    </section>

    <section class="section section--grey" aria-labelledby="tfaq-title">
      <div class="container">
        <h2 id="tfaq-title" class="section__title">Trade questions</h2>
        <div class="faq">
{faq([
    ("Do you offer contractor pricing?", 'Yes, for <span data-dummy>orders of RM1,000 and above</span>. Send us your list for a quote.'),
    ("Can I collect from your store?", L_MED),
    ("Do you deliver to site?", L_MED),
    ("Can I open a trade account?", L_MED),
])}
        </div>
      </div>
    </section>
'''
    return page("contractors", "Contractors and Trade", "Bulk pool chemicals and equipment for contractors.", "contractors", body)


GUIDES = [
    ("Chemicals", "How to choose the right chlorine for your pool", "tcca-5kg.jpg", 479, 480, "6 min"),
    ("Water care", "Why your pool turns green after rain", "algaecide.jpg", 480, 480, "4 min"),
    ("Water care", "A simple weekly pool care routine", "test-kit.jpg", 480, 434, "5 min"),
    ("Equipment", "Signs your pool pump needs a service", "pump.jpg", 480, 320, "7 min"),
    ("Safety", "Storing pool chemicals safely at home", "clarifier-5kg.jpg", 480, 480, "3 min"),
    ("Chemicals", "What pH means and how to fix it", "ph-up-1kg.jpg", 480, 480, "5 min"),
    ("Equipment", "Brushing and vacuuming: a beginner's guide", "wall-brush.jpg", 480, 445, "4 min"),
]


def post_card(g):
    c, t, img, w, h, rt = g
    return f'''<li class="post-card" data-cat="{c}">
            <a class="post-card__img" href="guide.html" tabindex="-1" aria-hidden="true"><img src="assets/{img}" width="{w}" height="{h}" alt="" loading="lazy"></a>
            <div class="post-card__body">
              <p class="post-card__cat">{c}</p>
              <h3 class="post-card__title"><a href="guide.html">{t}</a></h3>
              <p class="post-card__excerpt">{L_SHORT}</p>
              <p class="post-card__meta">{rt} read</p>
            </div>
          </li>'''


def guides_page():
    f = GUIDES[0]
    cats = ["All", "Water care", "Chemicals", "Equipment", "Safety"]
    chips = "".join(f'<li><button type="button" class="chip{" is-active" if i == 0 else ""}" aria-pressed="{"true" if i == 0 else "false"}" data-cat-filter="{c}">{c}</button></li>' for i, c in enumerate(cats))
    body = f'''{page_hero("Pool guides", "Practical advice from our Sungai Buloh team. Lorem ipsum dolor sit amet, consectetur adipiscing elit.", [("Home", "index.html"), ("Pool Guides", None)])}

    <section class="section section--tight">
      <div class="container">
        <article class="post-feature">
          <a class="post-feature__img" href="guide.html" tabindex="-1" aria-hidden="true"><img src="assets/hero.jpg" width="800" height="800" alt="" loading="lazy"></a>
          <div class="post-feature__body">
            <p class="post-card__cat">Featured &middot; {f[0]}</p>
            <h2 class="post-feature__title"><a href="guide.html">{f[1]}</a></h2>
            <p class="muted">{L_LONG}</p>
            <p class="post-card__meta">{f[5]} read</p>
            <a class="btn btn--primary" href="guide.html">Read the guide</a>
          </div>
        </article>

        <div class="guides-bar">
          <h2 class="subhead">All guides</h2>
          <ul class="chips" aria-label="Filter guides by topic">{chips}</ul>
        </div>
        <ul class="post-grid" data-post-grid>
          {"".join(post_card(g) for g in GUIDES[1:] + GUIDES[:1])}
        </ul>
      </div>
    </section>

{help_band("Have a question we haven't covered?", "WhatsApp us and we'll answer it. Good questions often become our next guide.")}
'''
    return page("guides", "Pool Guides", "Pool care guides.", "guides", body)


def guide_page():
    body = f'''{crumbs([("Home", "index.html"), ("Pool Guides", "guides.html"), ("Chemicals", None)])}
    <article class="container article-layout">
      <header class="article-head">
        <p class="post-card__cat">Chemicals</p>
        <h1>How to choose the right chlorine for your pool</h1>
        <p class="article-head__lead">{L_MED}</p>
        <p class="post-card__meta">By the Malaysia Pool Care team &middot; <span data-dummy>12 December 2026</span> &middot; 6 min read</p>
      </header>
      <figure class="article-figure">
        <img src="assets/hero.jpg" width="800" height="800" alt="A drum of MY-CHLOR 90G chlorine granules beside a swimming pool">
      </figure>

      <aside class="toc" aria-labelledby="toc-title">
        <p class="toc__title" id="toc-title">In this guide</p>
        <ol>
          <li><a href="#s1">Lorem ipsum dolor sit</a></li>
          <li><a href="#s2">Consectetur adipiscing</a></li>
          <li><a href="#s3">Sed do eiusmod tempor</a></li>
          <li><a href="#s4">Ut enim ad minim</a></li>
        </ol>
      </aside>

      <div class="article-body prose">
        <p>{L_LONG} {L_LONG2}</p>
        <h2 id="s1">Lorem ipsum dolor sit</h2>
        <p>{L_LONG}</p>
        <ul>
          <li>{L_SHORT}</li>
          <li>Sed do eiusmod tempor incididunt ut labore.</li>
          <li>Ut enim ad minim veniam, quis nostrud.</li>
        </ul>
        <h2 id="s2">Consectetur adipiscing</h2>
        <p>{L_LONG2}</p>
        <div class="notice notice--warn" role="note">
          {icon("alert")}
          <div>
            <p class="notice__title">Never mix chemicals</p>
            <p>Never mix different pool chemicals, even two types of chlorine. Doing so can cause fire, an explosion or toxic gas.</p>
          </div>
        </div>
        <h2 id="s3">Sed do eiusmod tempor</h2>
        <p>{L_LONG}</p>
        <table class="spec-table">
          <thead><tr><th scope="col">Lorem</th><th scope="col">Ipsum</th><th scope="col">Dolor</th></tr></thead>
          <tbody>
            <tr><td>Lorem ipsum</td><td>Dolor sit</td><td>Amet</td></tr>
            <tr><td>Consectetur</td><td>Adipiscing</td><td>Elit</td></tr>
            <tr><td>Sed do</td><td>Eiusmod</td><td>Tempor</td></tr>
          </tbody>
        </table>
        <h2 id="s4">Ut enim ad minim</h2>
        <p>{L_LONG2}</p>
        <blockquote><p>{L_MED}</p></blockquote>
        <p>{L_LONG}</p>

        <div class="article-cta">
          <p><strong>Still not sure which chlorine to buy?</strong> WhatsApp us your pool size, water test and current treatment, and we'll help you choose.</p>
          <a class="btn btn--primary" href="#" data-wa="homeowner">WhatsApp us</a>
        </div>
      </div>
    </article>

    <section class="section section--grey" aria-labelledby="ip-title">
      <div class="container">
        <h2 id="ip-title" class="section__title">Products in this guide</h2>
        {product_grid(["tcca5", "drum", "kit", "alg"])}
      </div>
    </section>

    <section class="section" aria-labelledby="rg-title">
      <div class="container">
        <h2 id="rg-title" class="section__title">Keep reading</h2>
        <ul class="post-grid post-grid--3">
          {"".join(post_card(g) for g in GUIDES[1:4])}
        </ul>
      </div>
    </section>
'''
    return page("guide", "How to choose the right chlorine", "Dummy guide article.", "guides", body)


def about_page():
    body = f'''{page_hero("About Malaysia Pool Care", "Pool chemicals, equipment and practical advice from our store in Sungai Buloh, Selangor.", [("Home", "index.html"), ("About", None)])}

    <section class="section">
      <div class="container split">
        <div class="prose">
          <h2 class="section__title">Our story</h2>
          <p>{L_LONG}</p>
          <p>{L_LONG2}</p>
          <p>{L_MED}</p>
        </div>
        <figure class="split__media">
          <img src="assets/hero.jpg" width="800" height="800" alt="Dummy image: replace with a photo of the Sungai Buloh store" loading="lazy">
        </figure>
      </div>
    </section>

    <section class="trust" aria-label="Why buy from us">
      <ul class="container trust__list">
        <li>{icon("shield")}10+ years supplying pool owners</li>
        <li>{icon("pin")}Store in Sungai Buloh, Selangor</li>
        <li>{icon("box")}Waterco, Pentair and Hayward available</li>
        <li>{icon("truck")}<span>Delivery in <span data-dummy>3 to 5</span> working days</span></li>
      </ul>
    </section>

    <section class="section" aria-labelledby="what-title">
      <div class="container">
        <h2 id="what-title" class="section__title">What we do</h2>
        <ul class="feature-grid">
          <li class="feature">{icon("drop")}<h3>Pool chemicals</h3><p>{L_MED}</p></li>
          <li class="feature">{icon("wrench")}<h3>Equipment and parts</h3><p>{L_MED}</p></li>
          <li class="feature">{icon("chat")}<h3>Practical advice</h3><p>{L_MED}</p></li>
        </ul>
      </div>
    </section>

    <section class="section section--grey" aria-labelledby="brands-title">
      <div class="container">
        <h2 id="brands-title" class="section__title">Brands we carry</h2>
        <ul class="brand-row">
          <li>MY-CHLOR</li><li>MPCare</li><li>Waterco</li><li>Pentair</li><li>Hayward</li><li>Emerkit</li>
        </ul>
        <p class="muted small">Brand names shown as text. Replace with approved logos.</p>
      </div>
    </section>

    <section class="closing closing--top" aria-labelledby="closing-title">
      <div class="container">
        <div class="closing__inner">
          <h2 id="closing-title">Tell us about your pool. We'll point you to the right product.</h2>
          <div class="btn-row">
            <a class="btn btn--primary" href="#" data-wa="homeowner">WhatsApp us</a>
            <a class="btn btn--secondary" href="contact.html#store">Visit our store</a>
          </div>
        </div>
      </div>
    </section>
'''
    return page("about", "About us", "About Malaysia Pool Care.", "about", body)


def contact_page():
    body = f'''{page_hero("Contact us", "Ask about a product, send us a photo of your pool or request a quote.", [("Home", "index.html"), ("Contact", None)])}

    <section class="section section--tight">
      <div class="container">
        <ul class="contact-cards">
          <li class="contact-card">{WA_ICON}<h2>WhatsApp</h2><p>Fastest for product help and photos.</p><a class="text-link" href="#" data-wa="homeowner"><span data-dummy>012-345 6789</span></a></li>
          <li class="contact-card">{icon("phone")}<h2>Phone</h2><p>During opening hours.</p><a class="text-link" href="tel:+60361413135">+603-6141 3135</a></li>
          <li class="contact-card">{icon("mail")}<h2>Email</h2><p>For orders and documents.</p><a class="text-link" href="mailto:malaysiapoolcare@gmail.com">malaysiapoolcare@gmail.com</a></li>
          <li class="contact-card">{icon("store")}<h2>Visit</h2><p>Sungai Buloh, Selangor.</p><a class="text-link" href="#store">Get directions</a></li>
        </ul>
      </div>
    </section>

    <section class="section section--tight">
      <div class="container quote-layout">
        <div>
          <h2 class="section__title">Send us a message</h2>
          <p class="muted">{L_MED} We aim to reply within <span data-dummy>1</span> working day.</p>
        </div>
        <form class="form-card" data-demo-form>
          <div class="form-grid">
            {field("Name", "c-name", auto="name")}
            {field("Phone number", "c-phone", "tel", auto="tel")}
            {field("Email", "c-email", "email", auto="email", full=True)}
            <div class="field field--full">
              <label for="c-topic">What is it about?</label>
              <div class="select-wrap select-wrap--block">
                <select id="c-topic" name="c-topic">
                  <option>Product advice</option>
                  <option>An existing order</option>
                  <option>Contractor pricing</option>
                  <option>Something else</option>
                </select>
              </div>
            </div>
            <div class="field field--full">
              <label for="c-msg">Message</label>
              <textarea id="c-msg" name="c-msg" rows="5" required></textarea>
            </div>
          </div>
          <button type="submit" class="btn btn--primary">Send message</button>
        </form>
      </div>
    </section>

    <section class="section section--grey" id="store" tabindex="-1" aria-labelledby="store-title">
      <div class="container store">
        <div class="store__info">
          <h2 id="store-title" class="section__title">Visit our store</h2>
          <address class="store__addr">LOT 420, Jalan Perusahaan 2, Bandar Baru Sungai Buloh, 47000 Sungai Buloh, Selangor, Malaysia</address>
          <table class="hours">
            <caption class="visually-hidden">Opening hours</caption>
            <tbody>
              <tr><th scope="row">Monday to Friday</th><td>9am to 6pm</td></tr>
              <tr><th scope="row">Saturday</th><td>9am to 2pm</td></tr>
              <tr><th scope="row">Sunday and public holidays</th><td data-dummy>Closed</td></tr>
            </tbody>
          </table>
          <div class="btn-row">
            <a class="btn btn--primary" href="https://www.google.com/maps/search/?api=1&amp;query=LOT+420+Jalan+Perusahaan+2+Bandar+Baru+Sungai+Buloh">Open in Google Maps</a>
            <a class="btn btn--secondary" href="https://waze.com/ul?q=Bandar%20Baru%20Sungai%20Buloh">Open in Waze</a>
          </div>
        </div>
        <div class="map-placeholder" role="img" aria-label="Map placeholder. Replace with an embedded map.">
          {icon("pin")}
          <p>Map embed goes here</p>
        </div>
      </div>
    </section>
'''
    return page("contact", "Contact us", "Contact Malaysia Pool Care.", "contact", body)


def how_to_order_page():
    body = f'''{page_hero("How to order", "Four simple steps from choosing your products to getting them delivered.", [("Home", "index.html"), ("How to Order", None)])}

    <section class="section">
      <div class="container">
        <ol class="steps steps--4">
          <li><h2>Find your products</h2><p>{L_MED}</p></li>
          <li><h2>Add to cart</h2><p>{L_MED}</p></li>
          <li><h2>Check out and pay</h2><p>{L_MED}</p></li>
          <li><h2>Delivery or collection</h2><p>{L_MED}</p></li>
        </ol>
      </div>
    </section>

    <section class="section section--grey">
      <div class="container info-grid">
        <div class="form-card">
          <h2 class="form-card__title">{icon("truck", "form-card__icon")} Delivery</h2>
          <p>Delivery starts from <span data-dummy>RM10</span>. Heavy items and drums may be charged separately.</p>
          <p class="muted">{L_MED}</p>
        </div>
        <div class="form-card">
          <h2 class="form-card__title">{icon("lock", "form-card__icon")} Payment</h2>
          <p data-dummy>Online banking (FPX), credit or debit card, and bank transfer.</p>
          <p class="muted">{L_MED}</p>
        </div>
        <div class="form-card">
          <h2 class="form-card__title">{icon("store", "form-card__icon")} Collection</h2>
          <p>Collect from our Sungai Buloh store during opening hours.</p>
          <p class="muted">{L_MED}</p>
        </div>
      </div>
    </section>

{help_band("Prefer to order on WhatsApp?", "Send us your list and delivery location. We'll confirm price, stock and delivery.")}
'''
    return page("how-to-order", "How to order", "How to order.", "", body)


def track_page():
    body = f'''{page_hero("Track your order", "Enter your order number and the email you used at checkout.", [("Home", "index.html"), ("Track Order", None)])}

    <section class="section section--tight">
      <div class="container narrow">
        <form class="form-card" data-track-form>
          <div class="form-grid">
            {field("Order number", "t-order", ph="e.g. 10482", hint="You'll find it in your confirmation email.")}
            {field("Billing email", "t-email", "email", auto="email")}
          </div>
          <button type="submit" class="btn btn--primary">Track order</button>
        </form>

        <div class="track-result form-card" data-track-result hidden tabindex="-1">
          <div class="track-result__head">
            <h2 class="form-card__title">Order <span data-dummy>#10482</span></h2>
            <span class="status status--shipped">Shipped</span>
          </div>
          <ol class="timeline">
            <li class="is-done"><p class="timeline__title">Order placed</p><p class="timeline__meta" data-dummy>29 Dec 2026, 10:14am</p></li>
            <li class="is-done"><p class="timeline__title">Packed at Sungai Buloh</p><p class="timeline__meta" data-dummy>29 Dec 2026, 3:40pm</p></li>
            <li class="is-current"><p class="timeline__title">On the way</p><p class="timeline__meta">Courier: <span data-dummy>Lorem Express</span>, tracking <span data-dummy>LE123456789MY</span></p></li>
            <li><p class="timeline__title">Delivered</p><p class="timeline__meta">Estimated <span data-dummy>2 Jan 2027</span></p></li>
          </ol>
        </div>
      </div>
    </section>
'''
    return page("track", "Track order", "Track your order.", "", body)


def legal_page(slug, title):
    secs = ["Lorem ipsum dolor", "Consectetur adipiscing", "Sed do eiusmod", "Tempor incididunt", "Contact us"]
    toc = "".join(f'<li><a href="#l{i}">{s}</a></li>' for i, s in enumerate(secs, 1))
    content = "".join(f'''
        <h2 id="l{i}">{s}</h2>
        <p>{L_LONG}</p>
        <p>{L_LONG2}</p>''' for i, s in enumerate(secs[:-1], 1))
    body = f'''{page_hero(title, f'Last updated <span data-dummy>1 December 2026</span>', [("Home", "index.html"), (title, None)])}

    <section class="section section--tight">
      <div class="container legal-layout">
        <aside class="toc toc--static" aria-labelledby="ltoc">
          <p class="toc__title" id="ltoc">On this page</p>
          <ol>{toc}</ol>
        </aside>
        <div class="prose legal-body">
          <p class="lead">{L_MED}</p>{content}
          <h2 id="l5">Contact us</h2>
          <p>Questions about this policy? Email <a href="mailto:malaysiapoolcare@gmail.com">malaysiapoolcare@gmail.com</a> or call <a href="tel:+60361413135">+603-6141 3135</a>.</p>
        </div>
      </div>
    </section>
'''
    return page(slug, title, title, "", body)


def not_found_page():
    body = f'''    <section class="container narrow confirm">
      <p class="big-code" aria-hidden="true">404</p>
      <h1>We can't find that page</h1>
      <p class="confirm__lead">It may have moved, or the link may be out of date. Try a search or pick a starting point below.</p>
      <form class="search-big" role="search" action="search.html" method="get">
        <label class="visually-hidden" for="nf-search">Search products</label>
        <input id="nf-search" type="search" name="s" placeholder="Search products">
        <button type="submit" class="btn btn--primary">Search</button>
      </form>
      <ul class="chips chips--center">
        <li><a class="chip" href="shop.html">Shop</a></li>
        <li><a class="chip" href="fix-a-problem.html">Fix a Problem</a></li>
        <li><a class="chip" href="contractors.html">Contractors</a></li>
        <li><a class="chip" href="contact.html">Contact</a></li>
      </ul>
    </section>
'''
    return page("404", "Page not found", "Page not found.", "", body)


def pages_index():
    """A sitemap of the prototype, for reviewers."""
    groups = [
        ("Shop", [("index.html", "Homepage"), ("shop.html", "Shop (category)"), ("search.html", "Search results"), ("product.html", "Single product")]),
        ("Checkout", [("cart.html", "Cart"), ("checkout.html", "Checkout"), ("order-received.html", "Order received")]),
        ("Account", [("account.html", "Log in / register"), ("account-dashboard.html", "My orders"), ("track-order.html", "Track order")]),
        ("Content", [("fix-a-problem.html", "Fix a Problem"), ("contractors.html", "Contractors"), ("guides.html", "Pool Guides"), ("guide.html", "Single guide"), ("about.html", "About"), ("contact.html", "Contact")]),
        ("Info", [("how-to-order.html", "How to Order"), ("refunds-returns.html", "Refunds and Returns"), ("privacy-policy.html", "Privacy Policy"), ("terms-conditions.html", "Terms and Conditions"), ("404.html", "404")]),
    ]
    cols = "".join(f'''
          <div class="form-card"><h2 class="form-card__title">{g}</h2><ul class="link-list">{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in items)}</ul></div>''' for g, items in groups)
    body = f'''{page_hero("Prototype pages", "Every page in the mockup. All body copy is dummy text.", [("Home", "index.html"), ("Prototype pages", None)])}
    <section class="section section--tight">
      <div class="container info-grid info-grid--wide">{cols}
      </div>
    </section>
'''
    return page("pages", "Prototype pages", "Prototype sitemap.", "", body)


def asset_version(name):
    """Short content hash, so Cloudflare and browsers fetch a fresh copy after every change."""
    return hashlib.sha1((OUT / name).read_bytes()).hexdigest()[:8]


def version_assets(html):
    for name in ("styles.css", "app.js"):
        html = re.sub(r'(["\'])' + re.escape(name) + r'(\?v=[0-9a-f]+)?\1', r'\g<1>' + name + "?v=" + asset_version(name) + r"\1", html)
    return html


def main():
    files = {
        "shop.html": shop_page(),
        "search.html": shop_page(search=True),
        "product.html": product_page(),
        "cart.html": cart_page(),
        "checkout.html": checkout_page(),
        "order-received.html": order_received_page(),
        "account.html": account_page(),
        "account-dashboard.html": account_dashboard_page(),
        "fix-a-problem.html": fix_page(),
        "contractors.html": contractors_page(),
        "guides.html": guides_page(),
        "guide.html": guide_page(),
        "about.html": about_page(),
        "contact.html": contact_page(),
        "how-to-order.html": how_to_order_page(),
        "track-order.html": track_page(),
        "refunds-returns.html": legal_page("refunds", "Refunds and Returns"),
        "privacy-policy.html": legal_page("privacy", "Privacy Policy"),
        "terms-conditions.html": legal_page("terms", "Terms and Conditions"),
        "404.html": not_found_page(),
        "pages.html": pages_index(),
    }
    for name, html in files.items():
        (OUT / name).write_text(version_assets(html), encoding="utf-8")
    # The homepage is hand-written; only its asset links are updated here.
    home = OUT / "index.html"
    home.write_text(version_assets(home.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"Wrote {len(files)} pages to {OUT}, versioned assets in index.html too")


if __name__ == "__main__":
    main()
