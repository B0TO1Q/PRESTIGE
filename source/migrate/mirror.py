"""Downloads every page of the live prestigeplumbingwerks.com (plus images used in page content)
so the new site can migrate blog posts, team bios, careers and legal pages word for word."""
import re, os, json, urllib.request, urllib.parse, time
BASE = "https://prestigeplumbingwerks.com"
OUT = os.path.join(os.path.dirname(__file__), "raw")
os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Prestige site migration)"}
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40) as r:
        return r.read()
urls = set()
for src in ["/site-map/", "/wp-sitemap.xml", "/sitemap_index.xml", "/post-sitemap.xml", "/page-sitemap.xml", "/blog/"]:
    try:
        txt = get(BASE + src).decode("utf8", "ignore")
        urls |= set(re.findall(r'https://prestigeplumbingwerks\.com/[A-Za-z0-9\-_/]*', txt))
        for sub in re.findall(r'<loc>(https://prestigeplumbingwerks\.com/[^<]*sitemap[^<]*\.xml)</loc>', txt):
            try: urls |= set(re.findall(r'<loc>(https://prestigeplumbingwerks\.com/[^<]*)</loc>', get(sub).decode("utf8", "ignore")))
            except Exception as e: print("skip", sub, e)
    except Exception as e:
        print("skip", src, e)
urls = sorted(u for u in urls if not re.search(r'/(wp-|feed|xmlrpc|tag/|author/|page/\d)', u) and not u.endswith(".xml"))
# blog pagination
for n in range(2, 8):
    try:
        t = get(f"{BASE}/blog/page/{n}/").decode("utf8", "ignore")
        new = set(re.findall(r'https://prestigeplumbingwerks\.com/blog/[A-Za-z0-9\-_/]+', t))
        urls = sorted(set(urls) | {u for u in new if "/page/" not in u})
    except Exception:
        break
manifest = {}
imgs = set()
for u in urls:
    slug = urllib.parse.urlparse(u).path.strip("/").replace("/", "__") or "home"
    try:
        h = get(u).decode("utf8", "ignore")
        open(os.path.join(OUT, slug + ".html"), "w").write(h)
        manifest[u] = slug
        imgs |= set(re.findall(r'https://prestigeplumbingwerks\.com/wp-content/uploads/[^"\'\s)>]+\.(?:jpe?g|png|webp)', h))
        time.sleep(0.3)
    except Exception as e:
        print("fail", u, e)
for i in sorted(imgs):
    name = os.path.basename(urllib.parse.urlparse(i).path)
    p = os.path.join(OUT, "img", name)
    if os.path.exists(p): continue
    try:
        open(p, "wb").write(get(i))
    except Exception as e:
        print("img fail", i, e)
json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
print(len(manifest), "pages,", len(imgs), "images")
