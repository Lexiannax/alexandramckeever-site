# Rebuilds the song parts of index.html from releases.json: the latest release, The Ledger and all songs.
# To add a release: put its cover in images/<slug>.jpg (python add-release.py <slug> does this), then run:  python build-releases.py
# Small copies of the covers are made in images/thumb/ each time, so a replaced cover is picked up too.
import json, html, datetime, re, os, io
from PIL import Image

SHOW_FIRST = 24          # how many show before "Show all"
rel = json.load(open('releases.json', encoding='utf-8'))
newest = max(rel, key=lambda r: r['date'])
rel.sort(key=lambda r: (r.get('pinned', False), r['date']), reverse=True)  # "pinned": true in releases.json keeps a release first
NL = chr(10)
n = len(rel)

def month(d): return datetime.date.fromisoformat(d).strftime('%B %Y')
def link(r): return r.get('url') or 'https://distrokid.com/hyperfollow/alexandramckeever/' + r['slug']  # optional "url" for a song without a DistroKid page

os.makedirs('images/thumb', exist_ok=True)
for r in rel:
    im = Image.open('images/%s.jpg' % r['slug']).convert('RGB')
    im.thumbnail((400, 400), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'WEBP', quality=78, method=6)
    path = 'images/thumb/%s.webp' % r['slug']
    if not os.path.exists(path) or open(path, 'rb').read() != buf.getvalue():
        open(path, 'wb').write(buf.getvalue())

# Latest release
t = html.escape(newest['title'])
latest = f'''<figure class="latest" id="latest" aria-live="polite">
          <a href="{link(newest)}">
            <span class="frame"><img src="images/{newest['slug']}.jpg" alt="Cover art for {t}" width="600" height="600" fetchpriority="high" /></span>
            <figcaption><span class="when">Latest release, {month(newest['date'])}</span><br /><strong>{t}</strong></figcaption>
          </a>
        </figure>'''

# The Ledger: every release titled "Track <number>: ...", in track order
tracks = []
for r in rel:
    m = re.match(r'Track (\d+):\s*(.+)', r['title'])
    if m: tracks.append((int(m.group(1)), m.group(2), r))
tracks.sort(key=lambda x: x[0])
rows = NL.join(f'''            <li><a href="{link(r)}"><span class="n">{k}</span><img src="images/thumb/{r['slug']}.webp" alt="" width="400" height="400" loading="lazy" /><span class="t">{html.escape(name)}</span><span class="d">{month(r['date'])}</span></a></li>''' for k, name, r in tracks)

# Drifting wall of covers under the hero (decorative; the same songs are listed in full further down)
WALL = [w for w in '''the-mask-slips sazan hope gulf-of-glass out-of-the-cave the-glimpse cheaper-diesel dancing-on-air fables-outlive-foxes night-boat freedom-is-a-rhythm the-hills-above-lough-mask raccoon-boot-camp coin-flip-queen
love-me-in-daylightfire-in-snow ask-me-first light-up-the-darkness the-horse-knows wild-things-happen fair-erin the-empathy-economy tick-tick-boom-robots-in-the-room we-carry-on-daniel-boone house-of-glass found-the-key every-voice-in-the-line the-sixth burn-rate'''.split() if any(r['slug'] == w for r in rel)]
def wall_row(slugs):
    return '<div class="row">' + ''.join(f'<a href="https://distrokid.com/hyperfollow/alexandramckeever/{w}" tabindex="-1"><img src="images/thumb/{w}.webp" alt="" width="400" height="400" decoding="async" /></a>' for w in slugs * 2) + '</div>'
half = len(WALL) // 2
wall = f'''<div class="wall" id="wall"><div aria-hidden="true">
      {wall_row(WALL[:half])}
      {wall_row(WALL[half:])}
    </div><button type="button" class="btn wall-btn" id="wall-btn" hidden>Pause</button></div>'''

# Albums: groups on this site only. Each song's "album" in releases.json is one of these keys. The four covers named here make the picture.
ALBUMS = [
    ('ledger', 'The Ledger', 'track-1-the-ledger track-3-horse-at-the-mountain track-5-seventy-boats track-6-what-stood-here'),
    ('ireland', 'Ireland', 'the-hills-above-lough-mask they-called-it-improvement fair-erin light-up-the-darkness'),
    ('horses', 'Horses and animals', 'hope the-horse-knows the-glided-stable sazan'),
    ('children', "Children's songs", 'raccoon-boot-camp fables-outlive-foxes pocket-full-of-odds out-in-the-open-barn'),
    ('hometown', 'Hometown', 'san-jose-town our-town-our-best not-anymore got-a-there-here'),
    ('power', 'Holding power to account', 'the-mask-slips house-of-glass the-empathy-economy front-page-for-sale'),
    ('love', 'Love and strength', 'the-voice-of-love dancing-on-air ask-me-first found-the-key'),
    ('world', 'One world', 'we-are-all-americans-feat-mike-p-mckeever out-of-the-cave night-boat let-peace-come-to-ukraine'),
    ('modern', 'Modern times', 'we-see-code tick-tick-boom-robots-in-the-room the-next-big-thing wild-things-happen'),
]
known = {a[0] for a in ALBUMS}
for r in rel:
    if r.get('album') not in known: print('No album yet:', r['title'])
tiles = []
for key, name, pics in ALBUMS:
    count = sum(r.get('album') == key for r in rel)
    imgs = ''.join(f'<img src="images/thumb/{p}.webp" alt="" width="400" height="400" loading="lazy" />' for p in pics.split())
    href = '#ledger' if key == 'ledger' else '#releases'
    tiles.append(f'''          <li><a href="{href}" data-album="{key}"><span class="four">{imgs}</span><span><span class="t">{html.escape(name, quote=False)}</span><span class="d">{count} songs</span></span></a></li>''')

# All songs
cards = []
for i, r in enumerate(rel):
    cls = ' class="more"' if i >= SHOW_FIRST else ''
    cards.append(f'''          <li{cls} data-album="{r.get('album', '')}"><a href="{link(r)}"><img src="images/thumb/{r['slug']}.webp" alt="" width="400" height="400" loading="lazy" /><span class="t">{html.escape(r['title'])}</span><span class="d">{month(r['date'])}</span></a></li>''')

blocks = {
    'latest': latest,
    'count': f'Browse all {n} songs',
    'wall': wall,
    'tracks': f'''<ol class="tracks">
{rows}
          </ol>''',
    'albums': f'''<ul class="albums">
{NL.join(tiles)}
        </ul>''',
    'releases': f'''<ul class="releases" id="releases-list">
{NL.join(cards)}
        </ul>
        <p class="more-wrap" id="more-wrap" hidden><button type="button" class="btn" id="show-all" aria-expanded="false" aria-controls="releases-list">Show all {n} songs</button></p>''',
}

s = open('index.html', encoding='utf-8', newline='').read()
for name, block in blocks.items():
    a, b = f'<!-- {name}:start -->', f'<!-- {name}:end -->'
    assert a in s and b in s, name + ' markers are missing from index.html'
    s = re.sub(re.escape(a) + '.*?' + re.escape(b), lambda m: a + block + b, s, flags=re.S)
open('index.html', 'w', encoding='utf-8', newline='').write(s)
print('index.html updated with', n, 'songs,', len(tracks), 'Ledger tracks; latest is', newest['title'])
