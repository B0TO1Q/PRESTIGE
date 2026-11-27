# Client-side site search (noindex). Executed inside build.py after everything else.
def search_page():
    path = "/site-search/"
    crumbs = [("Home", "/"), ("Search", path)]
    idx = [[SERVICES[k]["name"], svc_path(k), SERVICES[k]["lede"]] for k in SVC_ORDER]
    idx += [[f'Plumber in {TOWNS[t]["name"]}', TOWNS[t]["path"], TOWNS[t]["intro"]] for t in TOWN_ORDER]
    idx += [[x["title"], x["path"], x["desc"]] for x in posts]
    idx += [[t["name"] + ", " + t["role"], t["path"], ""] for t in team]
    idx += [[n, p_, ""] for n, p_ in [("About", "/about/"), ("Golden Throne Club", "/golden-throne-club/"), ("Offers", "/offers/"),
                                       ("Reviews", "/reviews/"), ("FAQ", "/faq/"), ("Contact", "/contact-us/"), ("Careers", "/about/careers/"), ("Blog", "/blog/")]]
    d = "Search the Prestige Plumbing Werks website for services, towns, blog posts and team members."
    form = '<form class="search" role="search" onsubmit="return false"><label for="q" class="sr">Search the site</label><input id="q" class="in" type="search" placeholder="Try water heater, Avon or frozen pipes" autocomplete="off"></form>'
    js = ("<script>const IDX=" + json.dumps(idx) + """;
const q=document.getElementById('q'),out=document.getElementById('results'),root=document.querySelector('.badge').getAttribute('href');
function esc(s){return s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function run(){const v=q.value.trim().toLowerCase();const r=v?IDX.filter(x=>(x[0]+' '+x[2]).toLowerCase().includes(v)):[];
out.innerHTML=v&&!r.length?'<li class="none">No pages match that. Try a service or a town, or call 959-590-8065.</li>':r.slice(0,30).map(x=>'<li><a href="'+root+x[1].slice(1)+'"><b>'+esc(x[0])+'</b><span>'+esc(x[2])+'</span></a></li>').join('');}
q.addEventListener('input',run);const p=new URLSearchParams(location.search).get('q');if(p){q.value=p;run();}</script>""")
    body = simple_hero(crumbs, "Search", "", form) + '<section class="sec"><div class="wrap"><ul class="results" id="results" aria-live="polite"></ul></div></section>' + js
    write(path, page(path, "Search", d, graph(path, "Search", d, crumbs), body, "", robots="noindex, follow"))
search_page()
