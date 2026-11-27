# Pages migrated from the live site: blog (posts + archives), team, careers, legal and site search.
# Executed inside build.py, so it shares its helpers (page, graph, hero pieces, BIZ, U, E, write...).

MIG = json.load(open(os.path.join(ROOT, "..", "migrate", "migrated.json")))

def fix_phone(h):
    h = re.sub(r"\(860\)\s*615-3922|860[-.]615[-.]3922", BIZ["phone"], h)
    return h.replace("tel:+18606153922", "tel:" + BIZ["tel"]).replace("tel:8606153922", "tel:" + BIZ["tel"])

for _p in MIG["posts"]: _p["body"] = fix_phone(_p["body"])
for _k in MIG["legal"].values(): _k["body"] = fix_phone(_k["body"])
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]


def pic(sizes, alt, lazy=True, sz="(max-width:700px) 100vw, 600px"):
    ks = sorted(sizes, key=int)
    big = sizes[ks[-1]]
    srcset = ", ".join(f'{sizes[k]["src"]} {sizes[k]["w"]}w' for k in ks)
    load = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return f'<img src="{big["src"]}" srcset="{srcset}" sizes="{sz}" alt="{E(alt)}" width="{big["w"]}" height="{big["h"]}"{load} decoding="async">'


def post_card(pst):
    img = pic(pst["img"]["sizes"], pst["img"]["alt"], sz="(max-width:640px) 100vw, 400px") if pst.get("img") else ""
    return (f'<a class="post-card" href="{pst["path"]}"><div class="pc-img">{img}</div>'
            f'<time datetime="{pst["date"]}">{E(pst["date_text"])}</time><b>{E(pst["title"])}</b><span>{E(pst["desc"])}</span></a>')


def simple_hero(crumbs, h1, lede, extra=""):
    lede_html = f'<p class="ph-lede">{E(lede)}</p>' if lede else ""
    return (f'<section class="page-hero slim"><div class="sunlight" aria-hidden="true"><i class="panes"></i><i class="leaves"></i></div>'
            f'<div class="wrap"><div>{crumbs_html(crumbs)}<h1 class="ph">{E(h1)}</h1>{lede_html}{extra}</div></div></section>')


def grid_section(items, cls="post-grid"):
    return f'<section class="sec"><div class="wrap"><div class="{cls}">{"".join(items)}</div></div></section>'


posts = MIG["posts"]
team = MIG["team"]

# ---------------------------------------------------------------- blog index
blog_node = {"@type": "Blog", "@id": U + "/blog/#blog", "name": "Prestige Plumbing Werks Blog", "publisher": {"@id": U + "/#business"},
             "blogPost": [{"@type": "BlogPosting", "headline": x["title"], "url": U + x["path"], "datePublished": x["date"]} for x in posts]}
path = "/blog/"
crumbs = [("Home", "/"), ("Blog", path)]
desc = "Plumbing tips, seasonal advice and news from Prestige Plumbing Werks in Burlington, CT: drains, water heaters, frozen pipes, sump pumps and more."
body = (simple_hero(crumbs, "Plumbing Tips & News", "Seasonal advice and straight answers from our plumbers in Burlington.")
        + grid_section(post_card(x) for x in posts) + cta_band())
write(path, page(path, "Plumbing Blog | Tips from Burlington, CT", desc, graph(path, "Blog", desc, crumbs, [blog_node], "CollectionPage"), body, path))

# ---------------------------------------------------------------- archives: kept at their URLs, noindex
for y in sorted({x["date"][:4] for x in posts}, reverse=True):
    ys = [x for x in posts if x["date"].startswith(y)]
    path = f"/blog/{y}/"
    crumbs = [("Home", "/"), ("Blog", "/blog/"), (y, path)]
    d = f"Plumbing tips and news from Prestige Plumbing Werks published in {y}."
    write(path, page(path, f"Blog Archive {y}", d, graph(path, f"Blog {y}", d, crumbs, [], "CollectionPage"),
                     simple_hero(crumbs, f"Blog posts from {y}", "") + grid_section(post_card(x) for x in ys) + cta_band(), "/blog/", robots="noindex, follow"))
    for m in MONTHS:
        ms = [x for x in ys if x["path"].startswith(f"/blog/{y}/{m}/")]
        if not ms: continue
        path = f"/blog/{y}/{m}/"
        crumbs = [("Home", "/"), ("Blog", "/blog/"), (y, f"/blog/{y}/"), (m.title(), path)]
        d = f"Plumbing tips and news from Prestige Plumbing Werks published in {m.title()} {y}."
        write(path, page(path, f"Blog Archive: {m.title()} {y}", d, graph(path, f"Blog {m.title()} {y}", d, crumbs, [], "CollectionPage"),
                         simple_hero(crumbs, f"{m.title()} {y}", "") + grid_section(post_card(x) for x in ms) + cta_band(), "/blog/", robots="noindex, follow"))
for path, name in [("/blog/categories/", "Blog Categories"), ("/blog/category/blog/", "All Blog Posts")]:
    crumbs = [("Home", "/"), ("Blog", "/blog/"), (name, path)]
    d = ("Browse the Prestige Plumbing Werks blog by category: plumbing tips and news for Burlington, CT homeowners." if "categories" in path
         else "Every post on the Prestige Plumbing Werks blog: plumbing tips and news for Burlington, CT homeowners.")
    write(path, page(path, name, d, graph(path, name, d, crumbs, [], "CollectionPage"),
                     simple_hero(crumbs, name, "") + grid_section(post_card(x) for x in posts) + cta_band(), "/blog/", robots="noindex, follow"))

# ---------------------------------------------------------------- posts
# Search titles for posts whose headline runs past 60 characters (the on-page headline stays as written)
SEO_TITLE = {
    "prestige-plumbing-werks-because-your-family-dese": "Healthy Water for Your Family",
    "how-to-troubleshoot-and-fix-a-leaky-faucet-and-w": "How to Fix a Leaky Faucet (and When to Call a Pro)",
    "protecting-your-plumbing-the-importance-of-chlor": "Chlorine Removal & Smart Water Shut-Off Valves",
    "why-prestige-plumbing-werks-is-the-right-choice-": "Why Prestige Plumbing Werks Is Right for Your Home",
    "ensure-a-smooth-summer-the-importance-of-a-relia": "Well Pump & Well Tank Care for Summer",
    "is-your-sump-pump-ready-for-heavy-rain-or-snow-h": "Is Your Sump Pump Ready for Heavy Rain or Snow?",
    "water-heaters-101-how-to-keep-your-hot-water-flo": "Water Heaters 101: Keep Your Hot Water Flowing",
    "innovative-plumbing-upgrades-for-water-efficienc": "Plumbing Upgrades for Water Efficiency & Protection",
    "why-does-my-toilet-keep-running-on-and-off-here-": "Why Does My Toilet Keep Running? How to Fix It",
    "how-to-prevent-frozen-pipes-in-burlington-ct-win": "Prevent Frozen Pipes in Burlington, CT: Winter Checklist",
    "should-you-leave-faucets-dripping-in-winter-burl": "Should You Leave Faucets Dripping in Winter?",
    "the-science-behind-drain-clogs-amp-how-to-preven": "The Science Behind Drain Clogs & How to Prevent Them",
    "understanding-different-types-of-pipes-amp-maint": "Types of Pipes & Their Maintenance Needs",
    "how-to-avoid-garbage-disposal-breakdowns-during-": "Avoid Garbage Disposal Breakdowns During the Holidays",
}
for x in posts:
    path = x["path"]
    y, m = path.split("/")[2], path.split("/")[3]
    crumbs = [("Home", "/"), ("Blog", "/blog/"), (y, f"/blog/{y}/"), (m.title(), f"/blog/{y}/{m}/"), (x["title"], path)]
    d = (x["desc"] or x["title"])[:158]
    fig = f'<figure class="post-fig">{pic(x["img"]["sizes"], x["img"]["alt"], lazy=False, sz="(max-width:1100px) 100vw, 1000px")}</figure>' if x.get("img") else ""
    others = [o for o in posts if o is not x][:3]
    art = {"@type": "BlogPosting", "@id": U + path + "#article", "headline": x["title"][:110], "description": d,
           "datePublished": x["date"], "dateModified": x["date"], "mainEntityOfPage": {"@id": U + path + "#webpage"},
           "author": {"@id": U + "/#business"}, "publisher": {"@id": U + "/#business"}}
    if x.get("img"):
        art["image"] = U + x["img"]["sizes"][sorted(x["img"]["sizes"], key=int)[-1]]["src"]
    meta = f'<p class="post-meta"><time datetime="{x["date"]}">{E(x["date_text"])}</time> · Prestige Plumbing Werks</p>'
    body = (simple_hero(crumbs, x["title"], "", meta)
            + f'<section class="sec post-body"><div class="wrap">{fig}<div class="article">{x["body"]}</div></div></section>'
            + f'<section class="sec"><div class="wrap"><h2 class="h2">More from the blog</h2><div class="post-grid three">{"".join(post_card(o) for o in others)}</div></div></section>'
            + cta_band())
    seo_t = SEO_TITLE.get(path.strip("/").split("/")[-1], x["title"])
    write(path, page(path, seo_t, d, graph(path, x["title"], d, crumbs, [art]), body, "/blog/"))

# ---------------------------------------------------------------- team
path = "/staff-profiles/"
crumbs = [("Home", "/"), ("About", "/about/"), ("Our Team", path)]
desc = "Meet the Prestige Plumbing Werks team in Burlington, CT: founders Shea Roberson and Lauren Howard, our plumbing technicians and our office staff."
cards_t = [f'<a class="team-card" href="{t["path"]}"><div class="tc-img">{pic(t["photo"], t["name"], sz="(max-width:640px) 50vw, 300px") if t["photo"] else ""}</div>'
           f'<b>{E(t["name"])}</b><span>{E(t["role"])}</span></a>' for t in team]
people = [{"@type": "Person", "name": t["name"], "jobTitle": t["role"], "url": U + t["path"], "worksFor": {"@id": U + "/#business"}} for t in team]
body = simple_hero(crumbs, "Meet the Team", "The people who answer your call, show up at your door and make it right.") + grid_section(cards_t, "team-grid") + cta_band()
write(path, page(path, "Meet Our Plumbing Team", desc, graph(path, "Our Team", desc, crumbs, people, "CollectionPage"), body, "/about/"))

for t in team:
    path = t["path"]
    crumbs = [("Home", "/"), ("About", "/about/"), ("Our Team", "/staff-profiles/"), (t["name"], path)]
    lead = f'{t["name"]}, {t["role"]} at Prestige Plumbing Werks in Burlington, CT.'
    extra = (" " + t["about"][0]) if t["about"] else ""
    d = lead + extra
    if len(d) > 158: d = d[:155].rsplit(" ", 1)[0] + "…"
    paras = "".join(f"<p>{E(a)}</p>" for a in t["about"])
    tag = f'<h2 class="h2 tagline">{E(t["tagline"])}</h2>' if t["tagline"] else ""
    person = {"@type": "Person", "@id": U + path + "#person", "name": t["name"], "jobTitle": t["role"], "worksFor": {"@id": U + "/#business"}}
    if t["photo"]: person["image"] = U + t["photo"][sorted(t["photo"], key=int)[-1]]["src"]
    rest = "".join(f'<a href="{o["path"]}">{E(o["name"])}</a>' for o in team if o is not t)
    photo = pic(t["photo"], t["name"], lazy=False, sz="(max-width:640px) 100vw, 420px") if t["photo"] else ""
    body = (simple_hero(crumbs, t["name"], t["role"])
            + f'<section class="sec"><div class="wrap person"><div class="person-img">{photo}</div><div class="prose">{tag}{paras}</div></div></section>'
            + f'<section class="sec"><div class="wrap split"><h2 class="h2">The rest of the team</h2><div class="pills">{rest}</div></div></section>'
            + cta_band())
    write(path, page(path, f'{t["name"]}, {t["role"]}', d, graph(path, t["name"], d, crumbs, [person], "ProfilePage"), body, "/about/"))

# ---------------------------------------------------------------- careers
c = MIG["careers"]
paras_all = []
for sc in c["sections"]:
    for ptxt in sc["paras"]:
        if ptxt not in paras_all: paras_all.append(ptxt)
path = "/about/careers/"
crumbs = [("Home", "/"), ("About", "/about/"), ("Careers", path)]
desc = "Plumbing careers at Prestige Plumbing Werks in Burlington, CT. Constant training, a team that has your back, and a simple motto: be better, do better."
ctas = (f'<div class="ph-ctas"><a class="btn btn-dark" href="tel:{BIZ["tel"]}">Call to apply</a>'
        f'<a class="btn btn-line" href="sms:{BIZ["tel"]}?&body=Hi%2C%20I%27d%20like%20to%20apply%20to%20Prestige%20Plumbing%20Werks.">Text us to apply</a></div>')
blocks = "".join(f'<div class="career-block"><h2 class="h2">{E(sc["title"][:1].upper() + sc["title"][1:])}</h2><p>{E(paras_all[i] if i < len(paras_all) else "")}</p></div>'
                 for i, sc in enumerate(c["sections"]))
crew = "".join(f'<a href="{t["path"]}">{E(t["name"])}</a>' for t in team)
body = (simple_hero(crumbs, c["title"], "Plumbing careers at Prestige Plumbing Werks in Burlington.", ctas)
        + f'<section class="sec"><div class="wrap careers"><div class="career-blocks">{blocks}</div>{round_img("tech-van")}</div></section>'
        + f'<section class="sec"><div class="wrap split"><h2 class="h2">Meet who you\'d work with</h2><div class="pills">{crew}</div></div></section>'
        + cta_band())
write(path, page(path, "Plumbing Careers in Burlington, CT", desc, graph(path, "Careers", desc, crumbs), body, "/about/"))

# ---------------------------------------------------------------- legal
LEGAL_DESC = {"privacy": "How Prestige Plumbing Werks collects, uses, protects and shares personal data from website visitors and customers.",
              "terms": "Terms and conditions for the Prestige Plumbing Werks website and text messaging program.",
              "sms": "SMS terms for text messages from Prestige Plumbing Werks, including message frequency and how to opt out."}
for key, lg in MIG["legal"].items():
    path = lg["path"]
    crumbs = [("Home", "/"), ("Privacy Policy", "/privacy-policy/"), ("SMS Terms", path)] if key == "sms" else [("Home", "/"), (lg["title"], path)]
    bodyhtml = re.sub(r'<p><a href="/">Home</a>\s*\|\s*<a href="/privacy-policy/">Privacy Policy</a></p>', "", lg["body"])
    body = simple_hero(crumbs, lg["title"], "") + f'<section class="sec"><div class="wrap"><div class="article legal">{bodyhtml}</div></div></section>'
    write(path, page(path, lg["title"], LEGAL_DESC[key], graph(path, lg["title"], LEGAL_DESC[key], crumbs), body, ""))
