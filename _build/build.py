"""Builds the portfolio site into OUT from data.py and the cropped images.
Run: python3 build.py OUT_DIR"""
import sys, os, shutil, html, json
import hashlib as _h
_HERE0 = __import__("os").path.dirname(__import__("os").path.abspath(__file__))
VER = _h.md5(b"".join(open(__import__("os").path.join(_HERE0, f), "rb").read() for f in ("site.css", "site2.css", "site.js"))).hexdigest()[:8]
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import SITE, CATS, STATUS, PROJECTS, ABOUT, ROLE, GLANCE, GLANCE_LABELS
try:
    from data import HIGHLIGHTS
except ImportError:
    HIGHLIGHTS = []
try:
    from data import INTRO_LINE, HL_PROCESS, STEP_POINTS
except ImportError:
    INTRO_LINE = None; HL_PROCESS = {}; STEP_POINTS = {}
try:
    from data import NOTES, NOTE_CREDIT
except ImportError:
    NOTES = []; NOTE_CREDIT = ('','')

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "out")
CROPS = os.path.join(HERE, "crops")
BASE_URL = "https://yc62794.github.io/"
e = lambda s: html.escape(s or "", quote=True)

def T(pair, tag="span", cls=""):
    """Bilingual text: both languages in the markup, CSS shows one."""
    ko, en = pair
    c = f' {cls}' if cls else ''
    if ko == en:
        return f'<{tag} class="b{c}">{e(ko)}</{tag}>'
    return f'<{tag} class="ko{c}" lang="ko">{e(ko)}</{tag}><{tag} class="en{c}" lang="en">{e(en)}</{tag}>'

def paras(pair):
    out = []
    for lang, txt in zip(("ko", "en"), pair):
        def _p(x):
            if x.startswith("## "): return f'<p class="ph">{e(x[3:])}</p>'
            if x.startswith("@ "): return f'<p class="pm">{e(x[2:])}</p>'
            return f"<p>{e(x)}</p>"
        ps = "".join(_p(x) for x in txt.split("\n") if x.strip())
        out.append(f'<div class="{lang}" lang="{lang}">{ps}</div>')
    return "".join(out)

# ---------- images
SIZES = {}
def img(key):
    if key in SIZES: return SIZES[key]
    src = os.path.join(CROPS, key + ".webp")
    im = Image.open(src)
    os.makedirs(os.path.dirname(f"{OUT}/img/t/{key}"), exist_ok=True)
    os.makedirs(os.path.dirname(f"{OUT}/img/{key}"), exist_ok=True)
    shutil.copyfile(src, f"{OUT}/img/{key}.webp")
    t = im.copy(); t.thumbnail((1200, 1200), Image.LANCZOS)
    t.save(f"{OUT}/img/t/{key}.webp", "WEBP", quality=82, method=5)
    SIZES[key] = (im.width, im.height, t.width, t.height)
    return SIZES[key]

def mimg(key):
    """Image for the sliding row behind the home intro: 640 px tall, light file."""
    out = f"{OUT}/img/m/{key}.webp"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im = Image.open(os.path.join(CROPS, key + ".webp")).convert("RGB")
    w = round(im.width * 640 / im.height)
    im.resize((w, 640), Image.LANCZOS).save(out, "WEBP", quality=60, method=5)
    return f"{key}:{w}"

STH = {}
def sthumb(key):
    """Small thumbnail for the list view (about 240 px wide)."""
    if key in STH: return STH[key]
    out = f"{OUT}/img/s/{key}.webp"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    t = Image.open(os.path.join(CROPS, key + ".webp")); t.thumbnail((240, 240), Image.LANCZOS)
    t.save(out, "WEBP", quality=80, method=5)
    STH[key] = (t.width, t.height)
    return STH[key]

# ---------- ordering
import re as _re
def _start(p):
    """Start month from the Korean date (2024.05 – 11 -> 2024-05). A bare year in the same year as the
    sort key takes the sort key's month; an earlier bare year sorts to the start of that year."""
    m = _re.match(r"(\d{4})(?:\.(\d{2}))?", p["date"][0])
    y, mo = m.group(1), m.group(2)
    if not mo: mo = p["sort"][5:7] if p["sort"][:4] == y else "00"
    return f"{y}-{mo}"
dated = sorted([p for p in PROJECTS if not p["sort"].startswith("school")], key=lambda p: p["sort"], reverse=True)
# within each year, newest start date first (ties keep the old order)
dated = sorted(dated, key=lambda p: (p["sort"][:4], _start(p), p["sort"]), reverse=True)
school = sorted([p for p in PROJECTS if p["sort"].startswith("school")], key=lambda p: p["sort"])
ORDER = dated + school
def group(p): return "school" if p["sort"].startswith("school") else p["sort"][:4]
GROUPS = []
for p in ORDER:
    g = group(p)
    if not GROUPS or GROUPS[-1][0] != g: GROUPS.append((g, []))
    GROUPS[-1][1].append(p)
# pictures for the project cards, the list, and the previous/next links, where the cover does not fit the 4:3 shape
CARD_PIC = {"mini-pc-case": "minipc/thumb", "flowork": "flowork/thumb", "music-box": "orgel/r-front", "popshot-snowboard": "ps/thumb", "small-air-fresheners": "saf/thumb", "duraas": "dur/thumb",
            "wall-body-sanitizer": "wbs/s-b", "spherical-speaker": "sph/thumb", "renault-dealership": "rn/thumb", "nerf-blaster": "nf/r-177", "yc-logo": "yc/thumb"}
def card_pic(p): return CARD_PIC.get(p["id"], p["cover"])
# first screen: products shown beside the introduction, in this order
TOP_SHOTS = [("airworks", "airworks/cover"), ("cozyme", "cosyme/cover-grey"), ("scinco", "scinco/f-34"), ("flowork", "flowork/top"),
             ("car-uv-purifier", "uv/cover"), ("moinee", "moinee/cover"), ("sonicdutch", "sd/cover"), ("woori-enc", "woori/cover"),
             ("led-skin-care", "led/cover"), ("ai-magsafe", "aims/cover")]
PROOF = [("디자인 전문회사 3곳, 경력 3년 이상", "3+ years at 3 design studios"), ("판매 중인 제품 3개", "3 products on sale")]  # the second one has the green dot of the "On sale" tag
# availability: (short line on the first screen, full line in Contact). Set to None once a job is found, and both lines disappear
AVAILABLE = (("정규직 구직 중 · 한 달 이내 입사 가능", "Open to full-time roles · Can start within a month"),
             ("정규직 산업디자이너 자리를 찾고 있습니다. 국내와 해외, 재택근무 모두 가능하고 한 달 이내에 입사할 수 있습니다.",
              "I’m looking for a full-time industrial design role, in Korea or abroad, on-site or remote. I can start within a month."))
RECENT_FROM = "2024"  # first year shown before the "earlier projects" button
def glabel(g): return ("학창 시절", "School years") if g == "school" else (g, g)
def gshort(g): return "2013–19" if g == "school" else g

DIAMOND = '<svg viewBox="0 0 40 28" aria-hidden="true"><rect x="16" y="2" width="17" height="17" rx="4" transform="rotate(45 24.5 10.5)" fill="none" stroke="currentColor" stroke-width="2"/><rect x="4" y="2" width="17" height="17" rx="4" transform="rotate(45 12.5 10.5)" fill="currentColor"/></svg>'

HEAD_JS = "<script>(function(){var l;try{l=localStorage.getItem('lang')}catch(e){}if(l!=='ko'&&l!=='en'){l=/^ko/i.test(navigator.language||'')?'ko':'en'}var d=document.documentElement;d.dataset.lang=l;d.lang=l})()</script>"

GOOGLE_TAG = """<!-- Owner switch: ?count=off stops counting this browser on both sites, ?count=on starts again -->
<script>
(function(){
  var q = /[?&]count=(on|off)(&|$)/.exec(location.search), off = false;
  try {
    if (q) q[1] === 'off' ? localStorage.setItem('nocount', '1') : localStorage.removeItem('nocount');
    off = localStorage.getItem('nocount') === '1';
  } catch (e) {}
  if (off) {
    window['ga-disable-G-DQCKEGTHSQ'] = true;
    var m = document.createElement('meta');
    m.httpEquiv = 'Content-Security-Policy';
    m.content = "script-src 'self' 'unsafe-inline' 'unsafe-eval' blob: data:";
    document.head.appendChild(m);
  }
  if (q) addEventListener('DOMContentLoaded', function(){
    var d = document.createElement('div');
    d.setAttribute('role', 'status');
    d.style.cssText = 'position:fixed;left:16px;right:16px;bottom:24px;z-index:9999;margin:auto;max-width:440px;padding:16px 20px;border-radius:14px;background:#f2f2ee;color:#161618;font:600 15px/1.5 Pretendard,sans-serif;text-align:center;box-shadow:0 8px 30px rgba(0,0,0,.4)';
    d.textContent = off ? '이 브라우저의 방문은 이제 집계되지 않습니다. / Visits from this browser are no longer counted.' : (q[1] === 'on' ? '이 브라우저의 방문을 다시 집계합니다. / Visits from this browser are counted again.' : '설정을 저장하지 못했습니다. / Could not save the setting in this browser.');
    document.body.appendChild(d);
    setTimeout(function(){ d.remove(); }, 9000);
  });
})();
</script>
<!-- Google tag (gtag.js); no cookies for visitors in the EEA, UK and Switzerland -->
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('consent', 'default', {ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied', region: ['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IE','IT','LV','LT','LU','MT','NL','PL','PT','RO','SK','SI','ES','SE','IS','LI','NO','GB','CH']});
gtag('js', new Date());
gtag('config', 'G-DQCKEGTHSQ');
</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-DQCKEGTHSQ"></script>"""

# Card picture grows into the project page's top picture (and back). Browsers without
# cross-page view transitions ignore all of this and just open the page.
MORPH_JS = """<script>
(()=>{
const pid=u=>{const m=new URL(u,location.href).pathname.match(/\\/work\\/([^\\/]+)\\.html$/);return m&&m[1]};
const home=u=>/\\/(index\\.html)?$/.test(new URL(u,location.href).pathname)&&!/\\/notes\\//.test(u);
const seen=el=>{const r=el.getBoundingClientRect();return r.width>0&&r.bottom>90&&r.top<innerHeight-40};
const card=()=>{const m=/^#([hp]-[\\w-]+)$/.exec(location.hash);return m&&document.getElementById(m[1])};
let hit=null;
// "All work" / "Highlights": if the card on the home page was the last stop, go back to that exact spot
addEventListener('click',e=>{
  const a=e.target.closest&&e.target.closest('a');if(!a||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
  try{
    if(home(location.href)&&pid(a.href)){sessionStorage.setItem('card',a.closest('#hl,.tl')?pid(a.href):'');sessionStorage.setItem('cardY',scrollY)}
    if(a.matches('a.back')&&pid(location.href)&&sessionStorage.getItem('card')===pid(location.href)&&window.navigation&&navigation.currentEntry){
      const p=navigation.entries()[navigation.currentEntry.index-1];
      if(p&&p.url&&home(p.url)){e.preventDefault();history.back()}}
  }catch(x){}});
addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a.hl,a.tile');hit=a?a.querySelector('.im'):null},true);
const pick=(from,to)=>{
  const here=pid(location.href);
  if(here&&(pid(from)===here?home(to):home(from))){const h=document.getElementById('hero');return h&&seen(h)?h:null}
  if(!home(location.href))return null;
  const id=pid(to)||pid(from);if(!id)return null;
  if(hit&&seen(hit))return hit;
  const back=pid(from)===id,c=back&&card();
  if(c&&!seen(c.querySelector('.im')))c.scrollIntoView({block:'center',behavior:'instant'});
  if(c&&seen(c.querySelector('.im')))return c.querySelector('.im');
  const find=()=>[...document.querySelectorAll('a.hl .im,a.tile .im')].find(x=>pid(x.closest('a').href)===id&&seen(x))||null;
  let x=find();
  // page was reloaded on the way back and has not scrolled yet: put it where the visitor left it
  if(!x&&back&&!c)try{if(sessionStorage.getItem('card')===id){scrollTo({top:+sessionStorage.getItem('cardY')||0,behavior:'instant'});x=find()}}catch(y){}
  return x};
const run=(e,from,to)=>{
  const vt=e.viewTransition;if(!vt)return;
  const el=from&&to?pick(from,to):null;
  if(!el){vt.skipTransition();return}
  el.style.viewTransitionName='cover';document.documentElement.dataset.vt=pid(location.href)?'in':'back';
  vt.finished.finally(()=>{el.style.viewTransitionName=''})};
addEventListener('pageswap',e=>{if(e.activation)run(e,location.href,e.activation.entry.url)});
addEventListener('pagereveal',e=>{const a=window.navigation&&navigation.activation;run(e,a&&a.from&&a.from.url,location.href);hit=null});
})();
</script>"""

def head(title, desc, rel, img_url, url, extra=""):
    return f"""<!DOCTYPE html>
<html lang="ko" data-lang="ko">
<head>
<meta charset="utf-8">
{GOOGLE_TAG}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{e(img_url)}">
<meta property="og:url" content="{e(url)}">
<meta name="theme-color" content="#1a1a1c">
<link rel="icon" type="image/png" href="{rel}assets/favicon.png">
<link rel="apple-touch-icon" href="{rel}assets/apple-touch-icon.png">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="{rel}assets/site.css?v={VER}">
{HEAD_JS}{MORPH_JS}{extra}
</head>
<body>"""

def bar(rel, here):
    home = f"{rel}index.html"
    links = [("highlights", ("주요 작업", "Highlights"), f"{home}#highlights"), ("work", ("전체 작업", "Work"), f"{home}#work"), ("about", ("소개", "About"), f"{home}#about"),
             ("contact", ("연락처", "Contact"), f"{home}#contact"), ("notes", ("노트", "Notes"), f"{rel}notes/index.html")]
    nav = "".join(f'<a href="{h}"{" class=on" if here==k else ""}>{T(v)}</a>' for k, v, h in links)
    return f"""<header class="bar"><div class="wrap">
<a class="brand" href="{home}"><img src="{rel}assets/logo.png" alt="" width="34" height="34"><span class="nm">{T(SITE['name'])}</span><small>{T(SITE['role'])}</small></a>
<nav class="nav" aria-label="Main">{nav}</nav>
<div class="lang" role="group" aria-label="Language"><button type="button" data-l="ko" aria-pressed="false">한</button><button type="button" data-l="en" aria-pressed="false">EN</button></div>
</div></header>"""

def foot(rel):
    return f"""<div class="pattern" aria-hidden="true"></div><footer><div class="wrap"><span>© <span id="yr">2027</span> {T(SITE['name'])}</span><span>{T(SITE['role'])} · {T(('대한민국','South Korea'))}</span></div></footer>
<script src="{rel}assets/site.js?v={VER}"></script>
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "4e5f0f21d9114865952fa65a0bcf9203"}}'></script><!-- End Cloudflare Web Analytics -->
</body></html>"""

def status_tag(p): return f'<span class="tag {p["status"]}">{T(STATUS[p["status"]])}</span>'

# ---------- home
def build_home():
    # first screen: finished products, one at a time, beside the introduction (nothing behind the text)
    shots = []
    for i, (pid, key) in enumerate(TOP_SHOTS):
        p = next(x for x in PROJECTS if x["id"] == pid); w, h, tw, th = img(key)
        src = f'src="img/t/{key}.webp" fetchpriority="high" loading="lazy"' if i == 0 else f'data-src="img/t/{key}.webp"'
        shots.append(f'''<a class="shot{' on' if i == 0 else ''} s-{pid}" href="work/{pid}.html"><img {src} alt="{e(p['title'][0])}" data-alt-ko="{e(p['title'][0])}" data-alt-en="{e(p['title'][1])}" width="{tw}" height="{th}" decoding="async"><span class="sc"><b>{T(p['title'])}</b>{status_tag(p)}</span></a>''')
    hello = f"""<section class="hello"><div class="stage">{''.join(shots)}</div><div class="wrap">
<h1><span class="ko" lang="ko">안녕하세요,<br><em>정예찬입니다.</em></span><span class="en" lang="en">Hello, stranger.<br><em>I’m Ye-Chan.</em></span></h1>
<p class="say"><span class="ko" lang="ko">컨셉부터 양산까지, 제품을 디자인합니다.</span><span class="en" lang="en">I design products from concept to production.</span></p>
{T(INTRO_LINE,'p','say2') if INTRO_LINE else ''}
<ul class="proof">{''.join(f'<li>{T(x)}</li>' for x in PROOF + ([AVAILABLE[0]] if AVAILABLE else []))}</ul>
<div class="links hdl"><a class="btn solid" href="files/YeChan-Jeoung-Portfolio-2026.pdf" download="YC Portfolio 2026.pdf">{T(('포트폴리오 PDF (요약본) ↓','Portfolio PDF (Short) ↓'))}</a><a class="btn ko" lang="ko" href="files/YeChan-Jeoung-Resume-KR.pdf" download="정예찬_이력서_산업디자이너.pdf">이력서 PDF ↓</a><a class="btn en" lang="en" href="files/YeChan-Jeoung-Resume-EN.pdf" download="Ye-Chan Jeoung Resume.pdf">Résumé PDF ↓</a></div>
<div class="facts"><span><b>{T(SITE['role'])}</b></span><span>{T(('대한민국','South Korea'))}</span><span>{T(('한국어 · 영어','Korean · English'))}</span></div>
</div><button type="button" class="stage-b" hidden aria-pressed="false"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path class="pa" d="M4 3h3v10H4zM9 3h3v10H9z"/><path class="pl" d="M4.5 2.5 13 8l-8.5 5.5z"/></svg><span class="sr">{T(('사진 넘김 멈추기','Pause the pictures'))}</span></button></section>"""

    counts = {k: sum(1 for p in PROJECTS if p["cat"] == k) for k in CATS}
    fbtn = f'<button type="button" data-f="all" aria-pressed="true">{T(("전체","All"))}<span class="n">{len(PROJECTS)}</span></button>'
    fbtn += "".join(f'<button type="button" data-f="{k}" aria-pressed="false">{T(v)}<span class="n">{counts[k]}</span></button>' for k, v in CATS.items())
    # narrow screens: one button that opens the same filters as large touch buttons
    fopen = (f'<button type="button" class="fo" aria-expanded="false" aria-controls="fb">{T(("분야","Type"))}<b>{T(("전체","All"))}<span class="n">{len(PROJECTS)}</span></b>'
             '<svg viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1.5l5 5 5-5"/></svg></button>')
    BY_ID = {p["id"]: p for p in PROJECTS}
    hcards = []
    for pid, line in HIGHLIGHTS:
        p = BY_ID[pid]
        w, h, tw, th = img(p["cover"])
        fl = [(("제작 방식", "Process"), T(HL_PROCESS[pid])) if pid in HL_PROCESS else None,
              (("결과", "Outcome"), status_tag(p))]
        facts = '<dl class="hf">' + "".join(f"<div><dt>{T(k)}</dt><dd>{v}</dd></div>" for k, v in (x for x in fl if x)) + '</dl>'
        hcards.append(f"""<a class="hl" id="h-{p['id']}" href="work/{p['id']}.html?from=highlights">
<div class="im"><img src="img/t/{p['cover']}.webp" alt="{e(p['title'][0])}" data-alt-ko="{e(p['title'][0])}" data-alt-en="{e(p['title'][1])}" width="{tw}" height="{th}" loading="lazy" decoding="async"></div>
<div class="hc"><b>{T(p['title'])}</b>{T(line,'span','hs')}{facts}</div></a>""")
    highlights = f"""<div id="highlights" class="anchor"></div><section class="hls" id="hl" aria-labelledby="hl-h"><div class="wrap">
<div class="yr-h"><h2 id="hl-h">{DIAMOND}{T(('주요 작업','Highlights'))}</h2><span class="n">{len(hcards)}</span></div>
<div class="hgrid">{''.join(hcards)}</div>
</div></section>""" if hcards else ""
    vbtn = (f'<div class="vw" role="group" aria-label="View"><button type="button" data-v="grid" aria-pressed="true" title="Grid">'
            f'<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M1 1h6v6H1zM9 1h6v6H9zM1 9h6v6H1zM9 9h6v6H9z"/></svg>{T(("격자","Grid"))}</button>'
            f'<button type="button" data-v="list" aria-pressed="false" title="List">'
            f'<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M1 2h14v2H1zM1 7h14v2H1zM1 12h14v2H1z"/></svg>{T(("목록","List"))}</button></div>')
    filters = f'<div id="work" class="anchor"></div><div class="filters"><div class="wrap">{fopen}<div class="fb" id="fb" role="group" aria-label="Filter">{fbtn}</div>{vbtn}</div></div>'

    # the list opens with the latest years; earlier ones sit behind one button (without JavaScript everything shows)
    OLD = [g for g, _ in GROUPS if g < RECENT_FROM]
    n_old = sum(len(ps) for g, ps in GROUPS if g in OLD)
    HIDE = ("이전 작업 접기", "Hide earlier projects")
    less = f'<div class="more end"><button type="button">{T(HIDE)}<svg viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1.5l5 5 5-5"/></svg></button></div>'
    more = (f'<div class="more"><button type="button" aria-expanded="false"><span class="sh">{T((f"이전 작업 {n_old}개 더 보기", f"Show {n_old} earlier projects"))}</span><span class="hd">{T(HIDE)}</span>'
            f'<small>{OLD[-1]}–{OLD[0]}</small><svg viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1.5l5 5 5-5"/></svg></button></div>'
            "<script>(()=>{let o;try{o=sessionStorage.getItem('older')}catch(e){}const h=/^#[py][\\w-]+$/.test(location.hash)&&location.hash.slice(1);"
            "document.currentScript.closest('.tl').dataset.at=h||'';document.currentScript.closest('.tl').classList.add(o?'open':'short')})()</script>")
    groups = []
    for g, ps in GROUPS:
        old = g in OLD
        tiles = []
        for p in ps:
            w, h, tw, th = img(card_pic(p))
            ar = round(w / h, 3)
            tiles.append(f"""<a class="tile" id="p-{p['id']}" data-c="{p['cat']}" href="work/{p['id']}.html" style="--ar:{ar}">
<div class="im"><img src="img/t/{card_pic(p)}.webp" alt="{e(p['title'][0])}" data-alt-ko="{e(p['title'][0])}" data-alt-en="{e(p['title'][1])}" width="{tw}" height="{th}" loading="lazy" decoding="async"></div>
<div class="cap"><b>{T(p['title'])}</b>{T(ROLE[p['id']],'span','rl') if p['id'] in ROLE else ''}{status_tag(p)}</div></a>""")
        trs = "".join(f'<tr data-c="{p["cat"]}"><td class="d">{T(p["date"])}</td><td class="t"><a href="work/{p["id"]}.html" tabindex="-1" aria-hidden="true"><img src="img/s/{card_pic(p)}.webp" alt="" width="{sthumb(card_pic(p))[0]}" height="{sthumb(card_pic(p))[1]}" loading="lazy" decoding="async"></a></td><td class="w"><a href="work/{p["id"]}.html">{T(p["title"])}</a></td>'
                      f'<td class="c">{T(CATS[p["cat"]])}</td><td class="r">{T(ROLE[p["id"]]) if p["id"] in ROLE else ""}</td><td class="s">{status_tag(p)}</td></tr>' for p in ps)
        lst = (f'<table class="lst"><thead><tr><th class="d">{T(("기간","Date"))}</th><th class="t"><span class="vh">{T(("사진","Picture"))}</span></th><th class="w">{T(("작업","Work"))}</th>'
               f'<th class="c">{T(("분야","Type"))}</th><th class="r">{T(("역할","Role"))}</th><th class="s">{T(("결과","Outcome"))}</th></tr></thead><tbody>{trs}</tbody></table>')
        if old and g == OLD[0]: groups.append(more)
        groups.append(f"""<section class="yr{' old' if old else ''}" id="y{g}" data-y="{gshort(g)}">
<div class="yr-h"><h2>{DIAMOND}{T(glabel(g))}</h2><span class="n">{len(ps)}</span></div>
<div class="row">{''.join(tiles)}</div>{lst}</section>""")
    rail = "".join(f'<a href="#y{g}">{gshort(g)}</a>' for g, _ in GROUPS)
    if hcards: rail = f'<a href="#hl">{T(("주요 작업","Highlights"))}</a>' + rail
    all_line = f"<p class=\"all-line\">{T((f'최근 작업에서 학생 때 과제까지 {len(PROJECTS)}개 프로젝트를 모두 볼 수 있습니다.', f'Browse all {len(PROJECTS)} projects, from student work to the latest.'))}</p>"
    timeline = f"""<div class="wrap tl">{all_line}{"".join(groups)}{less}<script>(()=>{{const t=document.currentScript.parentNode,h=t.dataset.at&&document.getElementById(t.dataset.at);if(h&&h.closest('.old'))t.classList.replace('short','open')}})()</script></div><nav class="rail" aria-label="Years">{rail}</nav>"""

    A = ABOUT
    dl = lambda rows: "<dl>" + "".join(f"<dt>{T(d)}</dt><dd><b>{T(a)}</b><span>{T(b)}</span></dd>" for d, a, b in rows) + "</dl>"
    about = f"""<section class="sec" id="about"><div class="wrap">
<h2 class="sec-h">{T(('소개','About'))}</h2>
<div class="about">
<div>{T(A['intro'],'p','lead')}{T(A['intro2'],'p','lead l2')}</div>
<div class="cv">
<h3>{T(('경력','Experience'))}</h3>{dl(A['exp'])}
<h3>{T(('학력 · 병역','Education · Service'))}</h3>{dl(A['edu'])}
<h3>{T(('툴','Tools'))}</h3><dl class="tools">{''.join(f"<dt>{T(d)}</dt><dd>{T(v)}</dd>" for d, v in A['tools'])}</dl>
<h3>{T(('수상','Award'))}</h3>{T(A['award'],'p')}
</div></div></div></section>"""
    contact = f"""<section class="sec contact" id="contact"><div class="wrap">
<div class="ct"><div><h2>{T(('좋은 제품, 함께 만들어요.','Let’s make something real.'))}</h2>
{T(AVAILABLE[1],'p','avail') if AVAILABLE else ''}
<div class="links"><a class="btn solid" href="mailto:{SITE['email']}">{e(SITE['email'])}</a><a class="btn" href="{SITE['linkedin']}" target="_blank" rel="noopener">LinkedIn ↗</a></div>
<div class="links dl"><a class="btn" href="files/YeChan-Jeoung-Portfolio-2026.pdf" download="YC Portfolio 2026.pdf">{T(('포트폴리오 PDF (요약본) ↓','Portfolio PDF (Short) ↓'))}</a><a class="btn" href="files/YeChan-Jeoung-Portfolio-2026-Long.pdf" download="YC Portfolio 2026 (Long).pdf">{T(('포트폴리오 PDF (상세본) ↓','Portfolio PDF (Long) ↓'))}</a><a class="btn ko" lang="ko" href="files/YeChan-Jeoung-Resume-KR.pdf" download="정예찬_이력서_산업디자이너.pdf">이력서 PDF ↓</a><a class="btn en" lang="en" href="files/YeChan-Jeoung-Resume-EN.pdf" download="Ye-Chan Jeoung Resume.pdf">Résumé PDF ↓</a><a class="btn ko" lang="ko" href="files/YeChan-Jeoung-Career-Description-KR.pdf" download="정예찬_경력기술서_산업디자이너.pdf">경력기술서 PDF ↓</a></div></div>
<img class="seal" src="assets/seal.png" alt="정예찬 seal" width="240" height="240" loading="lazy"></div>
</div></section>"""

    desc = "정예찬 Ye-Chan Jeoung — 산업디자이너 Industrial Designer. 컨셉부터 양산까지 — CAD, 시제품, DFM. Concept to production — CAD, prototyping, DFM."
    page = head("정예찬 Ye-Chan Jeoung — 산업디자이너 · Industrial Designer", desc, "", BASE_URL + "og.jpg", BASE_URL, '<link rel="expect" href="#contact" blocking="render">') + bar("", "work") + \
        f'<main>{hello}{highlights}<div class="works">{filters}{timeline}</div>{about}{contact}</main>' + foot("")
    open(f"{OUT}/index.html", "w").write(page)

def name_pictures(media, h):
    """Give every picture that opens larger a name for screen readers: the section title and its place in the section."""
    pat = r'(data-lb><img [^>]*?)alt=""'
    total = len(_re.findall(pat, media)); k = 0
    def put(m):
        nonlocal k
        k += 1
        ko, en = (e(f"{h[0]}, 이미지" + (f" {k}/{total}" if total > 1 else "")), e(f"{h[1]}, picture" + (f" {k} of {total}" if total > 1 else "")))
        return f'{m[1]}alt="{ko}" data-alt-ko="{ko}" data-alt-en="{en}"'
    return _re.sub(pat, put, media)

def brief(t, n=200):
    """Text for search results and shared links: whole sentences only, so it never stops halfway."""
    t = " ".join(t.split())
    if len(t) <= n: return t
    cut = max((m.end() for m in _re.finditer(r'[.!?]["”’)]?(?= )', t[:n + 1])), default=0)
    return t[:cut] if cut >= 50 else t[:t[:n].rfind(" ")].rstrip(",;:—– ") + "…"

PAUSE = ('<button type="button" class="vp" hidden aria-pressed="false"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path class="pa" d="M4 3h3v10H4zM9 3h3v10H9z"/><path class="pl" d="M4.5 2.5 13 8l-8.5 5.5z"/></svg>'
         f'<span class="sr">{T(("영상 멈추기", "Pause the video"))}</span></button>')

def render_steps(sections, points=None):
    steps = []
    for n, s in enumerate(sections, 1):
        keys = s.get("imgs") or ([s["img"]] if s.get("img") else [])
        if s.get("left"):
            from math import lcm
            L_, R_ = s["left"], s["right"]; nrows = lcm(len(L_), len(R_))
            cells = []
            for col, arr, cls in ((1, L_, "ct"), (2, R_, "")):
                for k in arr:
                    sw, sh, tw, th = img(k)
                    cells.append(f'<a class="{cls}" style="grid-column:{col};grid-row:span {nrows // len(arr)}" href="../img/{k}.webp" data-lb><img src="../img/t/{k}.webp" alt="" width="{tw}" height="{th}" loading="lazy" decoding="async"></a>')
            colsmedia = f'<div class="gal cols" style="grid-template-rows:repeat({nrows},1fr)">{"".join(cells)}</div>'
        else:
            colsmedia = ""
        media = colsmedia
        if s.get("video"):
            vlist = s["video"] if isinstance(s["video"], list) else [s["video"]]
            vattr = 'autoplay muted loop playsinline preload="auto"' if s.get("autoplay") else 'controls muted loop playsinline preload="none"'
            for v in vlist:
                os.makedirs(os.path.dirname(f"{OUT}/img/{v}"), exist_ok=True)
                shutil.copyfile(os.path.join(CROPS, v + ".mp4"), f"{OUT}/img/{v}.mp4")
                pw, ph, _, _ = img(v + "-poster")
                media += f'<div class="im vid"><video src="../img/{v}.mp4" poster="../img/{v}-poster.webp" width="{pw}" height="{ph}" {vattr}></video>{PAUSE if s.get("autoplay") else ""}</div>'
            if len(vlist) > 1 and not keys:
                media = f'<div class="stack">{media}</div>'
        if s.get("videos"):
            vrows = []
            vs = s["videos"]
            for r in range(0, len(vs), 2):
                cells = []
                for v in vs[r:r + 2]:
                    os.makedirs(os.path.dirname(f"{OUT}/img/{v}"), exist_ok=True)
                    shutil.copyfile(os.path.join(CROPS, v + ".mp4"), f"{OUT}/img/{v}.mp4")
                    pw, ph, _, _ = img(v + "-poster")
                    cells.append(f'<div class="vc" style="flex:{pw / ph:.4f} 1 0"><video src="../img/{v}.mp4" poster="../img/{v}-poster.webp" width="{pw}" height="{ph}" controls muted loop playsinline preload="none"></video></div>')
                vrows.append(f'<div class="vrow">{"".join(cells)}</div>')
            media += f'<div class="vgal">{"".join(vrows)}</div>'
        if len(keys) == 1:
            sw, sh, _, _ = img(keys[0])
            media += f'<div class="im"><a href="../img/{keys[0]}.webp" data-lb><img src="../img/{keys[0]}.webp" alt="" width="{sw}" height="{sh}" loading="lazy" decoding="async"></a></div>'
        elif keys:
            cells = []; dims = [img(k) for k in keys]
            alltall = all(d[1] > d[0] for d in dims)
            for j, k in enumerate(keys):
                sw, sh, tw, th = dims[j]
                big = (j == 0 and len(keys) % 2 == 1 and s.get("layout") not in ("three", "five"))
                cls = ("big " if big else "") + ("tall" if sh > sw and not alltall else "") + (" fit" if k in (s.get("fit") or []) else "")
                src = f"../img/{k}.webp" if big else f"../img/t/{k}.webp"
                cells.append(f'<a class="{cls.strip()}" href="../img/{k}.webp" data-lb><img src="{src}" alt="" width="{sw if big else tw}" height="{sh if big else th}" loading="lazy" decoding="async"></a>')
            if s.get("layout") == "stack-tall":
                cells = []
                for j, k in enumerate(keys):
                    sw, sh, tw, th = dims[j]
                    cells.append(f'<a class="{"tl" if j == len(keys) - 1 else ""}" href="../img/{k}.webp" data-lb><img src="../img/t/{k}.webp" alt="" width="{tw}" height="{th}" loading="lazy" decoding="async"></a>')
                media += f'<div class="gal lt">{"".join(cells)}</div>'
            elif s.get("layout") == "col":
                cells = []
                caps = s.get("caps") or [None] * len(keys)
                for j, k in enumerate(keys):
                    sw, sh, tw, th = dims[j]
                    cap = f'<figcaption>{T(caps[j])}</figcaption>' if caps[j] else ""
                    cells.append(f'<figure><a href="../img/{k}.webp" data-lb><img src="../img/{k}.webp" alt="" width="{sw}" height="{sh}" loading="lazy" decoding="async"></a>{cap}</figure>')
                media += f'<div class="gal col">{"".join(cells)}</div>'
            elif s.get("layout") == "rows":
                cells = []
                for j, k in enumerate(keys):
                    sw, sh, tw, th = dims[j]
                    cells.append(f'<a href="../img/{k}.webp" data-lb><img src="../img/{k}.webp" alt="" width="{sw}" height="{sh}" loading="lazy" decoding="async"></a>')
                media += f'<div class="gal rows">{"".join(cells)}</div>'
            else:
                media += f'<div class="gal{" tall" if alltall else ""}{(" " + s["layout"]) if s.get("layout") in ("three", "five") else ""}{" wide" if s.get("wide") else ""}">{"".join(cells)}</div>'
        if s.get("imgs2"):
            k2 = s["imgs2"]; d2 = [img(k) for k in k2]
            at2 = all(d[1] > d[0] for d in d2)
            c2 = [f'<a href="../img/{k}.webp" data-lb><img src="../img/t/{k}.webp" alt="" width="{d[2]}" height="{d[3]}" loading="lazy" decoding="async"></a>' for k, d in zip(k2, d2)]
            g2c = s.get("layout2") or ("three" if len(k2) == 3 else "rows")
            media += f'<div class="gal {g2c}{" tall" if at2 and g2c == "three" else ""} g2">{"".join(c2)}</div>'
            media = f'<div class="gstack">{media}</div>'
        if s.get("video") and keys:
            media = f'<div class="stack">{media}</div>'
        yt = f'<a class="ext" href="{e(s["yt"])}" target="_blank" rel="noopener">{T(("유튜브에서 소리와 함께 보기 ↗", "Watch on YouTube, with sound ↗"))}</a>' if s.get("yt") else ""
        if s.get("link"):
            yt += f'<a class="ext" href="{e(s["link"][0])}" target="_blank" rel="noopener">{T(s["link"][1])}</a>'
        if s.get("store"):
            yt += f'<a class="ext" href="{e(s["store"])}" target="_blank" rel="noopener">{T(("페블 앱 스토어에서 보기 ↗", "View on the Pebble app store ↗"))}</a>'
        part = f'<div class="part">{T(s["part"],"h3")}</div>' if s.get("part") else ""
        if s.get("pairs"):
            prs = []
            for q in s["pairs"]:
                sw, sh, tw, th = img(q["img"])
                prs.append(f'<div class="pair"><div class="pt">{paras(q["t"])}</div><a href="../img/{q["img"]}.webp" data-lb><img src="../img/{q["img"]}.webp" alt="" width="{sw}" height="{sh}" loading="lazy" decoding="async"></a></div>')
            media += f'<div class="pairs">{"".join(prs)}</div>'
        media = name_pictures(media, s['h'])
        pt = points[n - 1] if points and n - 1 < len(points) and points[n - 1] else None
        ptl = T(pt, 'p', 'pt1') if pt else ""
        steps.append(f"""{part}<section class="step{' flow' if s.get('flow') else ''}" id="s{n}"><div class="txt"><h2><i>{n:02d}</i>{T(s['h'])}</h2>{ptl}{paras(s['body'])}{yt}</div>
{media}</section>""")
    return steps

# ---------- project pages
def build_project(i, p):
    w, h, tw, th = img(p["cover"])
    rows = "".join(f"<div><dt>{T(k)}</dt><dd>{T(v).replace(chr(10), '<br>')}</dd></div>" for k, v in
                   [(("연도", "Year"), p.get("date_page", p["date"])), (("소속", "Studio"), p["org"])] + list(p.get("meta", [])))
    link = ""
    if p.get("link"):
        lab = p.get("link_lab") or (("영상 보기 ↗", "Watch the video ↗") if "youtube" in p["link"] else ("제품 페이지 ↗", "Product website ↗"))
        link = f'<a class="ext" href="{e(p["link"])}" target="_blank" rel="noopener">{T(lab)}</a>'
    if p.get("links"):  # several links side by side: [(url, (ko, en)), ...]
        link = '<div style="display:flex;flex-wrap:wrap;column-gap:24px">' + "".join(f'<a class="ext" href="{e(u)}" target="_blank" rel="noopener">{T(lab)}</a>' for u, lab in p["links"]) + '</div>'
    secs = p.get("sections", [])
    steps = render_steps(secs, STEP_POINTS.get(p["id"]))
    if len(secs) >= 3:
        toc = "".join(f'<a href="#s{n}"><i>{n:02d}</i>{T(s["h"])}</a>' for n, s in enumerate(secs, 1))
        stepblock = f'<div class="steps-w"><nav class="toc" aria-label="Steps"><small>{T(("과정","Process"))}</small>{toc}</nav><div class="steps">{"".join(steps)}</div></div>'
    else:
        stepblock = "".join(steps)
    cap = f'<p class="hero-cap">{T(p["cap"])}</p>' if p.get("cap") else ""
    prev_p = ORDER[i - 1] if i > 0 else None
    next_p = ORDER[i + 1] if i < len(ORDER) - 1 else None
    def pn(q, label, cls, qs=""):
        if not q: return ""
        img(card_pic(q))
        return f'<a class="{cls}" href="{q["id"]}.html{qs}"><img src="../img/t/{card_pic(q)}.webp" alt="" loading="lazy"><span><small>{T(label)}</small><b>{T(q["title"])}</b></span></a>'
    nav = f'<nav class="pn">{pn(prev_p, ("← 이전","← Newer"), "pv")}{pn(next_p, ("다음 →","Older →"), "nx")}</nav>'
    # opened from Highlights (?from=highlights): the highlight before/after comes first, then the timeline neighbours
    back = f'<a class="back" href="../index.html#p-{p["id"]}">← {T(("전체 작업","All work"))}</a>'
    hl_head = ""
    hl_ids = [x for x, _ in HIGHLIGHTS]
    if p["id"] in hl_ids:
        k = hl_ids.index(p["id"]); by = {x["id"]: x for x in ORDER}
        hp = by[hl_ids[k - 1]] if k else None
        hn = by[hl_ids[k + 1]] if k < len(hl_ids) - 1 else None
        q = "?from=highlights"
        nav = (f'<section class="pn-hl only-hl"><h2 class="pn-h">{T(("주요 작업","Highlights"))}<span>{k + 1} / {len(hl_ids)}</span></h2>'
               f'<nav class="pn" aria-label="Highlights">{pn(hp, ("← 이전","← Previous"), "pv", q)}{pn(hn, ("다음 →","Next →"), "nx", q)}</nav>'
               f'<h2 class="pn-h">{T(("전체 작업","All work"))}<span>{T(("최신순","Newest first"))}</span></h2></section>' + nav)
        back = f'<a class="back only-hl" href="../index.html#h-{p["id"]}">← {T(("주요 작업","Highlights"))}</a>' + back.replace('class="back"', 'class="back not-hl"')
        hl_head = (f'<link rel="canonical" href="{BASE_URL}work/{p["id"]}.html">'
                   "<script>if(/[?&]from=highlights(&|$)/.test(location.search))document.documentElement.classList.add('from-hl')</script>")
    glance = ""
    if p["id"] in GLANCE:
        glance = '<section class="glance" aria-label="At a glance"><h2>' + T(("한눈에 보기", "At a glance")) + '</h2><dl>' + "".join(f"<div><dt>{T(k)}</dt><dd>{T(v)}</dd></div>" for k, v in zip(GLANCE_LABELS, GLANCE[p["id"]])) + "</dl></section>"
    body = f"""<main><div class="wrap">
<div class="p-head">{back}
<h1>{T(p['title'])}</h1>{T(p['sub'],'p','sub')}
<div class="p-meta">{status_tag(p)}<span>{T(p.get('date_page', p['date']))}</span><span>{T(p['org'])}</span><span>{T(CATS[p['cat']])}</span></div></div>
<figure class="hero" id="hero" style="margin:0;background:url(../img/t/{p['cover']}.webp) center/cover"><a href="../img/{p['cover']}.webp" data-lb><img src="../img/{p['cover']}.webp" alt="{e(p['title'][0])}" data-alt-ko="{e(p['title'][0])}" data-alt-en="{e(p['title'][1])}" width="{w}" height="{h}" fetchpriority="high"></a></figure>{cap}
<div class="p-intro"><div>{T(p['intro'],'p','lead')}{link}</div><dl>{rows}</dl></div>
{glance}{stepblock}
{nav}
</div></main>
<div class="lb" role="dialog" aria-modal="true" aria-label="Image"><button type="button" aria-label="Close">×</button><img alt=""></div>"""
    title = f"{p['title'][0]} · {p['title'][1]} — 정예찬 Ye-Chan Jeoung"
    page = head(title, brief(p["intro"][1]), "../", BASE_URL + f"img/{p['cover']}.webp", BASE_URL + f"work/{p['id']}.html", hl_head + '<link rel="expect" href="#hero" blocking="render">') + bar("../", "") + body + foot("../")
    open(f"{OUT}/work/{p['id']}.html", "w").write(page)

# ---------- notes
def build_notes():
    global NOTES
    _o = {"upd": 0, "hid": 1}
    NOTES = sorted(NOTES, key=lambda n: _o.get(n.get("series", "upd"), 9))
    os.makedirs(f"{OUT}/notes", exist_ok=True)
    cards = []
    SERIES = [
        ("upd", ("Universal Principles of Design", "Universal Principles of Design"),
         ("시더빌 대학교에서 매주 했던 과제입니다(2017–2018). 『Universal Principles of Design』의 원칙 하나를 정리하고, 제가 고른 예시로 설명했습니다.",
          "A weekly assignment at Cedarville University (2017–2018): one principle from Universal Principles of Design, summarized and explained with examples I picked.")),
        ("hid", ("디자인의 역사와 영향", "History and Influences of Design"),
         ("시더빌 대학교 ‘디자인의 역사와 영향’ 수업에서 쓴 리포트입니다(2014).",
          "Papers from History and Influences of Design at Cedarville University (2014).")),
    ]
    groups = {k: [] for k, _, _ in SERIES}
    for n in NOTES:
        cards = groups[n.get("series", "upd")]
        im_ = ""
        if n.get("cover"):
            w, h, tw, th = img(n["cover"])
            im_ = f'<div class="im"><img src="../img/t/{n["cover"]}.webp" alt="" width="{tw}" height="{th}" loading="lazy" decoding="async"></div>'
        cards.append(f'<a class="note" href="{n["id"]}.html">{im_}<div class="nt"><small>{T(n["date"])}</small><b>{T(n["title"])}</b>{T(n["sub"],"span","ns")}</div></a>')
    secs = "".join(f'<section class="nser"><h2>{T(t)}</h2>{T(d,"p","n-lead")}<div class="notes">{"".join(groups[k])}</div></section>' for k, t, d in SERIES if groups[k])
    empty = f'<p class="lead">{T(("준비 중입니다.","Coming soon."))}</p>' if not NOTES else ""
    body = f"""<main><div class="wrap">
<div class="p-head"><h1>{T(("노트","Notes"))}</h1>{T(("디자인 원칙, 작업 과정, 만들면서 배운 것들.","Design principles, process, and things I learned making things."),'p','sub')}
</div>
{empty}{secs}
</div></main>"""
    page = head("노트 · Notes — 정예찬 Ye-Chan Jeoung", "Notes by Ye-Chan Jeoung, industrial designer: design principles, process, and making.", "../", BASE_URL + "og.jpg", BASE_URL + "notes/") + bar("../", "notes") + body + foot("../")
    open(f"{OUT}/notes/index.html", "w").write(page)
    for i, n in enumerate(NOTES):
        steps = render_steps(n.get("sections", []))
        hero = ""
        if n.get("cover") and n.get("hero"):
            w, h, _, _ = img(n["cover"])
            hero = f'<figure class="hero" style="margin:0"><a href="../img/{n["cover"]}.webp" data-lb><img src="../img/{n["cover"]}.webp" alt="{e(n["title"][0])}" data-alt-ko="{e(n["title"][0])}" data-alt-en="{e(n["title"][1])}" width="{w}" height="{h}" fetchpriority="high"></a></figure>'
        def pn(q, label, cls):
            if not q: return ""
            return f'<a class="{cls}" href="{q["id"]}.html"><span><small>{T(label)}</small><b>{T(q["title"])}</b></span></a>'
        nav = f'<nav class="pn">{pn(NOTES[i-1] if i > 0 else None, ("← 이전","← Previous"), "pv")}{pn(NOTES[i+1] if i < len(NOTES)-1 else None, ("다음 →","Next →"), "nx")}</nav>'
        cited = ""
        if n.get("cited"):
            lis = "".join(f"<li>{e(c)}</li>" for c in n["cited"])
            cited = f'<details class="cited"><summary>{T(("참고 문헌", "Works cited"))} ({len(n["cited"])})</summary><ul>{lis}</ul></details>'
        intro = f'<div class="p-intro n-intro"><div>{T(n["intro"],"p","lead")}</div></div>' if n.get("intro") else ""
        body = f"""<main><div class="wrap">
<div class="p-head"><a class="back" href="index.html">← {T(('전체 노트','All notes'))}</a>
<h1>{T(n['title'])}</h1>{T(n['sub'],'p','sub')}{T(n['authors'],'p','authors') if n.get('authors') else ''}
<div class="p-meta"><span>{T(n['date'])}</span></div></div>
{hero}{intro}
{''.join(steps)}
{cited}{T(NOTE_CREDIT,'p','credit')}
{nav}
</div></main>
<div class="lb" role="dialog" aria-modal="true" aria-label="Image"><button type="button" aria-label="Close">×</button><img alt=""></div>"""
        title = f"{n['title'][0]} · {n['title'][1]} — 정예찬 Ye-Chan Jeoung"
        page = head(title, brief((n.get("intro") or n["sub"])[1]), "../", BASE_URL + (f"img/{n['cover']}.webp" if n.get("cover") else "og.jpg"), BASE_URL + f"notes/{n['id']}.html") + bar("../", "notes") + body + foot("../")
        open(f"{OUT}/notes/{n['id']}.html", "w").write(page)

# ---------- 404
def build_404():
    body = f"""<section class="nf"><div class="wrap">
<div class="nf-num" aria-hidden="true">404</div>
<h1>{T(('페이지를 찾을 수 없어요.', 'This page doesn’t exist.'))}</h1>
<p>{T(('주소가 바뀌었거나 잘못 입력되었을 수 있습니다.', 'The link may be out of date, or the address mistyped.'))}</p>
<div class="links"><a class="btn solid" href="/index.html">{T(('홈으로', 'Back home'))}</a><a class="btn" href="/index.html#contact">{T(('연락하기', 'Get in touch'))}</a></div>
</div></section>"""
    page = head("404 — 정예찬 Ye-Chan Jeoung", "Page not found", "/", BASE_URL + "og.jpg", BASE_URL) + bar("/", "") + f"<main>{body}</main>" + foot("/")
    open(f"{OUT}/404.html", "w").write(page)

def main():
    os.makedirs(f"{OUT}/work", exist_ok=True); os.makedirs(f"{OUT}/assets", exist_ok=True)
    for old in ("img", "work", "notes"):
        shutil.rmtree(f"{OUT}/{old}", ignore_errors=True)
    os.makedirs(f"{OUT}/work", exist_ok=True)
    css = open(os.path.join(HERE, "site.css")).read() + open(os.path.join(HERE, "site2.css")).read()
    open(f"{OUT}/assets/site.css", "w").write(css)
    shutil.copyfile(os.path.join(HERE, "site.js"), f"{OUT}/assets/site.js")
    for a, b in [("logo-black.png", "logo.png"), ("favicon.png", "favicon.png"), ("apple-touch-icon.png", "apple-touch-icon.png"), ("seal-black.png", "seal.png"), ("strip.svg", "pattern.svg"), ("tile-a05.png", "tile.png"), ("tile-faint.png", "tile-faint.png")]:
        shutil.copyfile(os.path.join(HERE, "assets", a), f"{OUT}/assets/{b}")
    build_home()
    for i, p in enumerate(ORDER): build_project(i, p)
    build_notes()
    build_404()
    open(f"{OUT}/.nojekyll", "w").write("")
    print("built", len(ORDER), "projects,", len(SIZES), "images")

main()
