# Rebuilds the "Releases" section of index.html from releases.json (newest first).
# To add a release: put its cover in images/<slug>.jpg (python add-release.py <slug> does this), then run:  python build-releases.py
import json, html, datetime, re

SHOW_FIRST = 12
CSS_V = 5             # bump when style.css changes so browsers fetch the new one          # how many show before "Show all"
rel = json.load(open('releases.json', encoding='utf-8'))
rel = [r for r in rel if not r.get('hidden')]   # "hidden": true in releases.json takes a song off the site (it stays in stores)
rel.sort(key=lambda r: (r.get('pinned', False), r['date']), reverse=True)  # "pinned": true keeps a release first
NL = chr(10)

def month(d):
    return datetime.date.fromisoformat(d).strftime('%B %Y')

def link(r):
    return 'https://distrokid.com/hyperfollow/alexandramckeever/' + r['slug']

# The seven-track series, shown together in track order
series = sorted([r for r in rel if re.match(r'Track \d+:', r['title'])], key=lambda r: int(re.match(r'Track (\d+)', r['title']).group(1)))
series_html = ''
if series:
    items = []
    for r in series:
        num, name = re.match(r'Track (\d+):\s*(.*)', r['title']).groups()
        items.append(f'''          <li><a href="/songs/{r['slug']}/"><span class="art"><img src="images/{r['slug']}.jpg" alt="" width="600" height="600" loading="lazy" /><span class="tn">{num}</span></span><span class="tt">{html.escape(name)}</span></a></li>''')
    series_html = f'''      <section id="series" aria-labelledby="series-h">
        <h2 id="series-h">The {len(series)}-track series</h2>
        <p class="lede">{len(series)} songs that came out one at a time from {month(min(r['date'] for r in series)).split()[0]} to {month(max(r['date'] for r in series))}. Here they are in track order.</p>
        <ol class="series">
{NL.join(items)}
        </ol>
      </section>
'''

cards = []
for i, r in enumerate(rel):
    t = html.escape(r['title'])
    cls = ' class="more"' if i >= SHOW_FIRST else ''
    cards.append(f'''          <li{cls} data-t="{html.escape(r['title'].lower())}" data-d="{r['date']}">
            <a href="/songs/{r['slug']}/"><img src="images/{r['slug']}.jpg" alt="Cover art for {t} by Alexandra McKeever" width="600" height="600" loading="lazy" /></a>
            <h3><a href="/songs/{r['slug']}/">{t}</a></h3>
            <p class="meta">Single &middot; {month(r['date'])}</p>
            <a class="btn small" href="{link(r)}">Listen</a> <a class="text-link small" href="/songs/{r['slug']}/">Story &amp; lyrics</a>
          </li>''')

n = len(rel)
more = ''
if n > SHOW_FIRST:
    more = f'''        <p class="more-wrap"><button type="button" class="btn" id="show-all" aria-expanded="false" aria-controls="releases-list">Show all {n} releases</button></p>
        <p class="none" id="none" hidden>No song matches that search.</p>
        <noscript><style>.releases .more{{display:block !important}}.find{{display:none}}</style></noscript>
        <script>(function(){{var b=document.getElementById("show-all"),l=document.getElementById("releases-list"),q=document.getElementById("q"),so=document.getElementById("sort"),no=document.getElementById("none");if(!b)return;
b.addEventListener("click",function(){{var c=l.classList.toggle("collapsed");b.textContent=c?"Show all {n} releases":"Show fewer";b.setAttribute("aria-expanded",String(!c));}});
function f(){{var v=q.value.trim().toLowerCase(),k=0;l.classList.toggle("searching",!!v);b.parentNode.hidden=!!v;[].forEach.call(l.children,function(li){{var m=!v||li.dataset.t.indexOf(v)>-1;li.hidden=!m;if(m)k++;}});no.hidden=k>0;}}
q.addEventListener("input",f);
so.addEventListener("change",function(){{var a=[].slice.call(l.children);a.sort(function(x,y){{return so.value==="az"?x.dataset.t.localeCompare(y.dataset.t):so.value==="old"?x.dataset.d.localeCompare(y.dataset.d):y.dataset.d.localeCompare(x.dataset.d);}});a.forEach(function(li,i){{li.classList.toggle("more",i>={SHOW_FIRST});l.appendChild(li);}});}});}})();</script>
'''
collapsed = ' collapsed' if more else ''
block = f'''<!-- releases:start -->
{series_html}      <section id="releases" aria-labelledby="rel-h">
        <h2 id="rel-h">All releases</h2>
        <p class="lede">{n} singles. Search by title, or sort them your way. Each Listen button opens a page with every place to stream.</p>
        <div class="find">
          <label for="q" class="sr-label">Search songs</label>
          <input id="q" type="search" placeholder="Search songs" autocomplete="off" />
          <label for="sort" class="sr-label">Sort</label>
          <select id="sort"><option value="new">Newest first</option><option value="old">Oldest first</option><option value="az">A to Z</option></select>
        </div>
        <ul class="releases{collapsed}" id="releases-list">
{NL.join(cards)}
        </ul>
{more}      </section>
      <!-- releases:end -->'''


# ---------- One page per song: /songs/<slug>/ ----------
import os
def read_content(slug):
    fp = os.path.join('content', slug + '.txt')
    if not os.path.exists(fp):
        return '', ''
    t = open(fp, encoding='utf-8').read().replace('\r\n', '\n')
    story = lyrics = ''
    m = re.search(r'^STORY\s*\n(.*?)(?=^LYRICS\s*$|\Z)', t, re.S | re.M)
    if m: story = m.group(1).strip()
    m = re.search(r'^LYRICS\s*\n(.*)', t, re.S | re.M)
    if m: lyrics = m.group(1).strip()
    return story, lyrics

def paras(txt):
    return NL.join('<p>' + html.escape(p).replace(NL, '<br>') + '</p>' for p in re.split(r'\n\s*\n', txt) if p.strip())

def lyric_html(txt):
    out = []
    for block in re.split(r'\n\s*\n', txt):
        lines = [l for l in block.split(NL) if l.strip()]
        if not lines: continue
        head = ''
        if re.match(r'^\[.*\]$', lines[0].strip()):
            head = '<span class="part">' + html.escape(lines[0].strip()[1:-1]) + '</span>'
            lines = lines[1:]
        out.append('<p>' + head + '<br>'.join(html.escape(l) for l in lines) + '</p>')
    return NL.join(out)

by_date = sorted(rel, key=lambda r: r['date'])
for idx, r in enumerate(by_date):
    t = html.escape(r['title']); slug = r['slug']
    story, lyrics = read_content(slug)
    prev_r = by_date[idx - 1] if idx > 0 else None
    next_r = by_date[idx + 1] if idx + 1 < len(by_date) else None
    nav = ''
    if prev_r: nav += f'<a class="pn" href="/songs/{prev_r["slug"]}/"><span>&larr; Earlier</span>{html.escape(prev_r["title"])}</a>'
    if next_r: nav += f'<a class="pn next" href="/songs/{next_r["slug"]}/"><span>Later &rarr;</span>{html.escape(next_r["title"])}</a>'
    body = ''
    if story:
        body += f'<section class="story" aria-labelledby="st-h"><h2 id="st-h">The story</h2>{paras(story)}</section>'
    if lyrics:
        body += f'<section class="lyrics" aria-labelledby="ly-h"><h2 id="ly-h">Lyrics</h2>{lyric_html(lyrics)}</section>'
    if not body:
        body = '<p class="soon">The story behind this song and its lyrics are coming soon.</p>'
    desc = html.escape((story.split(NL)[0][:150] if story else f'{r["title"]}, a single by Alexandra McKeever, released {month(r["date"])}.'))
    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{t} by Alexandra McKeever</title>
  <meta name="description" content="{desc}" />
  <meta property="og:title" content="{t} by Alexandra McKeever" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:image" content="https://alexandramckeever.com/images/{slug}.jpg" />
  <meta property="og:type" content="music.song" />
  <link rel="canonical" href="https://alexandramckeever.com/songs/{slug}/" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Lora:wght@400;500&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/style.css?v={CSS_V}" />
</head>
<body class="song-page">
  <a class="sr" href="#main">Skip to main content</a>
  <header>
    <nav aria-label="Main">
      <a class="brand" href="/" aria-label="Alexandra McKeever home"><span class="brand-mark" aria-hidden="true">AM</span><span>Alexandra McKeever</span></a>
      <div class="nav-links"><a href="/#featured">Featured</a><a href="/#releases">All songs</a><a href="/#help">Help</a></div>
    </nav>
  </header>
  <main id="main">
    <div class="song-hero" style="--cover:url('/images/{slug}.jpg')">
      <img class="song-cover" src="/images/{slug}.jpg" alt="Cover art for {t}" width="600" height="600" />
      <div>
        <p class="eyebrow">Single &middot; {month(r['date'])}</p>
        <h1>{t}</h1>
        <a class="btn" href="{link(r)}">Listen everywhere</a>
      </div>
    </div>
    <div class="wrap song-body">
{body}
      <div class="prevnext" role="navigation" aria-label="More songs">{nav}</div>
    </div>
  </main>
  <footer>
    <p>&copy; 2026 Alexandra McKeever. Please ask before using the music, words or art.</p>
    <p><a href="/">Home</a> &middot; <a href="/privacy/">Privacy</a></p>
  </footer>
</body>
</html>
"""
    os.makedirs(os.path.join('songs', slug), exist_ok=True)
    open(os.path.join('songs', slug, 'index.html'), 'w', encoding='utf-8', newline='').write(page)
# remove pages for songs that were hidden
for d in os.listdir('songs'):
    if d not in {r['slug'] for r in rel} and os.path.exists(os.path.join('songs', d, 'index.html')):
        os.remove(os.path.join('songs', d, 'index.html')); os.rmdir(os.path.join('songs', d))
print('song pages written:', len(by_date), '| with story or lyrics:', sum(1 for r in rel if any(read_content(r['slug']))))


# ---------- Shop section (from shop.json) ----------
shop = json.load(open('shop.json', encoding='utf-8')) if os.path.exists('shop.json') else {}
surl = (shop.get('store_url') or '').strip()
sname = html.escape(shop.get('store_name') or 'my store')
items = shop.get('items') or []
if surl:
    cards_s = NL.join(f"""          <li><a href="{html.escape(it['link'])}"><img src="images/{html.escape(it['image'])}" alt="{html.escape(it['name'])}" width="600" height="600" loading="lazy" /></a><h3>{html.escape(it['name'])}</h3><p class="meta">{html.escape(str(it.get('price','')))}</p></li>""" for it in items)
    inner = (f'<ul class="releases">{NL}{cards_s}{NL}        </ul>{NL}' if items else '') + f'        <a class="btn" href="{html.escape(surl)}">Visit {sname}</a>'
    lede = 'Shirts, prints and more with the cover art. Orders and payment are handled by the store.'
else:
    inner = '        <div class="art-empty">The shop is opening soon: shirts, posters and prints with the cover art.</div>'
    lede = 'Wear the music and support the artist.'
shop_block = f"""<!-- shop:start -->
      <section id="shop" aria-labelledby="shop-h">
        <h2 id="shop-h">Shop</h2>
        <p class="lede">{lede}</p>
{inner}
      </section>
      <!-- shop:end -->"""
s = open('index.html', encoding='utf-8', newline='').read()
assert '<!-- releases:start -->' in s
s = re.sub(r'<!-- releases:start -->.*?<!-- releases:end -->', lambda m: block, s, flags=re.S)
if '<!-- shop:start -->' in s:
    s = re.sub(r'<!-- shop:start -->.*?<!-- shop:end -->', lambda m: shop_block, s, flags=re.S)
open('index.html', 'w', encoding='utf-8', newline='').write(s)
print('index.html updated with', n, 'releases;', max(0, n - SHOW_FIRST), 'hidden until "Show all"')
