"""Build the News & Insights page and the featured article from news/items.json and news/article.md.

Outputs (in site/):
  news-body.html, article-body.html   fragments loaded by the Wix custom element (page=news / page=article)
  news.html, article.html             standalone copies for GitHub Pages (canonical -> sielorobotics.com)

Run:  python3 news/build.py
"""
import html, json, re, pathlib

# Image slots marked {{placeholder: ...}} in article.md are hidden while this is False.
SHOW_PLACEHOLDERS = False

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / 'site'
SRC = pathlib.Path(__file__).resolve().parent
LIVE = 'https://www.sielorobotics.com'
NEWS_PATH, ARTICLE_PATH = '/news', '/wheelchair-mounted-robotic-arms'
FILTERS = ['All', 'Articles', 'In the Media', 'Research', 'Awards']
EXT = ' <span class="ext" aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span>'

def esc(s): return html.escape(s, quote=True)

def nav(active):
    def pill(href, label, key):
        cls = 'pill is-active' if key == active else 'pill'
        cur = ' aria-current="page"' if key == active else ''
        return f'      <a href="{href}" class="{cls}"{cur}>{label}</a>'
    return f'''<nav class="sielo-subnav">
  <a href="index.html" class="logo" aria-label="Sielo Robotics home"><img src="media/logo.png" alt="Sielo Robotics"></a>
  <div class="right">
    <div class="links">
{pill('index.html', 'Home', 'home')}
{pill('about.html', 'About', 'about')}
{pill('index.html#people', 'People', 'people')}
{pill('index.html#faq', 'FAQ', 'faq')}
{pill('news.html', 'News', 'news')}
{pill('contact.html', 'Contact', 'contact')}
    </div>
    <a href="https://calendly.com/evanzeglinskispinney/product-demo" target="_blank" rel="noopener" class="btn-nav">Book a Demo</a>
  </div>
</nav>'''

FOOTER = '''<footer class="sielo-footer">
  <div class="inner">
    <img src="media/logo.png" alt="Sielo Robotics">
    <div class="links">
      <a href="about.html">About Us</a>
      <a href="news.html">News &amp; Insights</a>
      <a href="contact.html">Contact Us</a>
      <a href="terms.html">Terms of Use</a>
      <a href="privacy.html">Privacy Policy</a>
    </div>
    <p class="copy">Sielo Robotics © 2026</p>
  </div>
</footer>'''

PH_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="9" cy="10" r="1.8" fill="currentColor"/><path d="M4.5 18.5l5.2-5.6a1 1 0 0 1 1.5 0l2.6 2.9 2.2-2.4a1 1 0 0 1 1.5 0l3 3.3" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

# ---------------------------------------------------------------- news page
def cover(item, cls='cover'):
    if item.get('cover'):
        src = item["cover"] if item["cover"].startswith("http") else "media/news/" + item["cover"]
        if item.get("coverFit") == "contain":
            return (f'<div class="{cls} is-contain" style="background:{esc(item.get("coverBg", "#fff"))}"><img src="{esc(src)}" alt="{esc(item.get("alt", ""))}" loading="lazy"></div>')
        return (f'<div class="{cls}"><img src="{esc(src)}" alt="{esc(item.get("alt", ""))}" loading="lazy" width="1280" height="720"></div>')
    return (f'<div class="{cls} is-placeholder" role="img" aria-label="{esc(item.get("alt", "Cover image"))}">'
            f'<div class="ph">{PH_ICON}<span>{esc(item.get("coverLabel", "Cover image"))}</span></div></div>')

def related(item):
    rel = item.get('related') or []
    if not rel: return ''
    links = ' <span class="dot">·</span> '.join(f'<a href="{esc(r["url"])}" target="_blank" rel="noopener">{esc(r["label"])}{EXT}</a>' for r in rel)
    return f'<p class="related">Also: {links}</p>'

def card(item, former=False):
    lang = ' <span class="lang" title="French">FR</span>' if item.get('lang') == 'fr' else ''
    tag = '<p class="former-tag">Published under our former name, Independence Robotics</p>' if former else ''
    return f'''<article class="card" data-cat="{esc(item['category'])}" data-date="{esc(item.get('sortDate', ''))}">
  <a class="cover-link" href="{esc(item['url'])}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">{cover(item)}</a>
  <div class="body">
    <p class="meta"><span class="pub">{esc(item['publisher'])}</span>{lang}<span class="cat">{esc(item['category'])}</span></p>
    <h3><a href="{esc(item['url'])}" target="_blank" rel="noopener">{esc(item['title'])}{EXT}</a></h3>
    <p class="desc">{esc(item['description'])}</p>
    {related(item)}
    {tag}
    <p class="date">{esc(item['date'])}</p>
  </div>
</article>'''

def row(item):
    rel = ''.join(f' <span class="dot">·</span> <a href="{esc(r["url"])}" target="_blank" rel="noopener">{esc(r["label"])}{EXT}</a>' for r in (item.get('related') or []))
    return (f'<li data-cat="{esc(item["category"])}"><span class="pub">{esc(item["publisher"])}</span>'
            f'<span class="t"><a href="{esc(item["url"])}" target="_blank" rel="noopener">{esc(item["title"])}{EXT}</a>{rel}</span>'
            f'<span class="date">{esc(item["date"])}</span></li>')

def featured_block(f):
    return f'''<a class="featured" href="{esc(f['url'])}" data-cat="{esc(f['category'])}">
  {cover(f)}
  <div class="body">
    <p class="tag">Featured article</p>
    <h2>{esc(f['title'])}</h2>
    <p class="desc">{esc(f['description'])}</p>
    <p class="meta"><span>{esc(f['publisher'])}</span><span class="dot">·</span><span>{esc(f['date'])}</span><span class="dot">·</span><span>{esc(f.get('readTime', ''))}</span></p>
    <span class="more">Read the guide <span aria-hidden="true">→</span></span>
  </div>
</a>'''

def build_news(data):
    f = data['featured']; items = data['items']
    grid = [i for i in items if i.get('tier') == 'grid']
    archive = [i for i in items if i.get('tier') == 'archive']
    former = [i for i in items if i.get('tier') == 'former-name']
    filters = ''.join(f'<button type="button" class="chip{" is-active" if n == "All" else ""}" data-filter="{esc(n)}" aria-pressed="{"true" if n == "All" else "false"}">{esc(n)}</button>' for n in FILTERS)
    body = f'''<div class="sielo sielo-page" id="sielo-root" data-site-page="news">
{nav('news')}
<main class="sielo-news">
  <header class="head">
    <p class="eyebrow">Sielo Robotics</p>
    <h1>News &amp; Insights</h1>
    <p class="sub">Explore the latest developments in assistive robotics, research and the Sielo Robotics journey.</p>
    <div class="filters" role="group" aria-label="Filter by category">{filters}</div>
  </header>
  {featured_block(f)}
  <section class="grid" aria-label="Coverage and articles">
{chr(10).join(card(i) for i in grid)}
  </section>
  <p class="empty" hidden>Nothing in this category yet. Check back soon.</p>
  <section class="archive">
    <h2>More mentions &amp; archive</h2>
    <p class="note">Syndicated stories, directory listings and institutional records that mention Sielo Robotics.</p>
    <ul>
{chr(10).join(row(i) for i in archive)}
    </ul>
  </section>
  <section class="former">
    <h2>From our Independence Robotics days</h2>
    <p class="note">Before we became Sielo Robotics, the team worked under the name Independence Robotics. These stories are kept for the record; roles and product details in them are historical.</p>
    <ul>
{chr(10).join(row(i) for i in former)}
    </ul>
  </section>
</main>
{FOOTER}
</div>
'''
    return body

# ---------------------------------------------------------------- article
def inline(t):
    t = esc(t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    return t

def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

def build_article(md, f):
    lines = md.split('\n')
    out, toc, faqs = [], [], []
    i, n = 0, len(lines)
    title = ''
    in_faq = False; cur_q = None; cur_a = []
    def flush_faq():
        nonlocal cur_q, cur_a
        if cur_q: faqs.append((cur_q, ' '.join(cur_a).strip())); cur_q, cur_a = None, []
    while i < n:
        l = lines[i].rstrip()
        if not l.strip(): i += 1; continue
        if l.startswith('# '): title = l[2:].strip(); i += 1; continue
        if l.startswith('## '):
            flush_faq(); h = l[3:].strip(); sid = slug(h); in_faq = h.lower().startswith('frequently asked')
            toc.append((sid, h)); out.append(f'<h2 id="{sid}">{inline(h)}</h2>'); i += 1; continue
        if l.startswith('### '):
            h = l[4:].strip()
            if in_faq: flush_faq(); cur_q = h
            out.append(f'<h3>{inline(h)}</h3>'); i += 1; continue
        if l.startswith('{{lead}}'):
            buf = []; i += 1
            while i < n and not lines[i].startswith('{{/lead}}'): buf.append(lines[i].strip()); i += 1
            out.append(f'<p class="lead">{inline(" ".join(b for b in buf if b))}</p>'); i += 1; continue
        if l.startswith('{{facts:'):
            head = l[len('{{facts:'):].rstrip('}').strip(); buf = []; i += 1
            while i < n and not lines[i].startswith('{{/facts}}'):
                if lines[i].strip().startswith('- '): buf.append(lines[i].strip()[2:])
                i += 1
            out.append(f'<aside class="facts"><p class="facts-title">{inline(head)}</p><ul>' + ''.join(f'<li>{inline(b)}</li>' for b in buf) + '</ul></aside>'); i += 1; continue
        if l.startswith('{{image:'):
            parts = [p.strip() for p in l[len('{{image:'):].rstrip('}').split('|')]
            src, cap, alt = parts[0], parts[1] if len(parts) > 1 else '', parts[2] if len(parts) > 2 else ''
            out.append(f'<figure class="fig"><img src="media/news/{esc(src)}" alt="{esc(alt)}" loading="lazy" width="1280" height="720"><figcaption>{inline(cap)}</figcaption></figure>'); i += 1; continue
        if l.startswith('{{placeholder:') and not SHOW_PLACEHOLDERS:
            i += 1; continue  # slot kept in article.md, hidden on the site until real media exists
        if l.startswith('{{placeholder:'):
            parts = [p.strip() for p in l[len('{{placeholder:'):].rstrip('}').split('|')]
            note, label = parts[0], parts[1] if len(parts) > 1 else 'Image placeholder'
            out.append(f'<figure class="fig is-placeholder"><div class="ph" role="img" aria-label="{esc(label)}">{PH_ICON}<span>{esc(label)}</span></div><figcaption>{inline(note)}</figcaption></figure>'); i += 1; continue
        if l.strip().startswith('- '):
            buf = []
            while i < n and lines[i].strip().startswith('- '): buf.append(lines[i].strip()[2:]); i += 1
            out.append('<ul>' + ''.join(f'<li>{inline(b)}</li>' for b in buf) + '</ul>')
            if cur_q: cur_a.append('; '.join(buf))
            continue
        # paragraph (may wrap lines)
        buf = [l.strip()]; i += 1
        while i < n and lines[i].strip() and not re.match(r'^(#|- |\{\{)', lines[i].strip()): buf.append(lines[i].strip()); i += 1
        text = ' '.join(buf)
        out.append(f'<p>{inline(text)}</p>')
        if cur_q: cur_a.append(text)
    flush_faq()
    toc_html = ''.join(f'<li><a href="#{sid}">{inline(h)}</a></li>' for sid, h in toc)
    faq_ld = {
        '@context': 'https://schema.org', '@type': 'FAQPage',
        'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faqs]
    }
    art_ld = {
        '@context': 'https://schema.org', '@type': 'Article',
        'headline': title, 'description': f['description'],
        'image': [f'{LIVE}/_files/news/{f["cover"]}', 'https://yugmil11.github.io/sielo-assests/site/media/news/' + f['cover']],
        'datePublished': f['sortDate'], 'dateModified': f['sortDate'],
        'author': {'@type': 'Organization', 'name': 'Sielo Robotics', 'url': LIVE},
        'publisher': {'@type': 'Organization', 'name': 'Sielo Robotics', 'url': LIVE, 'logo': {'@type': 'ImageObject', 'url': 'https://yugmil11.github.io/sielo-assests/site/media/logo.png'}},
        'mainEntityOfPage': LIVE + ARTICLE_PATH
    }
    art_ld['image'] = ['https://yugmil11.github.io/sielo-assests/site/media/news/' + f['cover']]
    ld = lambda d: '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    body = f'''<div class="sielo sielo-page" id="sielo-root" data-site-page="article">
{nav('news')}
<main class="sielo-article">
  <header class="hero">
    <div class="inner">
      <p class="crumb"><a href="news.html">News &amp; Insights</a><span aria-hidden="true">›</span><span>Featured article</span></p>
      <h1>{esc(title)}</h1>
      <p class="meta"><span>By Sielo Robotics</span><span class="dot">·</span><span>{esc(f['date'])}</span><span class="dot">·</span><span>{esc(f.get('readTime', ''))}</span></p>
    </div>
    <figure class="cover"><img src="media/news/{esc(f['cover'])}" alt="{esc(f['alt'])}" width="1280" height="720" fetchpriority="high"><figcaption>Arlo, Sielo Robotics' wheelchair-mounted robotic arm, mounted on a power wheelchair.</figcaption></figure>
  </header>
  <div class="layout">
    <aside class="toc" aria-label="In this guide">
      <p class="toc-title">In this guide</p>
      <ol>{toc_html}</ol>
    </aside>
    <article class="body">
{chr(10).join(out)}
      <div class="cta">
        <p class="cta-title">Learn more about Arlo</p>
        <p>Request a demonstration, become a beta tester or register your interest in Arlo.</p>
        <div class="actions">
          <a href="https://calendly.com/evanzeglinskispinney/product-demo" target="_blank" rel="noopener" class="btn btn-dark">Book a demo{EXT}</a>
          <a href="get-involved.html?interest=beta" class="btn btn-ghost">Become a beta tester</a>
          <a href="contact.html" class="btn btn-ghost">Contact us</a>
        </div>
      </div>
      <p class="back"><a href="news.html">← Back to News &amp; Insights</a></p>
    </article>
  </div>
</main>
{FOOTER}
{ld(art_ld)}
{ld(faq_ld)}
</div>
'''
    return body, title

# ---------------------------------------------------------------- standalone wrapper
def standalone(title, desc, path, frag, version, mount):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | Sielo Robotics</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{LIVE}{path}">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700&display=swap">
<link rel="stylesheet" href="styles.css?v={version}">
</head>
<body class="sielo-body">
{frag}<script src="app.js?v={version}"></script>
<script>SieloSite.{mount}(document.getElementById('sielo-root'), {{}});</script>
</body>
</html>
'''

if __name__ == '__main__':
    version = re.search(r"VERSION = '([^']+)'", (SITE / 'wix-element.js').read_text()).group(1)
    data = json.loads((SRC / 'items.json').read_text(encoding='utf-8'))
    news = build_news(data)
    (SITE / 'news-body.html').write_text(news, encoding='utf-8')
    (SITE / 'news.html').write_text(standalone('News & Insights', 'Media coverage, articles and research from Sielo Robotics, the Ottawa company building Arlo, an affordable wheelchair-mounted robotic arm.', NEWS_PATH, news, version, 'mountNews'), encoding='utf-8')
    art, title = build_article((SRC / 'article.md').read_text(encoding='utf-8'), data['featured'])
    (SITE / 'article-body.html').write_text(art, encoding='utf-8')
    (SITE / 'article.html').write_text(standalone(title, data['featured']['description'], ARTICLE_PATH, art, version, 'mountPage'), encoding='utf-8')
    counts = {t: sum(1 for i in data['items'] if i.get('tier') == t) for t in ('grid', 'archive', 'former-name')}
    print('news ok', len(news), 'bytes', counts, '| article ok', len(art), 'bytes')
