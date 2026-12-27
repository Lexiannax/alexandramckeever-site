# Rebuilds the "Releases" section of index.html from releases.json (newest first).
# To add a release: put its cover in images/<slug>.jpg (python add-release.py <slug> does this), then run:  python build-releases.py
import json, html, datetime, re

SHOW_FIRST = 12          # how many show before "Show all"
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
        items.append(f'''          <li><a href="{link(r)}"><span class="art"><img src="images/{r['slug']}.jpg" alt="" width="600" height="600" loading="lazy" /><span class="tn">{num}</span></span><span class="tt">{html.escape(name)}</span></a></li>''')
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
            <a href="{link(r)}"><img src="images/{r['slug']}.jpg" alt="Cover art for {t} by Alexandra McKeever" width="600" height="600" loading="lazy" /></a>
            <h3>{t}</h3>
            <p class="meta">Single &middot; {month(r['date'])}</p>
            <a class="btn small" href="{link(r)}">Listen</a>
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

s = open('index.html', encoding='utf-8', newline='').read()
assert '<!-- releases:start -->' in s
s = re.sub(r'<!-- releases:start -->.*?<!-- releases:end -->', lambda m: block, s, flags=re.S)
open('index.html', 'w', encoding='utf-8', newline='').write(s)
print('index.html updated with', n, 'releases;', max(0, n - SHOW_FIRST), 'hidden until "Show all"')
