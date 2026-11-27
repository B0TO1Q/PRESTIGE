"""Turns the mirrored live pages (raw/) into clean data for the new site: blog posts, team, careers, legal.
Copies their images into assets/img/web as compressed WebP. Run after mirror.py."""
import json, os, re, glob, urllib.parse
from bs4 import BeautifulSoup, NavigableString
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
WEB = os.path.join(HERE, "..", "..", "assets", "img", "web")
os.makedirs(WEB, exist_ok=True)
SITE = "https://prestigeplumbingwerks.com"
manifest = json.load(open(os.path.join(RAW, "manifest.json")))

def soup(slug): return BeautifulSoup(open(os.path.join(RAW, slug + ".html")).read(), "lxml")
def path_of(url): return urllib.parse.urlparse(url).path

def img_local(url, name, widths):
    """Find the mirrored original for a live-site image URL, save WebP copies, return {width: path}."""
    base = os.path.basename(urllib.parse.urlparse(url).path)
    src = os.path.join(RAW, "img", base)
    if not os.path.exists(src): return None
    im = Image.open(src).convert("RGB")
    out = {}
    for w in widths:
        c = im.copy(); c.thumbnail((w, w * 3))
        fn = f"{name}-{w}.webp"; c.save(os.path.join(WEB, fn), "WEBP", quality=76, method=6)
        out[w] = {"src": "/assets/img/web/" + fn, "w": c.size[0], "h": c.size[1]}
    return out

ALLOWED = {"p", "h2", "h3", "h4", "ul", "ol", "li", "strong", "b", "em", "i", "a", "blockquote", "br", "table", "thead", "tbody", "tr", "td", "th"}
def clean(node):
    """Keep simple, safe markup; rewrite links to the live domain as site-relative paths."""
    for t in node.find_all(True):
        if t.name in ("script", "style", "iframe", "form", "img", "figure", "svg", "noscript"):
            t.decompose(); continue
    for t in node.find_all(True):
        if t.name not in ALLOWED:
            t.unwrap(); continue
        href = t.get("href") if t.name == "a" else None
        t.attrs = {}
        if href:
            if href.startswith(SITE): href = path_of(href) or "/"
            t["href"] = href
            if href.startswith("http"): t["rel"] = "noopener"; t["target"] = "_blank"
    h = node.decode_contents()
    h = re.sub(r"\s*\n\s*", "\n", h)
    h = re.sub(r"<p>\s*(&nbsp;|\xa0)?\s*</p>", "", h)
    return h.strip()

data = {"posts": [], "team": [], "careers": {}, "legal": {}}

# ---------------- blog thumbnails from index + archive pages
thumbs = {}
for u, slug in manifest.items():
    if "/blog" not in u: continue
    s = soup(slug)
    for a in s.find_all("a", href=True):
        im = a.find("img")
        if im and re.search(r"/blog/\d{4}/[a-z]+/[^/]+/$", a["href"]):
            thumbs.setdefault(path_of(a["href"]), (im.get("src"), im.get("alt") or ""))

# ---------------- posts
for u, slug in sorted(manifest.items()):
    p = path_of(u)
    if not re.fullmatch(r"/blog/\d{4}/[a-z]+/[^/]+/", p): continue
    s = soup(slug)
    art = s.find("article", class_="b-art")
    if not art: print("no article", p); continue
    t = s.find("time")
    desc = s.find("meta", attrs={"name": "description"})
    th = thumbs.get(p)
    img = None
    if th:
        name = "blog-" + p.strip("/").split("/")[-1][:40]
        got = img_local(th[0], name, (600, 1100))
        if got: img = {"sizes": got, "alt": th[1]}
    title = s.find("h1").get_text(" ", strip=True)
    body = clean(art)
    data["posts"].append({"path": p, "title": title, "date": t["datetime"][:10] if t else "",
                          "date_text": t.get_text(strip=True) if t else "", "desc": desc["content"] if desc else "",
                          "body": body, "img": img})
data["posts"].sort(key=lambda x: x["date"], reverse=True)

# ---------------- team
s = soup(manifest[SITE + "/staff-profiles/"])
box = s.find("h1").find_parent(class_="e-con")
for a in box.find_all("a", href=re.compile(r"/staff-profiles/[^/]+/$")):
    href = path_of(urllib.parse.urljoin(SITE, a["href"]))
    if any(m["path"] == href for m in data["team"]): continue
    card = a
    for _ in range(5):
        if card.find("img") and len(card.get_text(" ", strip=True)) > 3: break
        card = card.parent
    texts = [x for x in card.get_text("|", strip=True).split("|") if x.strip()]
    im = card.find("img")
    name, role = (texts + ["", ""])[:2]
    prof = soup(manifest.get(SITE + href, ""))
    about_h = prof.find(["h3", "h2"], string=re.compile(r"^\s*About\s*$"))
    about = []
    if about_h:
        con = about_h.find_parent(class_="e-con")
        for el in con.find_all(["h2", "h4", "h5", "p"]):
            tx = el.get_text(" ", strip=True)
            if tx and tx != "About" and tx not in about: about.append(tx)
    photo = img_local(urllib.parse.urljoin(SITE, im.get("src") or im.get("data-src")), "team-" + href.strip("/").split("/")[-1], (400, 800)) if im else None
    data["team"].append({"path": href, "name": name, "role": role, "photo": photo,
                         "tagline": about[0] if len(about) > 1 else "", "about": about[1:] if len(about) > 1 else about})

# ---------------- careers
s = soup(manifest[SITE + "/about/careers/"])
secs = []
for h in s.find_all("h2", class_="sub"):
    nxt = h.find_next(["p", "div"])
    ps = []
    for el in h.parent.find_all("p"):
        tx = el.get_text(" ", strip=True)
        if tx: ps.append(tx)
    secs.append({"title": h.get_text(" ", strip=True), "paras": ps})
data["careers"] = {"title": s.find("h1").get_text(" ", strip=True), "sections": secs}

# ---------------- legal
for key, url in [("privacy", "/privacy-policy/"), ("terms", "/terms-conditions/"), ("sms", "/privacy-policy/sms-terms/")]:
    s = soup(manifest[SITE + url])
    bx = s.find("div", class_="bx")
    h1 = s.find("h1").get_text(" ", strip=True)
    for el in bx.find_all(["h1"]): el.decompose()
    for el in bx.find_all(string=re.compile("Client-approved legal text goes here|keeps the live layout and headings")):
        par = el.find_parent(["p", "div"]) or el
        par.decompose() if hasattr(par, "decompose") else el.extract()
    for nav in bx.find_all(["nav"]): nav.decompose()
    data["legal"][key] = {"path": url, "title": h1, "body": clean(bx),
                          "placeholder": "Client-approved legal text goes here" in s.get_text()}

json.dump(data, open(os.path.join(HERE, "migrated.json"), "w"), indent=1, ensure_ascii=False)
print(len(data["posts"]), "posts,", len(data["team"]), "team,", len(data["careers"]["sections"]), "career sections,", list(data["legal"]))
for m in data["team"]: print("  ", m["name"], "|", m["role"], "| photo", bool(m["photo"]), "| about", len(m["about"]))
print("posts with images:", sum(1 for p in data["posts"] if p["img"]))
