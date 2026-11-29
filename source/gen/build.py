#!/usr/bin/env python3
"""Builds the Prestige Plumbing Werks site into ../out (unminified) from content.py + the homepage."""
import json, re, os, shutil, html
from content import *

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "..", "..", "out")
HOME_SRC = os.path.join(ROOT, "..", "src", "index.html")
TODAY = "2026-11-26"
STAGING = os.environ.get("PPW_STAGING") == "1"          # preview build: noindex everywhere
BASE = os.environ.get("PPW_BASE", "/")                 # where the site is served from (used by 404 only)
HOT = "https://prestigeplumbingwerks.com/wp-content/uploads/2026/11/"
LOCAL_IMG = {  # Prestige's own images: served from /assets/img, live site as fallback
    HOT + "light-logo-v1.png.2603160651116.webp": ("assets/img/web/logo-dark.webp", HOT + "dark-logo-v1.png.2603160651109.webp"),
    HOT + "content-s1-img-1.2603161238083.png": "assets/img/tub-round.png",
    HOT + "values-v1-img-1.2603161236276.png": "assets/img/crew-oval.png",
    HOT + "cropped-values-v1-img-2.2603161239340-270x270.png": "assets/img/favicon.png",
}
U = BIZ["url"]
E = html.escape

home = open(HOME_SRC).read()
BASE_CSS = home[home.index("<style>") + 7: home.index("</style>")]
SPRITE = re.search(r'<svg width="0" height="0".*?</svg>', home, re.S).group(0)

# ------------------------------------------------------------ shared pieces
def title_fit(t):
    t = re.sub(r"\s*\|\s*Prestige Plumbing Werks$", "", t).strip()
    for suffix in (" | Prestige Plumbing Werks", " | Prestige Plumbing", ""):
        if len(t + suffix) <= 60: return t + suffix
    # too long: cut at a natural break (| : ? ( –), then at a word boundary
    for sep in (" | ", ": ", "? ", " (", " – ", " - "):
        if sep in t:
            head = t.split(sep)[0] + ("?" if sep == "? " else "")
            if 20 <= len(head) <= 60:
                return head + (" | Prestige Plumbing" if len(head) <= 40 else "")
    cut = t[:58].rsplit(" ", 1)[0].rstrip(",:;&-–")
    return cut

def business_node():
    return {"@type": "Plumber", "@id": U + "/#business", "name": BIZ["name"], "url": U + "/",
            "telephone": "+1-959-590-8065", "logo": U + "/assets/img/logo.webp", "image": U + "/assets/og-van.jpg",
            "address": {"@type": "PostalAddress", "streetAddress": BIZ["street"], "addressLocality": BIZ["city"],
                        "addressRegion": BIZ["state"], "postalCode": BIZ["zip"], "addressCountry": "US"},
            "areaServed": [{"@type": "City", "name": TOWNS[t]["name"] + ", CT"} for t in TOWN_ORDER],
            "paymentAccepted": "Visa, Mastercard, American Express, Discover, Cash, Check",
            "foundingDate": BIZ["founded"], "hasMap": BIZ["maps"], "sameAs": [BIZ["maps"]] + BIZ["social"],
            "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Plumbing services", "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": SERVICES[k]["name"], "url": U + svc_path(k)}} for k in SVC_ORDER]}}

def graph(path, name, desc, crumbs, extra=(), page_type="WebPage"):
    url = U + path
    nodes = [business_node(),
             {"@type": "WebSite", "@id": U + "/#website", "url": U + "/", "name": BIZ["name"], "publisher": {"@id": U + "/#business"}},
             {"@type": page_type, "@id": url + "#webpage", "url": url, "name": name, "description": desc, "inLanguage": "en-US",
              "isPartOf": {"@id": U + "/#website"}, "about": {"@id": U + "/#business"}, "dateModified": TODAY,
              **({"breadcrumb": {"@id": url + "#breadcrumb"}} if crumbs else {})}]
    if crumbs:
        nodes.append({"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": U + p} for i, (n, p) in enumerate(crumbs)]})
    nodes += list(extra)
    return json.dumps({"@context": "https://schema.org", "@graph": nodes}, ensure_ascii=False, separators=(",", ":"))

def faq_node(faqs):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

def head(path, title, desc, ld, extra_css="", robots="index, follow, max-image-preview:large"):
    assert len(desc) <= 160, (path, len(desc), desc)
    t = title_fit(title)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(t)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{U}{path}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#F5F0EB">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Prestige Plumbing Werks">
<meta property="og:title" content="{E(t)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{U}{path}">
<meta property="og:image" content="{U}/assets/og-van.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="800">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="https://prestigeplumbingwerks.com/wp-content/uploads/2026/11/cropped-values-v1-img-2.2603161239340-270x270.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@200..700&display=swap" rel="stylesheet">
<style>{BASE_CSS}{SHARED_CSS}{extra_css}</style>
<script type="application/ld+json">{ld}</script>
<script>document.documentElement.classList.add("js");window.dataLayer=window.dataLayer||[];</script>
</head>
<body>
<div class="sunlight" aria-hidden="true"><i class="panes"></i><i class="leaves"></i></div><script>(()=>{{const r=document.documentElement;if(matchMedia("(prefers-reduced-motion: reduce)").matches)return;let q=0;const u=()=>{{q=0;const h=r.scrollHeight-innerHeight;r.style.setProperty("--sunp",(h>0?Math.min(1,scrollY/h):0).toFixed(4))}};addEventListener("scroll",()=>{{if(!q)q=requestAnimationFrame(u)}},{{passive:true}});addEventListener("resize",u);addEventListener("load",u);u()}})()</script>
<a class="skip-link" href="#main">Skip to content</a>
'''

NAV = [("Services", "/plumbing-services/"), ("Areas", "/areas-we-serve/"), ("Membership", "/golden-throne-club/"),
       ("Reviews", "/reviews/"), ("About", "/about/"), ("Contact", "/contact-us/")]

def header(cur=""):
    links = "".join(f'<a href="{p}"{" aria-current=\"page\"" if cur.startswith(p) else ""}>{n}</a>' for n, p in NAV)
    mlinks = "".join(f'<a href="{p}">{n}</a>' for n, p in NAV)
    return f'''<header class="top">
  <div class="wrap">
    <a class="badge" href="/" aria-label="Prestige Plumbing Werks home"><img src="{BIZ['logo']}" alt="Prestige Plumbing Werks" width="120" height="42" fetchpriority="high"></a>
    <nav class="main-nav" aria-label="Main">{links}<a class="tel" href="tel:{BIZ['tel']}">{BIZ['phone']}</a></nav>
    <button class="theme-t" type="button" data-theme-toggle aria-label="Switch to night mode" title="Switch to night mode"><svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg><svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M20.5 14.6A8.5 8.5 0 0 1 9.4 3.5a8.5 8.5 0 1 0 11.1 11.1z"/></svg></button>
    <details class="mnav"><summary>Menu</summary><nav aria-label="Mobile">{mlinks}<a href="tel:{BIZ['tel']}">Call {BIZ['phone']}</a><a class="btn btn-dark" href="/#book">Book a plumber</a></nav></details>
  </div>
</header>
'''

def bar(book_href="/#book"):
    return f'''<div class="bar" id="bar" aria-hidden="true">
  <div class="wrap">
    <a class="badge sm" href="/" tabindex="-1"><img src="{BIZ['logo']}" alt="" width="86" height="30"></a>
    <div class="bar-r"><a class="tel" href="tel:{BIZ['tel']}" tabindex="-1">{BIZ['phone']}</a><a class="btn btn-dark" href="{book_href}" tabindex="-1">Book a plumber</a></div>
  </div>
</div>
'''

def footer():
    pop = ["emergency-plumbing", "water-heater-repair", "drain-cleaning", "sewer-services", "well-pumps", "water-treatment"]
    svc = "".join(f'<li><a href="{svc_path(k)}">{SERVICES[k]["name"]}</a></li>' for k in pop) + '<li><a href="/plumbing-services/">All services</a></li>'
    twn = "".join(f'<li><a href="{TOWNS[t]["path"]}">{TOWNS[t]["name"]}</a></li>' for t in TOWN_ORDER)
    return f'''<footer class="site">
  <div class="wrap">
    <div class="f">
      <div>
        <h2 class="f-h">Prestige Plumbing Werks</h2>
        <a class="tel" href="tel:{BIZ['tel']}">{BIZ['phone']}</a>
        <address style="font-style:normal">{BIZ['street']}<br>{BIZ['city']}, {BIZ['state']} {BIZ['zip']}</address>
        <p style="margin-top:8px">Visa, Mastercard, Amex, Discover, cash and check</p>
        <p style="margin-top:8px"><a href="{BIZ['maps']}" target="_blank" rel="noopener">Google</a> · <a href="{BIZ['social'][0]}" target="_blank" rel="noopener">Instagram</a> · <a href="{BIZ['social'][1]}" target="_blank" rel="noopener">Facebook</a></p>
      </div>
      <div><h2 class="f-h">Services</h2><ul>{svc}</ul></div>
      <div><h2 class="f-h">Towns</h2><ul>{twn}</ul></div>
      <div><h2 class="f-h">Company</h2><ul>
        <li><a href="/about/">About</a></li><li><a href="/staff-profiles/">Our Team</a></li><li><a href="/golden-throne-club/">Golden Throne Club</a></li><li><a href="/offers/">Offers</a></li>
        <li><a href="/reviews/">Reviews</a></li><li><a href="/faq/">FAQ</a></li><li><a href="/about/careers/">Careers</a></li>
        <li><a href="/blog/">Blog</a></li><li><a href="/contact-us/">Contact</a></li></ul></div>
    </div>
    <div class="legal">
      <span>© 2026 Prestige Plumbing Werks. All rights reserved.</span>
      <nav aria-label="Legal"><a href="/privacy-policy/">Privacy</a><a href="/terms-conditions/">Terms</a><a href="/privacy-policy/sms-terms/">SMS Terms</a><a href="/site-search/">Search</a><a href="/site-map/">Site map</a></nav>
    </div>
  </div>
</footer>
'''

def crumbs_html(crumbs):
    items = []
    for i, (n, p) in enumerate(crumbs):
        items.append(f'<li><a href="{p}">{E(n)}</a></li>' if i < len(crumbs) - 1 else f'<li aria-current="page">{E(n)}</li>')
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{"".join(items)}</ol></nav>'

def terms_card(title="Every job, every time"):
    icons = ["cash", "shield", "award"]
    rows = "".join(f'<li><span class="k"><img class="ico" src="{IMG}icon-{icons[i]}.webp" alt="" width="28" height="28">{E(a)}</span><span class="v">{E(b)}</span></li>' for i, (a, b) in enumerate(PROMISES))
    return f'''<aside class="order terms" aria-label="Our terms">
  <div class="o-head"><div><b>{E(title)}</b><span>{BIZ['street']}, {BIZ['city']}, CT</span></div></div>
  <ul class="o-lines">{rows}</ul>
  <div class="o-price"><span>Book</span><b>Online in four taps, or call {BIZ['phone']}</b></div>
  <div class="stamp on" aria-hidden="true"><svg viewBox="0 0 120 120" aria-hidden="true"><defs><path id="stTop" d="M 15,60 A 45,45 0 0 1 105,60"/><path id="stBot" d="M 8.5,60 A 51.5,51.5 0 0 0 111.5,60"/><filter id="stInk" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -0.7 1.12" result="m"/><feComposite in="SourceGraphic" in2="m" operator="in"/></filter></defs><g filter="url(#stInk)" fill="currentColor" stroke="currentColor"><circle cx="60" cy="60" r="57" fill="none" stroke-width="3"/><circle cx="60" cy="60" r="41" fill="none" stroke-width="1.2"/><text font-size="9.2" font-weight="700" letter-spacing="1.6" stroke="none"><textPath href="#stTop" startOffset="50%" text-anchor="middle">PRESTIGE PLUMBING</textPath></text><text font-size="9.2" font-weight="700" letter-spacing="1.6" stroke="none"><textPath href="#stBot" startOffset="50%" text-anchor="middle">12-MONTH WARRANTY</textPath></text><circle cx="12" cy="60" r="1.9" stroke="none"/><circle cx="108" cy="60" r="1.9" stroke="none"/><text x="60" y="56" font-size="15" font-weight="800" text-anchor="middle" letter-spacing=".5" stroke="none">NO FIX</text><line x1="40" y1="61.5" x2="80" y2="61.5" stroke-width="1"/><text x="60" y="76" font-size="15" font-weight="800" text-anchor="middle" letter-spacing=".5" stroke="none">NO PAY</text></g></svg></div>
</aside>'''

def hero(crumbs, h1, lede, area="", cta="Book a plumber"):
    href = f"/?area={area}#book" if area else "/#book"
    return f'''<section class="page-hero">
  <div class="wrap">
    <div>
      {crumbs_html(crumbs)}
      <h1 class="ph">{E(h1)}</h1>
      <p class="ph-lede">{E(lede)}</p>
      <div class="ph-ctas"><a class="btn btn-dark" href="{href}">{E(cta)}</a><a class="btn btn-line" href="tel:{BIZ['tel']}"><svg><use href="#i-phone"/></svg>{BIZ['phone']}</a></div>
    </div>
    {terms_card()}
  </div>
</section>
'''

def faq_html(faqs, title="Common questions", more=True):
    d = "".join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faqs)
    return f'''<section class="faq sec" aria-labelledby="faqT"><div class="wrap">
  <h2 class="h2" id="faqT">{E(title)}</h2><div class="faq-list">{d}</div>{'<a class="more" href="/faq/">More answers</a>' if more else ''}
</div></section>'''

def cta_band(area=""):
    href = f"/?area={area}#book" if area else "/#book"
    return f'''<section class="sec"><div class="wrap"><div class="cta-band rv">
  <div><h2 class="h2">Book in four taps.</h2><p>You'll see a flat price before any work starts. If the visit doesn't fix it, you don't pay for it.</p></div>
  <div class="ph-ctas"><a class="btn btn-light" href="{href}">Book a plumber</a><a class="btn btn-line-light" href="tel:{BIZ['tel']}"><svg><use href="#i-phone"/></svg>{BIZ['phone']}</a></div>
</div></div></section>'''

def cards(keys, title="Related services"):
    c = "".join(f'<a class="card" href="{svc_path(k)}"><b>{E(SERVICES[k]["name"])}</b><span>{E(SERVICES[k]["lede"])}</span><i>View service</i></a>' for k in keys)
    return f'<section class="sec"><div class="wrap"><h2 class="h2">{E(title)}</h2><div class="cards">{c}</div></div></section>'

def town_links(title, pairs):
    l = "".join(f'<a href="{p}">{E(n)}</a>' for n, p in pairs)
    return f'<section class="sec"><div class="wrap split"><h2 class="h2">{E(title)}</h2><div class="pills">{l}</div></div></section>'

NOINDEX = set()
def page(path, title, desc, ld, body, cur="", book="/#book", robots=None):
    if robots: NOINDEX.add(path)
    return head(path, title, desc, ld, robots=robots or "index, follow, max-image-preview:large") + header(cur) + bar(book) + f'<main id="main">{body}</main>\n' + footer() + SPRITE + INNER_JS + "\n</body>\n</html>\n"

THEME_BOOT = '<script>(function(){var t;try{t=localStorage.getItem("ppw-theme")}catch(e){}if(t!=="day"&&t!=="night"){var h=new Date().getHours();t=(h>=19||h<6)?"night":"day"}document.documentElement.setAttribute("data-theme",t);var m=document.querySelector(\'meta[name="theme-color"]\');if(m)m.content=t==="night"?"#15181C":"#F5F0EB"})();</script>'
THEME_JS = '<script>(function(){var r=document.documentElement,b=document.querySelectorAll("[data-theme-toggle]");\nfunction label(){var n=r.getAttribute("data-theme")==="night";b.forEach(function(x){var l=n?"Switch to day mode":"Switch to night mode";x.setAttribute("aria-label",l);x.title=l;x.setAttribute("aria-pressed",n)});var m=document.querySelector(\'meta[name="theme-color"]\');if(m)m.content=n?"#15181C":"#F5F0EB"}\nfunction set(t){r.classList.add("theme-anim");r.setAttribute("data-theme",t);try{localStorage.setItem("ppw-theme",t)}catch(e){}label();setTimeout(function(){r.classList.remove("theme-anim")},700);if(window.dataLayer)dataLayer.push({event:"theme_toggle",theme:t})}\nb.forEach(function(x){x.addEventListener("click",function(){set(r.getAttribute("data-theme")==="night"?"day":"night")})});label();})();</script>'

def finalize(path, h):
    """Local images with live-site fallback, relative links (works on any host or subfolder), staging noindex."""
    h = h.replace("<head>", "<head>\n" + THEME_BOOT, 1)
    h = h.replace("</body>", THEME_JS + "\n</body>", 1)
    for hot, loc in LOCAL_IMG.items():
        loc, fb = loc if isinstance(loc, tuple) else (loc, hot)
        h = re.sub(r'<img([^>]*?) src="' + re.escape(hot) + '"',
                   lambda m: f'<img{m.group(1)} src="/{loc}" data-fb="{fb}" onerror="ppwImg(this)"', h)
        h = h.replace(f'href="{hot}"', f'href="/{loc}"')
    # night mode: a light-logo twin next to every dark logo (CSS shows one or the other)
    def _twin(m):
        a, z = m.group(1), m.group(2)
        lightfb = HOT + "light-logo-v1.png.2603160651116.webp"
        darkfb = HOT + "dark-logo-v1.png.2603160651109.webp"
        z_night = z.replace(darkfb, lightfb).replace(' fetchpriority="high"', '')
        return (f'<img class="logo-day"{a}src="/assets/img/web/logo-dark.webp"{z}>'
                f'<img class="logo-night"{a}src="/assets/img/logo.webp" loading="lazy"{z_night}>')
    h = re.sub(r'<img([^>]*?)src="/assets/img/web/logo-dark[.]webp"([^>]*)>', _twin, h)
    if 'ppwImg(' in h:
        h = h.replace("</head>", '<script>function ppwImg(i){if(i.dataset.fb){i.src=i.dataset.fb;i.removeAttribute("data-fb")}else{var a=i.closest(".art,.badge");(a||i).style.visibility="hidden"}}</script>\n</head>', 1)
    depth = 0 if path.endswith(".html") else len([x for x in path.split("/") if x])
    prefix = "../" * depth or "./"
    h = re.sub(r'((?:href|src|action)=")/(?!/)', lambda m: m.group(1) + prefix, h)
    h = h.replace("url(/assets/", "url(" + prefix + "assets/")
    h = re.sub(r'(srcset=")([^"]+)"', lambda m: m.group(1) + ", ".join(prefix + x.strip().lstrip("/") if x.strip().startswith("/") else x.strip() for x in m.group(2).split(",")) + '"', h)
    if STAGING:
        h = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, nofollow">', h)
    return h

def write(path, content):
    content = finalize(path, content)
    fp = os.path.join(OUT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(OUT, path.lstrip("/"))
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w").write(content)
    BUILT.append(path)


IMG = "/assets/img/web/"
GROUP_IMG = {"Emergency": "tech-van", "Hot water": "tech-portrait", "Drains": "tub", "Outside & main line": "tech-van",
             "Pipes & leaks": "tech-portrait", "Kitchen & bath": "faucet", "Basement & well": "tech-van", "Whole home": "tub"}
ALT = {"tech-van": "A Prestige plumber loading gear from a stocked service van",
       "tech-portrait": "A Prestige Plumbing Werks plumber",
       "tub": "A copper soaking tub in a sunlit bathroom",
       "faucet": "A kitchen faucet over a granite countertop"}

def round_img(name):
    h = 539 if name == "tub" else 520
    return f'<div class="art round-img"><img src="{IMG}{name}.webp" alt="{ALT[name]}" width="520" height="{h}" loading="lazy" decoding="async" data-par="0,-8,1"></div>'

def wide_fig(kind, title, sub):
    if kind == "van":
        img = f'<img src="{IMG}van-woods-1400.webp" srcset="{IMG}van-woods-800.webp 800w, {IMG}van-woods-1400.webp 1400w" sizes="(max-width:1300px) 100vw, 1240px" alt="A Prestige Plumbing Werks van parked on a wooded road" width="1400" height="849" loading="lazy" decoding="async" data-par="-5,-4,1.16">'
    else:
        img = f'<img src="{IMG}shop-1600.webp" srcset="{IMG}shop-800.webp 800w, {IMG}shop-1600.webp 1600w" sizes="(max-width:1300px) 100vw, 1240px" alt="The Prestige Plumbing Werks shop and vans at 256 Spielman Highway, Burlington" width="1600" height="525" loading="lazy" decoding="async" data-par="0,-6,1.16">'
    return f'<section class="road sec {kind}-fig" aria-label="{E(title)}"><div class="wrap"><figure>{img}<figcaption><b>{E(title)}</b><span>{E(sub)}</span></figcaption></figure></div></section>'

# ------------------------------------------------------------ CSS + JS for inner pages
SHARED_CSS = r'''
.top nav.main-nav a[aria-current]{color:var(--ink);font-weight:600}
.mnav{display:none;position:relative}
.mnav summary{list-style:none;cursor:pointer;font-weight:600;padding:12px 18px;border-radius:999px;box-shadow:inset 0 0 0 1.5px var(--ink)}
.mnav summary::-webkit-details-marker{display:none}
.mnav nav{position:absolute;right:0;top:calc(100% + 10px);z-index:60;background:var(--paper);border-radius:20px;padding:12px;min-width:240px;display:grid;gap:2px;box-shadow:0 0 0 1px var(--rule),0 30px 60px -30px rgba(0,0,0,.35)}
.mnav nav a{padding:12px 14px;border-radius:12px;text-decoration:none;font-size:17px}
.mnav nav a:hover{background:var(--sky)}
.mnav nav .btn{margin-top:6px;color:#fff}
@media (max-width:1100px){.top nav.main-nav a:not(.tel){display:none}}
@media (max-width:1100px){.mnav{display:block}}
@media (max-width:640px){.top nav.main-nav{display:none}}
'''

INNER_CSS = r'''
.page-hero{position:relative;overflow:hidden;margin-top:-106px;padding:150px 0 var(--sp)}
.page-hero .wrap{position:relative;z-index:2;display:grid;grid-template-columns:1.35fr 1fr;gap:72px;align-items:start}
.crumbs ol{list-style:none;display:flex;flex-wrap:wrap;gap:6px;font-size:15px;color:var(--stone);margin-bottom:22px}
.crumbs li+li::before{content:"/";margin-right:6px;color:var(--rule)}
.crumbs a{color:var(--stone);text-decoration:none}.crumbs a:hover{color:var(--ink);text-decoration:underline}
h1.ph{font-weight:300;font-size:clamp(42px,5.6vw,84px);line-height:.98;letter-spacing:-.04em;text-wrap:balance}
.ph-lede{font-size:21px;font-weight:350;color:var(--stone);margin:24px 0 36px;max-width:40ch;text-wrap:pretty}
.ph-ctas{display:flex;gap:12px;flex-wrap:wrap}
.js h1.ph{animation:rise 1s cubic-bezier(.2,.7,.2,1) both}
.js .ph-lede{animation:rise 1s .12s cubic-bezier(.2,.7,.2,1) both}
.js .ph-ctas{animation:rise 1s .2s cubic-bezier(.2,.7,.2,1) both}
.js .page-hero .order{animation:settle 1.1s .3s cubic-bezier(.2,.8,.2,1) both}
.terms .o-lines li{grid-template-columns:130px 1fr;min-height:0;align-items:start}
.terms .o-lines .v{font-weight:400;font-size:15.5px;color:var(--stone)}
.terms .o-lines .k{color:var(--ink);font-weight:600;font-size:15.5px}
.terms .o-price b{font-size:16px}
.terms .stamp{bottom:auto;top:24px;right:24px;width:84px;height:84px;font-size:11px}
.terms .o-head{padding-right:100px;min-height:92px}
.sec{padding:var(--sp) 0 0}
.split{display:grid;grid-template-columns:1fr 1.6fr;gap:64px;align-items:start}
.prose p{font-size:19px;max-width:64ch;color:#3b3936;margin-bottom:18px;text-wrap:pretty}
.prose p:first-child{font-size:22px;font-weight:350;color:var(--ink)}
.signs{list-style:none;display:grid;grid-template-columns:1fr 1fr;gap:0 32px;border-top:1px solid var(--rule)}
.signs li{padding:16px 0 16px 28px;border-bottom:1px solid var(--rule);position:relative;font-size:18px}
.signs li::before{content:"";position:absolute;left:4px;top:25px;width:9px;height:9px;border-radius:50%;background:var(--crimson)}
.steps{list-style:none;counter-reset:s;display:grid;grid-template-columns:repeat(4,1fr);gap:20px}
.steps li{counter-increment:s;background:var(--paper);border-radius:var(--r-md);padding:26px 24px;box-shadow:0 0 0 1px var(--rule)}
.steps li::before{content:counter(s);display:grid;place-items:center;width:36px;height:36px;border-radius:50%;background:var(--ink);color:#fff;font-weight:600;font-size:15px;margin-bottom:18px}
.steps b{display:block;font-size:20px;font-weight:500;margin-bottom:8px}
.steps span{color:var(--stone);font-size:16px}
.sec .h2{margin-bottom:40px;text-wrap:balance}
.split .h2{margin-bottom:0}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.card{display:flex;flex-direction:column;gap:10px;background:var(--paper);border-radius:var(--r-md);padding:28px;text-decoration:none;box-shadow:0 0 0 1px var(--rule);transition:transform .2s,box-shadow .2s}
.card:hover{transform:translateY(-3px);box-shadow:0 0 0 1px var(--rule),0 24px 40px -28px rgba(0,0,0,.3)}
.card b{font-size:22px;font-weight:500;letter-spacing:-.01em}
.card span{color:var(--stone);font-size:16px;flex:1}
.card i{font-style:normal;font-weight:600;color:var(--crimson);font-size:15px}
.pills{display:flex;flex-wrap:wrap;gap:10px}
.pills a{padding:12px 20px;border-radius:999px;background:var(--paper);box-shadow:inset 0 0 0 1.5px var(--rule);text-decoration:none;font-size:17px}
.pills a:hover{box-shadow:inset 0 0 0 1.5px var(--ink)}
.cta-band{background:linear-gradient(160deg,#8a1414,var(--crimson) 45%,var(--oxide));color:#fff;border-radius:var(--r-lg);padding:64px;display:flex;justify-content:space-between;align-items:center;gap:40px;flex-wrap:wrap}
.cta-band .h2{margin-bottom:12px;color:#fff}
.cta-band p{color:#f0d6d6;max-width:44ch}
.btn-light{background:var(--bone);color:var(--crimson)}.btn-light:hover{background:#fff}
.btn-line-light{box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.8);color:#fff}.btn-line-light:hover{background:rgba(255,255,255,.1)}
.groups{border-top:1.5px solid var(--ink)}
.grp{display:grid;grid-template-columns:minmax(200px,1fr) 2.2fr;gap:32px;padding:28px 0;border-bottom:1px solid var(--rule);align-items:baseline}
.grp h2{font-size:24px;font-weight:500;letter-spacing:-.01em}
.grp ul{list-style:none;display:grid;grid-template-columns:1fr 1fr;gap:10px 32px}
.grp a{text-decoration:none;font-size:19px}.grp a:hover{color:var(--crimson)}
.grp small{display:block;color:var(--stone);font-size:14.5px;margin-top:2px}
.reviews-wall{columns:3;column-gap:24px}
.info{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.info>div{background:var(--paper);border-radius:var(--r-md);padding:28px;box-shadow:0 0 0 1px var(--rule)}
.info h2{font-size:15px;font-weight:600;color:var(--stone);margin-bottom:10px}
.info p,.info a{font-size:21px;font-weight:400}
.sitemap-cols{columns:3;column-gap:40px}
.sitemap-cols section{break-inside:avoid;margin-bottom:36px}
.sitemap-cols h2{font-size:20px;font-weight:600;margin-bottom:10px}
.sitemap-cols ul{list-style:none;display:grid;gap:6px}
.lower-grid{display:grid;grid-template-columns:1fr 1fr;gap:28px}
.coupon .c-h{font-size:22px;font-weight:600;margin-top:8px}
.coupon .btn{align-self:flex-start}
.grp-p{color:var(--stone);font-size:17px;max-width:60ch}
.grp h2 a{text-decoration:none}.grp h2 a:hover{color:var(--crimson)}
.steps.values{grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}
.steps.values li::before{display:none}
.word figcaption{margin-top:16px;font-size:15px;color:var(--stone)}
.word figcaption b{color:var(--ink);font-weight:600}
.word.dark figcaption{color:#b9c9d9}.word.dark figcaption b{color:#fff}
.top .mnav nav{display:grid;gap:2px}
.top .mnav nav a{display:block;color:var(--ink)}
.top .mnav nav a.btn{display:flex;color:#fff}
.sitemap-cols a{text-decoration:none}.sitemap-cols a:hover{color:var(--crimson);text-decoration:underline}
main>.sec:last-child{padding-bottom:var(--sp)}
.terms .o-lines .k{display:flex;align-items:center;gap:10px}
.terms .ico{width:26px;height:26px;flex:0 0 26px}
.split-media{display:grid;gap:40px;align-content:start}
.round-img{max-width:300px}
.round-img img{width:100%;height:auto}
.road.sec{padding-bottom:0}
.road .wrap{padding-top:0}
.shop-fig figure{height:min(520px,42vw)}
.van-fig figure{height:min(600px,52vw)}
.van-fig img{object-position:60% 60%}
.cta-band{position:relative;overflow:hidden;isolation:isolate}
.cta-band::before{content:"";position:absolute;inset:0;z-index:-1;background:url(/assets/img/web/shop-1600.webp) center/cover;mix-blend-mode:luminosity;opacity:.22}
@media (max-width:1100px){.split-media{grid-template-columns:1fr auto;align-items:end}.round-img{max-width:200px}}
@media (max-width:640px){.split-media{grid-template-columns:1fr;gap:24px}.round-img{max-width:220px}.shop-fig figure{height:360px}.van-fig figure{height:420px}}

@media (max-width:1100px){
  .page-hero .wrap,.split{grid-template-columns:1fr;gap:40px}
  .page-hero .order{max-width:520px}
  .steps{grid-template-columns:1fr 1fr}
  .cards,.info{grid-template-columns:1fr 1fr}
  .reviews-wall,.sitemap-cols{columns:2}
}
@media (max-width:640px){
  .lower-grid{grid-template-columns:1fr}
  .page-hero{padding-top:130px}
  .signs,.steps,.cards,.info,.grp ul{grid-template-columns:1fr}
  .grp{grid-template-columns:1fr;gap:14px}
  .reviews-wall,.sitemap-cols{columns:1}
  .cta-band{padding:40px 26px;border-radius:24px}
  .terms .o-lines li{grid-template-columns:1fr;gap:2px}
}
'''
SHARED_CSS = SHARED_CSS + INNER_CSS + r'''
/* ---------- logo: real dark logo, no pill ---------- */
.badge{background:none;padding:0;border-radius:0}
.badge img{height:46px;width:auto}
.badge.sm{padding:0}.badge.sm img{height:34px}
/* ---------- FAQ: heading beside the list, no dead space ---------- */
.faq .wrap{display:grid;grid-template-columns:minmax(260px,1fr) 1.7fr;column-gap:72px;align-items:start}
.faq .h2{grid-column:1;grid-row:1;margin:0}
.faq .faq-list{grid-column:2;grid-row:1 / span 2;margin-top:0;max-width:none;border-top:1px solid var(--rule)}
.faq .more{grid-column:1;grid-row:2;align-self:start;margin-top:24px}
/* ---------- reviews: even grid, equal heights ---------- */
.wall,.reviews-wall{columns:auto;display:grid;grid-template-columns:repeat(4,1fr);gap:20px}
.word{margin:0;display:flex;flex-direction:column;justify-content:space-between;min-height:200px;break-inside:auto}
.word p,.word.big p{font-size:21px;line-height:1.3}
.more-links{margin-top:36px}
.words .crew-row{margin-bottom:56px}
/* ---------- slim hero (blog, team, legal) ---------- */
.page-hero.slim{padding-bottom:calc(var(--sp) * .55)}
.page-hero.slim .wrap{grid-template-columns:1fr;max-width:var(--wrap)}
.page-hero.slim h1.ph{max-width:22ch}
.post-meta{margin-top:18px;color:var(--stone);font-size:16px}
/* ---------- blog ---------- */
.post-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:28px}
.post-card{display:flex;flex-direction:column;gap:10px;text-decoration:none}
.pc-img{border-radius:var(--r-md);overflow:hidden;aspect-ratio:16/10;background:var(--sky);margin-bottom:8px}
.pc-img img{width:100%;height:100%;object-fit:cover;transition:transform .5s cubic-bezier(.2,.7,.2,1)}
.post-card:hover .pc-img img{transform:scale(1.04)}
.post-card time{font-size:14px;color:var(--stone)}
.post-card b{font-size:21px;font-weight:500;line-height:1.2;letter-spacing:-.01em;text-wrap:balance}
.post-card span{font-size:15.5px;color:var(--stone);display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.post-card:hover b{color:var(--crimson)}
.post-body{padding-top:0}
.post-fig{border-radius:var(--r-lg);overflow:hidden;max-width:1000px;margin:0 auto 64px;aspect-ratio:16/8.4;background:var(--sky)}
.post-fig img{width:100%;height:100%;object-fit:cover}
.article{max-width:720px;margin:0 auto;font-size:19px;line-height:1.7;color:#33312e}
.article p{margin-bottom:20px;text-wrap:pretty}
.article h2{font-size:30px;font-weight:400;letter-spacing:-.02em;line-height:1.15;color:var(--ink);margin:48px 0 16px}
.article h3{font-size:22px;font-weight:500;margin:32px 0 12px;color:var(--ink)}
.article ul,.article ol{margin:0 0 20px 24px}
.article li{margin-bottom:8px}
.article a{color:var(--crimson)}
.article strong{color:var(--ink);font-weight:600}
.article.legal{font-size:17px}
.article.legal h2{font-size:24px;margin-top:40px}
/* ---------- team ---------- */
.team-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:36px 28px}
.team-card{text-decoration:none;display:flex;flex-direction:column;gap:4px}
.tc-img{border-radius:var(--r-md);overflow:hidden;aspect-ratio:1;background:var(--sky);margin-bottom:14px}
.tc-img img{width:100%;height:100%;object-fit:cover;object-position:50% 25%;transition:transform .5s cubic-bezier(.2,.7,.2,1)}
.team-card:hover .tc-img img{transform:scale(1.04)}
.team-card b{font-size:22px;font-weight:500;letter-spacing:-.01em}
.team-card span{color:var(--stone);font-size:16px}
.person{display:grid;grid-template-columns:minmax(260px,420px) 1fr;gap:72px;align-items:start}
.person-img{border-radius:var(--r-lg);overflow:hidden;aspect-ratio:1;background:var(--sky)}
.person-img img{width:100%;height:100%;object-fit:cover;object-position:50% 25%}
.person .tagline{font-size:clamp(28px,2.6vw,38px);margin-bottom:24px}
/* ---------- careers ---------- */
.careers{display:grid;grid-template-columns:1.6fr 1fr;gap:72px;align-items:center}
.career-blocks{display:grid;gap:48px}
.career-block .h2{margin-bottom:14px}
.career-block p{font-size:19px;color:#3b3936;max-width:56ch}
.careers .round-img{justify-self:end;max-width:340px}
/* ---------- search ---------- */
.search{margin-top:28px;max-width:640px}
.search .in{font-size:20px;padding:18px 22px}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.results{list-style:none;display:grid;gap:4px;max-width:820px}
.results a{display:block;padding:18px 0;border-bottom:1px solid var(--rule);text-decoration:none}
.results b{display:block;font-size:20px;font-weight:500}
.results span{color:var(--stone);font-size:15.5px}
.results a:hover b{color:var(--crimson)}
.results .none{color:var(--stone);padding:18px 0}
@media (max-width:1100px){
  .faq .wrap{grid-template-columns:1fr}
  .faq .h2,.faq .faq-list,.faq .more{grid-column:1;grid-row:auto}
  .faq .faq-list{margin-top:32px}
  .wall,.reviews-wall{grid-template-columns:repeat(2,1fr)}
  .post-grid,.team-grid{grid-template-columns:repeat(2,1fr)}
  .person,.careers{grid-template-columns:1fr;gap:40px}
  .person-img{max-width:420px}
  .careers .round-img{justify-self:start;max-width:240px}
}
@media (max-width:640px){
  .wall,.reviews-wall,.post-grid{grid-template-columns:1fr}
  .team-grid{grid-template-columns:1fr 1fr;gap:24px 16px}
  .team-card b{font-size:18px}
  .word{min-height:0}
  .badge img{height:38px}
}

/* ---------- phones: tighter rhythm so the scroll flows ---------- */
@media (max-width:640px){
  :root{--sp:56px}
  .desk{padding-top:120px;padding-bottom:var(--sp)}
  .stepline{margin-bottom:10px}
  .q-sub{font-size:18px;margin:16px 0 28px}
  .page-hero{padding-top:120px;padding-bottom:var(--sp)}
  .page-hero.slim{padding-bottom:28px}
  .ph-lede{font-size:18px;margin:16px 0 26px}
  .crumbs ol{margin-bottom:14px}
  .tiles{gap:10px}
  .order-col{margin-top:8px}
  .o-note{margin-top:14px}
  .promises{padding:var(--sp) 0}
  .promises .wrap{gap:0}
  .promises .art-round{max-width:190px;margin-bottom:8px}
  .promise{margin-top:18px;padding-top:18px}
  .promise .p-h{margin-bottom:8px}
  .index .wrap{gap:28px}
  .az a{padding:10px 0}
  .words .crew-row{margin-bottom:28px;gap:24px}
  .crew-row .art-oval{max-width:230px;justify-self:start}
  .wall,.reviews-wall{gap:12px}
  .word{padding:22px}
  .word p,.word.big p{font-size:19px}
  .more-links{gap:10px 22px;margin-top:22px;font-size:16px}
  .club-in{padding:36px 24px;gap:28px}
  .club .cost{margin-top:16px}
  .club .btn{margin-top:22px}
  .lower{padding-top:12px}
  .lower .wrap{gap:12px}
  .coupon{padding:24px}
  .faq-list{margin-top:20px}
  .faq summary{padding:18px 36px 18px 0;font-size:18px}
  .faq .more{margin-top:16px}
  .road figure{height:360px}
  .area p.sentence{font-size:28px}
  .sec .h2{margin-bottom:24px}
  .split{gap:24px}
  .split-media{gap:20px}
  .round-img{max-width:190px}
  .signs li{padding:12px 0 12px 26px;font-size:17px}
  .signs li::before{top:20px}
  .steps{gap:12px}
  .steps li{padding:20px}
  .cards{gap:12px}
  .card{padding:22px}
  .cta-band{padding:32px 22px;gap:22px}
  .post-grid{gap:28px}
  .post-fig{margin-bottom:32px;border-radius:20px}
  .article{font-size:17.5px}
  .article h2{font-size:25px;margin:34px 0 12px}
  .person{gap:28px}
  .person-img{max-width:300px}
  .careers{gap:28px}
  footer.site{padding:44px 0 28px}
  .f{gap:28px}
  .legal{margin-top:32px}
  .js .rv{transform:translateY(14px);transition-duration:.6s}
  .desk:not(.started) .order-col{display:none}
  .perks{grid-template-columns:1fr 1fr}
  .perks li{padding:16px}
  .perks b{font-size:20px}
  .perks span{font-size:13.5px}
  .f{grid-template-columns:1fr 1fr;gap:28px 20px}
  .f>div:first-child{grid-column:1 / -1}
  .legal nav{flex-wrap:wrap;gap:10px 18px}
}
/* ================= NIGHT MODE: the same home after dark =================
   Night sky   #101722  top of page      Wall   #15181C   page
   Linen       #1D2126  cards, order     Ink    #ECE6DE   text
   Stone       #A8A198  secondary        Rule   #2F343A
   Lamp crimson #E4716B text accents (brand crimson stays on deep panels)
   Pipeline Blue #8EBEEF  moonlight */
.theme-t{width:46px;height:46px;border-radius:50%;display:grid;place-items:center;flex:0 0 46px;box-shadow:inset 0 0 0 1.5px var(--rule);color:var(--ink);background:transparent;transition:box-shadow .2s,background .2s}
.theme-t:hover{box-shadow:inset 0 0 0 1.5px var(--ink)}
.theme-t svg{width:20px;height:20px;grid-area:1/1;transition:opacity .35s,transform .5s cubic-bezier(.2,.8,.2,1)}
.theme-t .moon{opacity:1;transform:none}.theme-t .sun{opacity:0;transform:rotate(-90deg) scale(.6)}
html[data-theme=night] .theme-t .moon{opacity:0;transform:rotate(90deg) scale(.6)}
html[data-theme=night] .theme-t .sun{opacity:1;transform:none}
.top .wrap{gap:18px}
.top .theme-t{margin-left:auto;margin-right:-4px}
.top nav.main-nav + .theme-t{margin-left:0}
.logo-night{display:none!important}
html[data-theme=night] .logo-day{display:none!important}
html[data-theme=night] .logo-night{display:inline-block!important}
html.theme-anim,html.theme-anim body,html.theme-anim body *{transition:background-color .6s ease,color .6s ease,border-color .6s ease,box-shadow .6s ease,fill .6s ease!important}

html[data-theme=night]{color-scheme:dark;
  --bone:#15181C;--paper:#1D2126;--ink:#ECE6DE;--stone:#A8A198;--rule:#2F343A;--sky:#18202B;--sage:#8EBEEF;
  --spruce:#ECE6DE;--spruce-2:#ffffff;--spruce-lt:#1E2833;--crimson:#E4716B;--brass:#E4716B}
html[data-theme=night] body{background:
  url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 .8 0 0 0 0 .8 0 0 0 0 .85 0 0 0 .035 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E"),
  linear-gradient(180deg,#0F1622 0%,#131A23 300px,var(--bone) 720px)}
/* the promises band fades in and out of the page instead of starting on a hard edge */
.promises{background:linear-gradient(180deg,rgba(228,238,249,0) 0%,rgba(228,238,249,.6) 22%,rgba(228,238,249,.85) 50%,rgba(228,238,249,.6) 78%,rgba(228,238,249,0) 100%)}
/* daylight: same soft window panes as the night, in warm sunlight instead of moonlight */
html:not([data-theme=night]) .sunlight{mix-blend-mode:soft-light;opacity:1}
html:not([data-theme=night]) .sunlight .panes{filter:blur(10px);background:
  linear-gradient(90deg,rgba(255,246,228,.8) 0 31%,transparent 31% 33.5%,rgba(255,246,228,.8) 33.5% 64%,transparent 64% 66.5%,rgba(255,246,228,.8) 66.5%);
  -webkit-mask-image:none;mask-image:none}
html:not([data-theme=night]) .sunlight .leaves{opacity:0}
/* solid-color panels and photos sit above the window light so they keep their true color */
.club-in,.cta-band,.road figure,.word.dark,.btn-ox{position:relative;z-index:46}
/* moonlight through the window instead of sun: cool light patches, screen blend */
html[data-theme=night] .sunlight{mix-blend-mode:screen;opacity:.85}
html[data-theme=night] .sunlight .panes{filter:blur(10px);background:
  linear-gradient(90deg,rgba(150,185,235,.075) 0 31%,transparent 31% 33.5%,rgba(150,185,235,.075) 33.5% 64%,transparent 64% 66.5%,rgba(150,185,235,.075) 66.5%)}
html[data-theme=night] .sunlight .leaves{opacity:0}
/* surfaces */
html[data-theme=night] .tile{background:rgba(29,33,38,.72);box-shadow:0 1px 0 rgba(255,255,255,.04) inset,0 0 0 1px var(--rule),0 18px 40px -30px rgba(0,0,0,.6)}
html[data-theme=night] .tile:hover{background:rgba(36,41,47,.92)}
html[data-theme=night] .tile[aria-pressed="true"]{background:var(--ink);color:#15181C}
html[data-theme=night] .tile[aria-pressed="true"] small{color:#55514c}
html[data-theme=night] .tile.urgent b{color:#F08A84}
html[data-theme=night] .chip,html[data-theme=night] .when,html[data-theme=night] .in,html[data-theme=night] .coupon{background:rgba(29,33,38,.85)}
html[data-theme=night] .chip[aria-pressed="true"]{background:var(--ink);color:#15181C}
html[data-theme=night] .order{box-shadow:0 0 0 1px var(--rule),0 40px 70px -40px rgba(0,0,0,.8)}
html[data-theme=night] .o-head,html[data-theme=night] .o-price{border-color:var(--ink)}
html[data-theme=night] .stamp{mix-blend-mode:normal}
html[data-theme=night] .promises{background:linear-gradient(180deg,rgba(22,30,41,0) 0%,rgba(22,30,41,.55) 22%,rgba(22,30,41,.8) 50%,rgba(22,30,41,.55) 78%,rgba(22,30,41,0) 100%)}
html[data-theme=night] .promise{border-top-color:rgba(236,230,222,.16)}
html[data-theme=night] .word{background:var(--paper);box-shadow:0 0 0 1px var(--rule)}
html[data-theme=night] .word.dark{background:#252B33;color:var(--ink)}
html[data-theme=night] .word.dark footer,html[data-theme=night] .word.dark figcaption{color:#9fb6cc}
html[data-theme=night] .word.dark footer b,html[data-theme=night] .word.dark figcaption b{color:#fff}
html[data-theme=night] .club-in,html[data-theme=night] .cta-band{background:linear-gradient(160deg,#5c0b0b,#4a0808 50%,#320505)}
html[data-theme=night] .perks li{background:#470909}
html[data-theme=night] .club-in{color:#F5F0EB}
html[data-theme=night] .club .cost span{color:#e7c9c9}
html[data-theme=night] .club .btn,html[data-theme=night] .btn-light{background:#F1EAE2;color:#7a0d0d}
html[data-theme=night] .btn-ox{background:#A3221D;color:#fff}
html[data-theme=night] .btn-dark{background:var(--ink);color:#15181C}
html[data-theme=night] .btn-dark:hover{background:#fff}
html[data-theme=night] .bar{background:rgba(21,24,28,.84);box-shadow:0 1px 0 var(--rule)}
html[data-theme=night] .prose p,html[data-theme=night] .career-block p{color:#CFC8BF}
html[data-theme=night] .prose p:first-child{color:var(--ink)}
html[data-theme=night] .article{color:#D3CCC3}
html[data-theme=night] .steps li::before{background:var(--ink);color:#15181C}
html[data-theme=night] .faq summary::after{border-color:var(--ink)}
html[data-theme=night] .road figure{background-color:#0d1014}
html[data-theme=night] .pc-img,html[data-theme=night] .tc-img,html[data-theme=night] .person-img,html[data-theme=night] .post-fig{background:#1E2631}
html[data-theme=night] .area p.sentence a{text-decoration-color:rgba(142,190,239,.55)}
html[data-theme=night] .tile svg,html[data-theme=night] .when svg{color:#8EBEEF}
html[data-theme=night] .mnav summary{box-shadow:inset 0 0 0 1.5px var(--ink)}
html[data-theme=night] .warn{background:#3a1a1a;color:#F3C4C0}
html[data-theme=night] .skip-link{background:var(--ink);color:#15181C}
html[data-theme=night] .art img,html[data-theme=night] .road img,html[data-theme=night] .pc-img img,html[data-theme=night] .tc-img img,html[data-theme=night] .person-img img{filter:brightness(.92)}
 /* ambient motion: very soft, slow, compositor-only (individual scale/translate props compose with the parallax transform) */ @keyframes ppwFloat{from{translate:0 0;scale:1}to{translate:0 -7px;scale:1.018}} @keyframes ppwDrift{from{scale:1}to{scale:1.06}} @media (prefers-reduced-motion:no-preference){.art{animation:ppwFloat 6.5s ease-in-out infinite alternate}.art-oval,.split-media .art{animation-delay:-2.2s}.road img,.pc-img img,.tc-img img,.person-img img,.post-fig img{animation:ppwDrift 14s ease-in-out infinite alternate}.post-card:nth-child(3n+2) .pc-img img,.team-card:nth-child(3n+2) .tc-img img{animation-delay:-4.5s}.post-card:nth-child(3n) .pc-img img,.team-card:nth-child(3n) .tc-img img{animation-delay:-9s}}  /* parallax */ [data-par]{will-change:transform;transform:translate3d(0,0,0) scale(var(--s,1));backface-visibility:hidden} @keyframes ppwPar{from{transform:translate3d(calc(var(--px) * 1%),calc(var(--py) * 1%),0) scale(var(--s))}to{transform:translate3d(calc(var(--px) * -1%),calc(var(--py) * -1%),0) scale(var(--s))}} .road figure{transform:translateZ(0);-webkit-mask-image:-webkit-radial-gradient(white,black);background-color:#2a2f33} .road img{width:100%;height:100%;object-fit:cover}  .stamp{border:0!important;border-radius:0;display:block;font-family:inherit;width:104px;height:104px} .stamp::before{display:none} .stamp svg{display:block;width:100%;height:100%;overflow:visible}.stamp.on{opacity:1}.stamp{mix-blend-mode:multiply} .stamp text{font-family:"Hanken Grotesk",system-ui,sans-serif} .order .stamp{right:26px;bottom:62px} .terms .stamp{width:92px;height:92px;top:22px;right:22px} @media (max-width:640px){.order .stamp{width:84px;height:84px;right:22px;bottom:92px}.terms .stamp{width:78px;height:78px}} 
/* ---------- standalone images sit centered on phones and tablets ---------- */
@media (max-width:1100px){
  .person-img,.careers .round-img{justify-self:center;margin-inline:auto}
  .promises .art-round,.crew-row .art-oval{justify-self:center;margin-inline:auto}
  .crew-row .art-oval{max-width:340px}
}
@media (max-width:640px){
  .crew-row .art-oval{justify-self:center;margin-inline:auto;max-width:260px}
  .split-media{justify-items:stretch}
  .split-media .round-img{justify-self:center;margin-inline:auto;max-width:220px}
  .careers .round-img{max-width:220px}
  .person-img{max-width:320px;width:100%}
  .more-links{display:grid;justify-content:start;gap:14px;margin-top:24px}
  .wrap{padding:0 20px}
}
'''

INNER_JS = r'''<script>
(function(){
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const els = [...document.querySelectorAll(".sec .h2, .prose p, .signs li, .steps li, .card, .faq details, .pills a, .grp, .word, .coupon, .info>div, .club-in, .perks li, .cta-band, .sitemap-cols section")];
  const groups = new Map();
  els.forEach(el => { const p = el.parentElement; const i = groups.get(p) || 0; groups.set(p, i + 1);
    if (!el.classList.contains("rv")) el.classList.add("rv"); el.style.setProperty("--d", Math.min(i, 8)); });
  if ("IntersectionObserver" in window && !reduce){
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting){ e.target.classList.add("seen"); io.unobserve(e.target); } }), {rootMargin: innerWidth < 700 ? "0px 0px 12% 0px" : "0px 0px -8% 0px"});
    document.querySelectorAll(".rv").forEach(el => io.observe(el));
  } else document.querySelectorAll(".rv").forEach(el => el.classList.add("seen"));


  /* --- parallax: native scroll-linked animation where the browser supports it (runs on the
     compositor, perfectly smooth); otherwise an eased rAF loop. Offsets are % of the image,
     always smaller than the image's overscan, so the photo's edge never shows. --- */
  const parEls = [...document.querySelectorAll("main [data-par]")];
  const nativeTL = false;
  parEls.forEach(el => { const [x, y, s] = el.dataset.par.split(",").map(Number);
    el.style.setProperty("--px", x); el.style.setProperty("--py", y); el.style.setProperty("--s", s); });
  if (!reduce && parEls.length && !nativeTL){
    const items = parEls.map(el => { const [x, y, s] = el.dataset.par.split(",").map(Number);
      return {el, x, y, s, box: el.closest(".art, figure") || el.parentElement, cur: null}; });
    let queued = false;
    const kick = () => { if (!queued){ queued = true; requestAnimationFrame(loop); } };
    function loop(){
      queued = false; const vh = innerHeight; let moving = false;
      for (const p of items){
        const r = p.box.getBoundingClientRect();
        if (r.bottom < -50 || r.top > vh + 50) continue;
        let t = (r.top + r.height / 2 - vh / 2) / ((vh + r.height) / 2);   // +1 entering .. -1 leaving
        t = Math.max(-1, Math.min(1, t));
        if (p.cur === null) p.cur = t;
        p.cur += (t - p.cur) * 0.14;
        if (Math.abs(t - p.cur) > 0.0005) moving = true;
        p.el.style.transform = `translate3d(${(p.x * p.cur).toFixed(3)}%, ${(p.y * p.cur).toFixed(3)}%, 0) scale(${p.s})`;
      }
      if (moving) kick();
    }
    addEventListener("scroll", kick, {passive: true}); addEventListener("resize", kick); kick();
  }

  const roads = document.querySelectorAll(".road");
  if ("IntersectionObserver" in window && !reduce){ const ro = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting){ e.target.classList.add("seen"); ro.unobserve(e.target); } }), {rootMargin:"0px 0px -10% 0px"}); roads.forEach(r => ro.observe(r)); }
  else roads.forEach(r => r.classList.add("seen"));

  const bar = document.getElementById("bar"), hero = document.querySelector(".page-hero, .desk");
  let edge = hero ? hero.offsetTop + hero.offsetHeight : 600;
  addEventListener("resize", () => { edge = hero ? hero.offsetTop + hero.offsetHeight : 600; });
  function setBar(){ const on = scrollY > edge - 80; if (bar.classList.contains("on") !== on){ bar.classList.toggle("on", on); bar.setAttribute("aria-hidden", !on); bar.querySelectorAll("a,button").forEach(x => x.tabIndex = on ? 0 : -1); } }
  addEventListener("scroll", setBar, {passive:true}); setBar();

  const SPEED = 0.8, EASE = 0.1;
  const glideOn = !reduce && matchMedia("(hover: hover) and (pointer: fine)").matches;
  let current = scrollY, target = scrollY, running = false;
  const maxY = () => document.documentElement.scrollHeight - innerHeight;
  function step(){ current += (target - current) * EASE; if (Math.abs(target - current) < .5){ current = target; running = false; } scrollTo(0, current); if (running) requestAnimationFrame(step); }
  window.glideTo = y => { y = Math.max(0, Math.min(maxY(), y)); if (!glideOn){ scrollTo({top:y, behavior: reduce ? "auto" : "smooth"}); return; } current = scrollY; target = y; if (!running){ running = true; requestAnimationFrame(step); } };
  if (glideOn){
    document.documentElement.classList.add("glide");
    addEventListener("wheel", e => {
      if (e.ctrlKey || Math.abs(e.deltaX) > Math.abs(e.deltaY) || e.target.closest("textarea, select, .mnav nav")) return;
      e.preventDefault();
      const dy = e.deltaMode === 1 ? e.deltaY * 40 : e.deltaMode === 2 ? e.deltaY * innerHeight : e.deltaY;
      if (!running) current = scrollY;
      target = Math.max(0, Math.min(maxY(), (running ? target : scrollY) + dy * SPEED));
      if (!running){ running = true; requestAnimationFrame(step); }
    }, {passive:false});
    addEventListener("scroll", () => { if (!running || Math.abs(scrollY - current) > 3){ running = false; current = target = scrollY; } }, {passive:true});
  }
  document.addEventListener("click", e => {
    const a = e.target.closest('a[href^="#"]'); if (a){ const el = document.querySelector(a.getAttribute("href")); if (el){ e.preventDefault(); glideTo(el.getBoundingClientRect().top + scrollY - 70); } }
    const t = e.target.closest("a[href^='tel:']"); if (t) dataLayer.push({event:"phone_click", page:location.pathname});
    const b = e.target.closest("a[href*='#book']"); if (b) dataLayer.push({event:"book_click", page:location.pathname});
  });
  document.addEventListener("click", e => { const m = document.querySelector(".mnav[open]"); if (m && !m.contains(e.target)) m.open = false; });
})();
</script>'''

BUILT = []
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)

# ------------------------------------------------------------ service pages
for k in SVC_ORDER:
    s = SERVICES[k]; path = svc_path(k)
    crumbs = [("Home", "/"), ("Plumbing Services", "/plumbing-services/")]
    if s.get("parent"): crumbs.append((SERVICES[s["parent"]]["name"], svc_path(s["parent"])))
    crumbs.append((s["name"], path))
    h1 = s["title"]
    service_node = {"@type": "Service", "@id": U + path + "#service", "name": s["name"], "serviceType": s["name"], "url": U + path,
                    "description": s["meta"], "provider": {"@id": U + "/#business"},
                    "areaServed": [{"@type": "City", "name": TOWNS[t]["name"] + ", CT"} for t in TOWN_ORDER]}
    ld = graph(path, h1, s["meta"], crumbs, [service_node, faq_node(s["faqs"])])
    prose = "".join(f"<p>{E(p)}</p>" for p in s["body"])
    signs = "".join(f"<li>{E(x)}</li>" for x in s["signs"])
    steps = "".join(f"<li><b>{E(a)}</b><span>{E(b)}</span></li>" for a, b in s["steps"])
    subs = [x for x in SVC_ORDER if SERVICES[x].get("parent") == k]
    sub_html = ""
    if subs:
        sub_html = cards(subs, f"{s['name']} services")
    # town links: town+service page if it exists, else town page
    tl = []
    for t in TOWN_ORDER:
        tp = f"{TOWNS[t]['path']}{k}/" if k in TOWN_SVC.get(t, []) else TOWNS[t]["path"]
        tl.append((f"{s['name']} in {TOWNS[t]['name']}" if k in TOWN_SVC.get(t, []) else TOWNS[t]["name"], tp))
    body = (hero(crumbs, h1, s["lede"], s["area"]) +
            f'<section class="sec"><div class="wrap split"><div class="split-media"><h2 class="h2">What to know</h2>{round_img(GROUP_IMG[s["group"]])}</div><div class="prose">{prose}</div></div></section>' +
            f'<section class="sec"><div class="wrap split"><h2 class="h2">Signs you need {E(s["name"].lower())}</h2><ul class="signs">{signs}</ul></div></section>' +
            f'<section class="sec"><div class="wrap"><h2 class="h2">How we handle it</h2><ol class="steps">{steps}</ol></div></section>' +
            sub_html + faq_html(s["faqs"]) + town_links("Where we offer it", tl) + cards(s["related"]) + cta_band(s["area"]))
    write(path, page(path, h1, s["meta"], ld, body, "/plumbing-services/", f"/?area={s['area']}#book"))

# ------------------------------------------------------------ services hub
path = "/plumbing-services/"
crumbs = [("Home", "/"), ("Plumbing Services", path)]
desc = "Every plumbing service from Prestige Plumbing Werks in Burlington, CT: emergencies, water heaters, drains, sewer, wells, leaks and more. Flat-rate pricing."
grps = ""
for g in GROUPS:
    items = "".join(f'<li><a href="{svc_path(k)}">{E(SERVICES[k]["name"])}</a><small>{E(SERVICES[k]["lede"].split(". ")[0].rstrip("."))}.</small></li>' for k in SVC_ORDER if SERVICES[k]["group"] == g)
    grps += f'<div class="grp"><h2>{E(g)}</h2><ul>{items}</ul></div>'
itemlist = {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": U + svc_path(k), "name": SERVICES[k]["name"]} for i, k in enumerate(SVC_ORDER)]}
body = hero(crumbs, "Our Plumbing Services", "Everything we do, sorted by where it is in your house. Every job gets a flat price you approve first.") + \
       f'<section class="sec"><div class="wrap"><div class="groups">{grps}</div></div></section>' + cta_band()
write(path, page(path, "All Plumbing Services We Offer", desc, graph(path, "Plumbing Services", desc, crumbs, [itemlist], "CollectionPage"), body, path))

# ------------------------------------------------------------ town pages
def town_faqs(t):
    T = TOWNS[t]["name"]
    return [(f"Do you serve all of {T}?", f"Yes. We serve homes throughout {T} from our shop in Burlington."),
            (f"Can I get same-day service in {T}?", "When the schedule allows, yes. Urgent calls like active leaks, backups and no hot water get the first same-day openings."),
            ("How does your pricing work?", "One flat-rate price, approved by you before any work starts. If the diagnostic visit doesn't fix the problem, you don't pay for it.")]

for t in TOWN_ORDER:
    T = TOWNS[t]; path = T["path"]; name = T["name"]
    crumbs = [("Home", "/"), ("Areas We Serve", "/areas-we-serve/"), (name, path)]
    h1 = f"Plumbing Services in {name}, CT" if t == "burlington" else f"Plumber in {name}, CT"
    desc = f"Plumbing repairs, water heaters, drains, wells and emergencies in {name}, CT. Flat-rate pricing approved before work starts. Call {BIZ['phone']}."
    local = "".join(f"<p>{E(x)}</p>" for x in [T["intro"]] + T["local"])
    svcs = TOWN_SVC.get(t, [])
    pairs = [(f"{SERVICES[k]['name']} in {name}", f"{path}{k}/") for k in svcs] + \
            [(SERVICES[k]["name"], svc_path(k)) for k in SVC_ORDER if k not in svcs and not SERVICES[k].get("parent")]
    near = [(TOWNS[n]["name"], TOWNS[n]["path"]) for n in T["nearby"]]
    faqs = town_faqs(t)
    body = (hero(crumbs, h1, T["intro"]) +
            f'<section class="sec"><div class="wrap split"><h2 class="h2">Plumbing in {E(name)}</h2><div class="prose">{local}</div></div></section>' +
            wide_fig("van", f"Out of Burlington, at your door in {name}." if t != "burlington" else "Right here in Burlington.", "Fully stocked vans, so most repairs finish on the first visit.") +
            town_links(f"Services in {name}", pairs) +
            faq_html(faqs) + town_links("Nearby towns we serve", near) + cta_band())
    place = {"@type": "Place", "name": f"{name}, CT"}
    write(path, page(path, h1, desc, graph(path, h1, desc, crumbs, [faq_node(faqs)]), body, "/areas-we-serve/"))

    for k in svcs:
        s = SERVICES[k]; p2 = f"{path}{k}/"
        cr2 = crumbs + [(s["name"], p2)]
        h1b = f"{s['name']} in {name}, CT"
        d2 = f"{s['name']} for {name}, CT homes from Prestige Plumbing Werks in Burlington. Flat-rate pricing you approve first. No Fix, No Pay."
        lede = f"{s['lede']} Serving {name} from our shop in Burlington."
        prose = f"<p>{E(s['body'][0])}</p><p>{E(T['local'][0])}</p><p>{E(s['body'][1])}</p>"
        signs = "".join(f"<li>{E(x)}</li>" for x in s["signs"])
        steps = "".join(f"<li><b>{E(a)}</b><span>{E(b)}</span></li>" for a, b in s["steps"])
        others = [(f"{SERVICES[o]['name']} in {name}", f"{path}{o}/") for o in svcs if o != k] + [(f"All plumbing in {name}", path), (f"{s['name']} overview", svc_path(k))]
        fq = [(f"Do you offer {s['name'].lower()} in {name}?", f"Yes. We provide {s['name'].lower()} throughout {name}, from our shop in Burlington.")] + s["faqs"][:2]
        sn = {"@type": "Service", "@id": U + p2 + "#service", "name": f"{s['name']} in {name}, CT", "serviceType": s["name"], "url": U + p2,
              "provider": {"@id": U + "/#business"}, "areaServed": {"@type": "City", "name": f"{name}, CT"}}
        b2 = (hero(cr2, h1b, lede, s["area"]) +
              f'<section class="sec"><div class="wrap split"><div class="split-media"><h2 class="h2">{E(s["name"])} for {E(name)} homes</h2>{round_img(GROUP_IMG[s["group"]])}</div><div class="prose">{prose}</div></div></section>' +
              f'<section class="sec"><div class="wrap split"><h2 class="h2">Signs to watch for</h2><ul class="signs">{signs}</ul></div></section>' +
              f'<section class="sec"><div class="wrap"><h2 class="h2">How we handle it</h2><ol class="steps">{steps}</ol></div></section>' +
              faq_html(fq) + town_links("More in " + name, others) + cta_band(s["area"]))
        write(p2, page(p2, h1b, d2, graph(p2, h1b, d2, cr2, [sn, faq_node(fq)]), b2, "/areas-we-serve/", f"/?area={s['area']}#book"))

# ------------------------------------------------------------ areas hub
path = "/areas-we-serve/"
crumbs = [("Home", "/"), ("Areas We Serve", path)]
desc = "Prestige Plumbing Werks serves Burlington, Bristol, Farmington, Avon, Canton, Harwinton and West Hartford, CT from our shop in Burlington."
grps = "".join(f'<div class="grp"><h2><a href="{TOWNS[t]["path"]}">{TOWNS[t]["name"]}</a></h2><p class="grp-p">{E(TOWNS[t]["intro"])}</p></div>' for t in TOWN_ORDER)
body = hero(crumbs, "Areas We Serve", "From our shop on Spielman Highway in Burlington, we cover seven towns across the Farmington Valley and beyond.") + \
       wide_fig("van", "Seven towns, one shop.", "Every town we serve is a short drive from 256 Spielman Highway.") + f'<section class="sec"><div class="wrap"><div class="groups">{grps}</div></div></section>' + cta_band()
write(path, page(path, "Plumbing Service Areas in Central CT", desc, graph(path, "Areas We Serve", desc, crumbs, [], "CollectionPage"), body, path))

# ------------------------------------------------------------ about
path = "/about/"; crumbs = [("Home", "/"), ("About", path)]
desc = "Prestige Plumbing Werks is a Burlington, CT plumbing company founded in 2022. Flat-rate pricing, No Fix No Pay and a 12-month labor warranty."
values = [("The PPW Promise", "Trained plumbers, honest answers and a commitment to make things right."),
          ("Respect for your home", "Covered floors, a clean work area and a tidy exit."),
          ("Reliable service", "We keep scheduled times, work efficiently and correct anything that falls short."),
          ("Transparent pricing", "One flat-rate price, approved before work starts, with no hidden fees later."),
          ("Quality you can trust", "Dependable materials and experienced technicians on every job.")]
v = "".join(f"<li><b>{E(a)}</b><span>{E(b)}</span></li>" for a, b in values)
body = hero(crumbs, "About Prestige Plumbing Werks", "A Burlington plumbing company built on straight answers, flat prices and clean work since 2022.") + \
       wide_fig("shop", "256 Spielman Highway.", "Our shop and our vans, in Burlington since 2022.") + \
       f'<section class="sec"><div class="wrap split"><div class="split-media"><h2 class="h2">Who we are</h2>{round_img("tech-portrait")}</div><div class="prose"><p>Prestige Plumbing Werks started in 2022 with a simple idea: plumbing should come with a clear price, a real guarantee and people who treat your home with respect.</p><p>We work out of our shop at 256 Spielman Highway in Burlington and serve Bristol, Farmington, Avon, Canton, Harwinton and West Hartford. Our vans are fully stocked, so most repairs finish on the first visit.</p></div></div></section>' + \
       f'<section class="sec"><div class="wrap"><h2 class="h2">What we stand for</h2><ol class="steps values">{v}</ol></div></section>' + \
       town_links("Get to know us", [("Meet the team", "/staff-profiles/"), ("Careers", "/about/careers/"), ("Reviews", "/reviews/"), ("Golden Throne Club", "/golden-throne-club/")]) + cta_band()
write(path, page(path, "About Prestige Plumbing Werks", desc, graph(path, "About Prestige Plumbing Werks", desc, crumbs, [], "AboutPage"), body, path))

# ------------------------------------------------------------ faq
path = "/faq/"; crumbs = [("Home", "/"), ("FAQ", path)]
desc = "Answers about pricing, No Fix No Pay, warranties, same-day service, payment, wells and the Golden Throne Club from Prestige Plumbing Werks."
body = hero(crumbs, "Plumbing Questions, Answered", "How we price, what we guarantee and how booking works.") + faq_html(GENERAL_FAQS, "Frequently asked questions", more=False) + cta_band()
write(path, page(path, "Plumbing FAQ", desc, graph(path, "Plumbing FAQ", desc, crumbs, [faq_node(GENERAL_FAQS)], "FAQPage" if False else "WebPage"), body, path))

# ------------------------------------------------------------ offers
path = "/offers/"; crumbs = [("Home", "/"), ("Offers", path)]
desc = "Current plumbing offers in Burlington, CT: a $99 full home plumbing evaluation and a free water test with any service, through Dec 31, 2026."
offers_ld = [{"@type": "Offer", "name": "Full Home Plumbing Evaluation", "price": "99", "priceCurrency": "USD", "validThrough": "2026-12-31", "seller": {"@id": U + "/#business"}},
             {"@type": "Offer", "name": "Free Water Test with Any Service", "price": "0", "priceCurrency": "USD", "validThrough": "2026-12-31", "seller": {"@id": U + "/#business"}}]
body = hero(crumbs, "Plumbing Offers & Coupons", "Two ways to save on your next visit. Mention the offer when you book.") + \
       '''<section class="sec"><div class="wrap"><div class="lower-grid">
<div class="coupon"><div><b>$99</b><h2 class="c-h">Full home plumbing evaluation</h2></div><p>Through Dec 31, 2026. Restrictions may apply. Can't be combined or applied to promotional pricing.</p><a class="btn btn-dark" href="/?area=water#book">Book the evaluation</a></div>
<div class="coupon"><div><b>Free</b><h2 class="c-h">Water test with any service</h2></div><p>Through Dec 31, 2026. Excludes bacteria, radon and other lab testing. Restrictions may apply. Can't be combined.</p><a class="btn btn-dark" href="/?area=water#book">Book a visit</a></div>
</div></div></section>''' + cta_band()
write(path, page(path, "Plumbing Offers in Burlington, CT", desc, graph(path, "Plumbing Offers", desc, crumbs, offers_ld), body, path))

# ------------------------------------------------------------ reviews
path = "/reviews/"; crumbs = [("Home", "/"), ("Reviews", path)]
desc = "What Burlington-area homeowners say about Prestige Plumbing Werks and our plumbers, including Tyler, Lauren, Anthony, Joe, George, Molly and Ashley."
wall = "".join(f'<figure class="word{" dark" if i in (0,4) else ""}"><p>“{E(t)}”</p><figcaption><b>{E(w)}</b>{" about " + E(tech) if tech else ""}</figcaption></figure>' for i, (t, w, tech) in enumerate(REVIEWS))
body = hero(crumbs, "Customer Reviews", "Our customers know our plumbers by name. Here's what a few of them said.") + \
       f'<section class="sec"><div class="wrap"><div class="reviews-wall">{wall}</div><p class="more-links" style="margin-top:24px"><a href="{BIZ["maps"]}" target="_blank" rel="noopener">Read and leave reviews on Google</a><a href="/staff-profiles/">Meet the team</a></p></div></section>' + cta_band()
write(path, page(path, "Plumbing Reviews | Burlington, CT", desc, graph(path, "Customer Reviews", desc, crumbs), body, path))

# ------------------------------------------------------------ contact
path = "/contact-us/"; crumbs = [("Home", "/"), ("Contact", path)]
desc = "Contact Prestige Plumbing Werks at 256 Spielman Hwy, Burlington, CT 06013. Call or text 959-590-8065, or book a plumber online in four taps."
body = hero(crumbs, "Contact Prestige Plumbing Werks", "Call, text or book online. For an active leak or backup, calling is fastest.") + \
       f'''<section class="sec"><div class="wrap"><div class="info">
<div><h2>Call or text</h2><a href="tel:{BIZ['tel']}">{BIZ['phone']}</a></div>
<div><h2>Shop</h2><p>{BIZ['street']}<br>{BIZ['city']}, {BIZ['state']} {BIZ['zip']}</p><a class="more" href="{BIZ['maps']}" target="_blank" rel="noopener" style="font-size:16px;font-weight:600">Get directions</a></div>
<div><h2>Book online</h2><p>Four taps, no account needed.</p><a class="more" href="/#book" style="font-size:16px;font-weight:600">Start booking</a></div>
</div></div></section>''' + wide_fig("shop", "Find us on Spielman Highway.", "256 Spielman Hwy, Burlington, CT 06013") + town_links("Areas we serve", [(TOWNS[t]["name"], TOWNS[t]["path"]) for t in TOWN_ORDER]) + cta_band()
write(path, page(path, "Contact Us | Burlington, CT Plumber", desc, graph(path, "Contact Prestige Plumbing Werks", desc, crumbs, [], "ContactPage"), body, path))

# ------------------------------------------------------------ golden throne club
path = "/golden-throne-club/"; crumbs = [("Home", "/"), ("Golden Throne Club", path)]
desc = "Golden Throne Club plumbing membership: yearly 12-point inspection, priority scheduling, no dispatch fees, 10% off and a 2-year warranty. $15/mo or $149/yr."
club_ld = {"@type": "Offer", "name": "Golden Throne Club membership", "price": "149", "priceCurrency": "USD", "seller": {"@id": U + "/#business"},
           "description": "Yearly 12-point plumbing inspection, priority scheduling, no dispatch fees, 10% off services, 12-month price lock and 2-year warranty."}
club_faq = [("How much does the Golden Throne Club cost?", "$15 a month or $149 a year."),
            ("What if I don't save money?", "If you don't save at least twice your membership cost in your first year, we refund it."),
            ("Does membership extend my warranty?", "Yes. Members get a 2-year workmanship warranty instead of 12 months.")]
body = hero(crumbs, "The Golden Throne Club", "Our plumbing membership: a yearly checkup, front-of-the-line scheduling and member pricing on every job.", "water", "Join the club") + \
       '''<section class="sec club"><div class="wrap"><div class="club-in">
<div style="position:relative;z-index:1"><h2 class="h2">What members get</h2><p class="cost">$15 a month <span>or $149 a year</span></p>
<a class="btn" href="/?area=water#book">Join the club</a><p class="fine">If you don't save at least twice your membership cost in your first year, we refund it.</p></div>
<ul class="perks"><li><b>12-point</b><span>plumbing inspection every year</span></li><li><b>Priority</b><span>scheduling, even when we're booked</span></li><li><b>$0</b><span>dispatch fees</span></li><li><b>10% off</b><span>every service</span></li><li><b>12 months</b><span>price lock on estimates</span></li><li><b>2 years</b><span>workmanship warranty</span></li></ul>
</div></div></section>''' + faq_html(club_faq) + cta_band("water")
write(path, page(path, "Golden Throne Club Plumbing Membership", desc, graph(path, "Golden Throne Club", desc, crumbs, [club_ld, faq_node(club_faq)]), body, path, "/?area=water#book"))

exec(open(os.path.join(ROOT, "migrated_pages.py")).read())

# ------------------------------------------------------------ html site map (built after everything else is known)
LEGACY = ["/about/careers/", "/staff-profiles/", "/blog/", "/privacy-policy/", "/terms-conditions/"]

def sitemap_page():
    path = "/site-map/"; crumbs = [("Home", "/"), ("Site Map", path)]
    desc = "Every page on the Prestige Plumbing Werks website: plumbing services, towns we serve, membership, offers, reviews and contact information."
    svc = "".join(f'<li><a href="{svc_path(k)}">{SERVICES[k]["name"]}</a></li>' for k in SVC_ORDER)
    twn = "".join(f'<li><a href="{TOWNS[t]["path"]}">{TOWNS[t]["name"]}</a></li>' + "".join(f'<li><a href="{TOWNS[t]["path"]}{k}/">{SERVICES[k]["name"]} in {TOWNS[t]["name"]}</a></li>' for k in TOWN_SVC.get(t, [])) for t in TOWN_ORDER)
    co = "".join(f'<li><a href="{p}">{n}</a></li>' for n, p in [("Home", "/"), ("About", "/about/"), ("Golden Throne Club", "/golden-throne-club/"), ("Offers", "/offers/"), ("Reviews", "/reviews/"), ("FAQ", "/faq/"), ("Contact", "/contact-us/"), ("Careers", "/about/careers/"), ("Team", "/staff-profiles/"), ("Blog", "/blog/"), ("Privacy", "/privacy-policy/"), ("Terms", "/terms-conditions/")])
    body = hero(crumbs, "Site Map", "Every page on our site, in one place.") + \
           f'<section class="sec"><div class="wrap"><div class="sitemap-cols"><section><h2>Plumbing services</h2><ul>{svc}</ul></section><section><h2>Areas we serve</h2><ul>{twn}</ul></section><section><h2>Company</h2><ul>{co}</ul></section></div></div></section>'
    write(path, page(path, "Site Map", desc, graph(path, "Site Map", desc, crumbs), body, path))
sitemap_page()
exec(open(os.path.join(ROOT, "search_page.py")).read())

# ------------------------------------------------------------ 404
body404 = '<section class="page-hero"><div class="wrap"><div><h1 class="ph">That page isn\'t here.</h1><p class="ph-lede">It may have moved. Try one of these, or book a plumber in four taps.</p><div class="ph-ctas"><a class="btn btn-dark" href="/#book">Book a plumber</a><a class="btn btn-line" href="/plumbing-services/">All services</a></div></div></div></section>'
p404 = head("/404.html", "Page not found", "This page could not be found. Browse Prestige Plumbing Werks services or book a plumber in Burlington, CT.",
            graph("/404.html", "Page not found", "Page not found", [])).replace('content="index, follow, max-image-preview:large"', 'content="noindex"')
p404 = p404.replace("<head>", f'<head>\n<base href="{BASE}">', 1)
open(os.path.join(OUT, "404.html"), "w").write(finalize("/404.html", p404 + header() + bar() + f'<main id="main">{body404}</main>' + footer() + SPRITE + INNER_JS + "</body></html>"))

# ------------------------------------------------------------ homepage: shared header/footer, static lists, deep links
h = home
h = re.sub(r'<header class="top">.*?</header>', header("/").replace(' aria-current="page"', ''), h, count=1, flags=re.S)
h = re.sub(r'<footer class="site">.*?</footer>', footer(), h, count=1, flags=re.S)
h = h.replace("<style>" + BASE_CSS + "</style>", "<style>" + BASE_CSS + SHARED_CSS + "</style>")
h = h.replace('<section class="desk" aria-label="Book a plumber">', '<section class="desk" id="book" aria-label="Book a plumber">')
# replace homepage schema with the shared graph
h = re.sub(r'<script type="application/ld+json">.*?</script>'.replace("+", r"\+"),
           '<script type="application/ld+json">' + graph("/", "Plumber in Burlington, CT", "Local plumbers in Burlington, CT.", []) + "</script>", h, count=1, flags=re.S)
# static lists for crawlers (JS still enhances the same markup)
az = "".join(f'<li><a {"class=\"em\" " if k=="emergency-plumbing" else ""}href="{svc_path(k)}">{SERVICES[k]["name"]}</a></li>' for k in sorted([k for k in SVC_ORDER], key=lambda x: SERVICES[x]["name"]))
h = h.replace('<ul class="az" id="az"></ul>', f'<ul class="az" id="az">{az}</ul>')
h = h.replace('$("az").innerHTML = SERVICES.map(([n,s,em]) => `<li><a ${em?\'class="em"\':""} href="${svcUrl(s)}">${n}</a></li>`).join("");', "")
wall = "".join(f'<figure class="word {c}"><p>“{E(t)}”</p><footer><b>{E(w)}</b>{" about " + E(tech) if tech else ""}</footer></figure>' for (t, w, tech), c in zip(REVIEWS[:8], ["big dark","","","big","","dark","",""]))
h = h.replace('<div class="wall" id="wall"></div>', f'<div class="wall" id="wall">{wall}</div>')
h = re.sub(r'\$\("wall"\)\.innerHTML = REVIEWS\.map\(.*?\.join\(""\);\n', "", h, count=1, flags=re.S)
towns_sentence = 'From our shop in <a href="/burlington-plumbing-services/">Burlington</a>, we cover ' + ", ".join(f'<a href="{TOWNS[t]["path"]}">{TOWNS[t]["name"]}</a>' for t in TOWN_ORDER[1:-1]) + f' and <a href="{TOWNS["west-hartford"]["path"]}">West Hartford</a>.'
h = h.replace('<p class="sentence" id="towns"></p>', f'<p class="sentence" id="towns">{towns_sentence}</p>')
h = re.sub(r'\$\("towns"\)\.innerHTML = .*?</a>\.`;\n', "", h, count=1, flags=re.S)
h = re.sub(r'\$\("fSvc"\)\.innerHTML = .*?All services</a></li>`;\n', "", h, count=1, flags=re.S)
h = h.replace('["Burlington","/plumbing-services/"]', '["Burlington","/burlington-plumbing-services/"]')
# deep link from inner pages: /?area=heater#book
h = h.replace('go(1, false);\n</script>', 'go(1, false);\n(function(){ const qa = new URLSearchParams(location.search).get("area"); if (qa && AREAS[qa]) { chooseArea(qa); } })();\n</script>')
# header nav no longer has #services etc: keep in-page links working
assert 'id="az"><li>' in h and 'id="wall"><figure' in h and 'id="towns">From' in h, "static list injection failed"
for leftover in ['$("az")', '$("wall")', '$("towns")', '$("fSvc")']:
    assert leftover not in h, leftover
write("/", h)

# ------------------------------------------------------------ assets, robots, sitemap
shutil.copytree(os.path.join(ROOT, "..", "..", "assets"), os.path.join(OUT, "assets"), ignore=shutil.ignore_patterns("img"))
os.makedirs(os.path.join(OUT, "assets", "img"), exist_ok=True)
open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nDisallow: /\n" if STAGING else f"User-agent: *\nAllow: /\nDisallow: /site-search/\n\nSitemap: {U}/sitemap.xml\n")
urls = []
for p in BUILT:
    if p in NOINDEX: continue
    pr = "1.0" if p == "/" else "0.9" if p.startswith("/plumbing-services/") or p in [TOWNS[t]["path"] for t in TOWN_ORDER] else "0.7"
    urls.append(f"  <url><loc>{U}{p}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>")
open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n")

print(len(BUILT), "pages built")
