"""Build the dependency-free academic website for GitHub Pages."""
import json, re, shutil, hashlib
from pathlib import Path
from html import escape, unescape
from urllib.parse import urlsplit
from update_dates import fingerprint, changed_record, english_date, read_records, write_records

ROOT=Path(__file__).parent
DATA=ROOT/'content'
OUT=ROOT/'dist'
OUT.mkdir(exist_ok=True)
SITE_URL='https://juanfranblazquizpulido.github.io/'
def copy_changed(src,dst):
    # Avoid rewriting unchanged large photos while the preview serves them.
    if Path(dst).is_file() and Path(src).read_bytes()==Path(dst).read_bytes():
        return str(dst)
    return shutil.copy2(src,dst)
shutil.copytree(ROOT/'public',OUT,dirs_exist_ok=True,copy_function=copy_changed)
shutil.copy2(ROOT/'styles.css',OUT/'styles.css')
shutil.copy2(ROOT/'custom.css',OUT/'custom.css')
pages=[('index','Home'),('research','Research'),('teaching','Teaching'),('cv','CV'),('contact','Contact')]
socials=json.loads((DATA/'socials.json').read_text(encoding='utf-8'))
coauthors=json.loads((DATA/'coauthors.json').read_text(encoding='utf-8'))
assets=json.loads((DATA/'images.json').read_text(encoding='utf-8'))
update_file = DATA/'updated.json'
updates = read_records(update_file)
def blocks(page):return json.loads((DATA/(page+'.json')).read_text(encoding='utf-8'))
def clean(s): return s.replace('\xa0',' ').strip()
def para(s,cls=''):return f'<p class="{cls}">{clean(s)}</p>'
def profiles(icons=False):
    if icons:
        return '<div class="social-icons">'+''.join(f'<a href="{escape(s["url"],quote=True)}"><img src="{escape(s["icon"],quote=True)}" alt="" width="32" height="32"><span>{escape(s["name"])}</span></a>' for s in socials)+'</div>'
    return '<div class="profiles">'+''.join(f'<a href="{escape(s["url"],quote=True)}">{escape(s["name"])}<span aria-hidden="true"> ↗</span></a>' for s in socials)+'</div>'
def conference_refs(s):
    s=re.sub(r'\s+Previously known as', '<br>Previously known as', s)
    return re.sub(r'(?<!\w)(\d{1,2})(?!\w)',lambda m:f'<a href="#conference-{m[1]}">{m[1]}</a>',s)
def document(page,title,body,subtitle='',home=False):
    plain_title=re.sub('<[^>]+>',' ',title)
    nav=''.join(f'<a href="{p}.html"'+(' aria-current="page"' if p==page else '')+f'>{n}</a>' for p,n in pages)
    descriptions = {
        'index': 'Juan Francisco Blázquiz Pulido, also written as Juan Francisco Blazquiz Pulido. Official academic website: Assistant Professor of Economics, University of Valencia.',
        'research': 'Research by Juan Francisco Blázquiz Pulido: publications, working papers and conferences in behavioral and experimental economics and game theory.',
        'teaching': 'Teaching experience of Juan Francisco Blázquiz Pulido at the University of Valencia, University of Alicante and IMT School for Advanced Studies Lucca.',
        'cv': 'Curriculum vitae of Juan Francisco Blázquiz Pulido, Assistant Professor at the University of Valencia. View and download the latest academic CV.',
        'contact': 'Contact Juan Francisco Blázquiz Pulido: email addresses and postal address at the Department of Economic Analysis, University of Valencia.',
    }
    desc = descriptions[page]
    image=escape(assets['inicio' if home else page],quote=True)
    if home:
        title = 'Juan Francisco <span class="surname">Blázquiz Pulido</span>'
    analytics = json.loads((DATA/'analytics.json').read_text(encoding='utf-8'))
    token = analytics.get('cloudflare_token', '').strip()
    analytics_script = ''
    if token:
        if not re.fullmatch(r'[a-fA-F0-9]{32}', token):
            raise ValueError('Cloudflare beacon token must contain 32 hexadecimal characters')
        settings = json.dumps({'token': token})
        host = json.dumps(analytics['hostname'])
        analytics_script = f"<script>if(location.hostname==={host}){{const s=document.createElement('script');s.defer=true;s.src='https://static.cloudflareinsights.com/beacon.min.js';s.setAttribute('data-cf-beacon',JSON.stringify({settings}));document.body.appendChild(s);}}</script>"
    # HOME_HERO_TAGLINE: remove the HTML comment delimiters below to restore it.
    # Edit the words here to replace the optional line above your name.
    tagline='<!-- HOME_HERO_TAGLINE: <p class="eyebrow">ECONOMICS · BEHAVIOUR · DECISIONS</p> -->' if home else ''
    topics='<div class="research-tags"><span>Unethical behavior</span><span>Punishment</span><span>Social norms</span><span>Strategic sophistication</span></div>' if home else ''
    if page == 'research':
        fields = [
            ('Behavioral & Experimental Economics', ['Unethical behavior', 'Punishment', 'Social norms', 'Strategic sophistication']),
            ('Game Theory', ['Evolution', 'Learning']),
        ]
        topics = '<div id="fields" class="research-field-rows">' + ''.join(
            '<div class="research-field-row"><strong>' + escape(field) + '</strong><div class="research-tags">'
            + ''.join(f'<span>{escape(tag)}</span>' for tag in tags) + '</div></div>'
            for field, tags in fields
        ) + '</div>'
    hero=f'<section class="hero hero-{page} {"hero-home" if home else ""}" aria-labelledby="page-title"><img class="hero-image hero-image-{page}" src="{image}" alt="" fetchpriority="high"><div class="hero-shade"></div><div class="hero-content wrap">{tagline}<h1 id="page-title">{title}</h1>{para(subtitle,"hero-subtitle") if subtitle else ""}{topics}</div></section>'
    html=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{'Juan Francisco Blázquiz Pulido | Economics' if home else plain_title+' | Juan Francisco Blázquiz Pulido'}</title><meta name="description" content="{escape(desc,quote=True)}"><meta name="color-scheme" content="light dark"><meta name="theme-color" media="(prefers-color-scheme: light)" content="#ffffff"><meta name="theme-color" media="(prefers-color-scheme: dark)" content="#101b29"><meta property="og:title" content="{escape(plain_title,quote=True)}"><meta property="og:description" content="{escape(desc,quote=True)}"><meta property="og:type" content="website"><script src="theme.js"></script><link rel="stylesheet" href="styles.css"><link rel="stylesheet" href="custom.css"><script src="header.js" defer></script><link rel="icon" href="{escape(assets['portrait'],quote=True)}" type="image/jpeg"></head>
<body><a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap header-inner"><a class="brand" href="index.html"><img class="brand-photo" src="{escape(assets['portrait'],quote=True)}" alt="" width="52" height="52"><span>Juanfran <span class="surname">Blázquiz Pulido</span></span></a><nav aria-label="Main navigation">{nav}<button id="theme-toggle" class="theme-toggle" type="button" hidden aria-label="Colour theme: Auto">◐</button></nav></div></header><main id="main">{hero}{body}</main><footer><div class="wrap"><div class="footer-top"><div><a class="footer-name" href="index.html">Juan Francisco Blázquiz Pulido</a><p><a href="https://www.uv.es/uvweb/college/en/profile-1285950309813.html?p2=blazpu@uv.es&amp;idA=">Department of Economic Analysis</a><br><a href="https://www.uv.es/uvweb/college/en/university-valencia-1285845048380.html">University of Valencia</a></p></div><div><p class="footer-label">Find me online</p>{profiles()}</div></div><div class="footer-bottom"><span>Content last updated: __UPDATED__</span><a href="mailto:jf.blazquizpulido@imtlucca.it">Get in touch <span aria-hidden="true">↗</span></a></div></div></footer>{analytics_script}</body></html>'''
    canonical = SITE_URL + ('' if home else page + '.html')
    html = html.replace('</head>', f'<link rel="canonical" href="{canonical}"><meta property="og:url" content="{canonical}"></head>')
    # Use one home URL consistently; /index.html remains a working canonical alias.
    html = html.replace('href="index.html"', 'href="./"')
    person = {
        '@type': 'Person', '@id': SITE_URL + '#person',
        'name': 'Juan Francisco Blázquiz Pulido',
        'alternateName': ['Juanfran Blázquiz Pulido', 'Juan Francisco Blazquiz Pulido', 'Juanfran Blazquiz Pulido'],
        'url': SITE_URL, 'image': SITE_URL + assets['portrait'],
        'jobTitle': 'Assistant Professor',
        'worksFor': {'@type': 'CollegeOrUniversity', 'name': 'University of Valencia',
                     'alternateName': 'Universitat de València', 'url': 'https://www.uv.es/'},
        'sameAs': [s['url'] for s in socials],
    }
    structured = {'@context': 'https://schema.org',
                  '@type': 'ProfilePage' if home else 'WebPage',
                  '@id': canonical + '#webpage', 'url': canonical,
                  'name': 'Juan Francisco Blázquiz Pulido | Academic website' if home else plain_title + ' | Juan Francisco Blázquiz Pulido',
                  'description': desc}
    structured['mainEntity' if home else 'about'] = person if home else {'@id': SITE_URL + '#person'}
    markup = json.dumps(structured, ensure_ascii=False).replace('<', '\\u003c')
    html = html.replace('</head>', '<script type="application/ld+json">' + markup + '</script></head>')
    # Changed CSS gets a new URL so browsers do not reuse an older cached layout.
    for stylesheet in ('styles.css', 'custom.css'):
        version = fingerprint([(OUT/stylesheet).read_text(encoding='utf-8')])[:12]
        html = html.replace(f'href="{stylesheet}"', f'href="{stylesheet}?v={version}"')
    # Version the embedded PDF and every download link together when its bytes change.
    cv_path = 'assets/CV_Juanfran_Blazquiz.pdf'
    cv_version = hashlib.sha256((OUT/cv_path).read_bytes()).hexdigest()[:12]
    html = html.replace(f'"{cv_path}"', f'"{cv_path}?v={cv_version}"')
    # Compare the page and its actual local assets, excluding the date itself.
    parts = [html]
    dependencies = set()
    for reference in re.findall(r'(?:src|href|data)="([^"]+)"', html):
        url = urlsplit(unescape(reference))
        if not url.scheme and not url.netloc and url.path and not url.path.endswith('.html'):
            dependencies.add(url.path)
    for name in sorted(dependencies):
        path = OUT/name
        if path.is_file():
            parts.extend([name, path.read_text(encoding='utf-8') if path.suffix in {'.css', '.js', '.svg'} else path.read_bytes()])
    updates[page] = changed_record(updates.get(page), fingerprint(parts))
    html = html.replace('__UPDATED__', english_date(updates[page]['date']))
    (OUT/(page+'.html')).write_text(html,encoding='utf-8')

def news_section():
    entries = json.loads((DATA/'news.json').read_text(encoding='utf-8'))
    items = []
    for entry in entries:
        title = escape(entry['title'])
        url = entry.get('url', '')
        if url:
            if not (url.startswith(('https://', 'http://')) or re.fullmatch(r'[a-z-]+\.html(?:#[a-z0-9-]+)?', url)):
                raise ValueError('News links must use HTTP(S) or a local HTML page')
            title = f'<a href="{escape(url, quote=True)}">{title}</a>'
        label = escape(entry.get('label', entry.get('date', '')))
        title = escape(entry.get('prefix', '')) + title + escape(entry.get('suffix', ''))
        detail = escape(entry.get('text', ''))
        detail_html = f'<p>{detail}</p>' if detail else ''
        items.append(f'<li><span class="news-label">{label}</span><div><p class="news-title">{title}</p>{detail_html}</div></li>')
    content = '<ul class="news-list">' + ''.join(items) + '</ul>' if items else '<p class="news-empty">Conference appearances, new papers and publication updates will appear here.</p>'
    return '<section class="home-news" aria-labelledby="news-title"><h2 id="news-title">News</h2>' + content + '</section>'

home=blocks('inicio')
body=f'''<div class="wrap about-layout"><aside class="profile"><img class="portrait" src="{escape(assets['portrait'],quote=True)}" alt="Juan Francisco Blázquiz Pulido" width="1280" height="1280"><div class="profile-caption"><span class="eyebrow">ASSISTANT PROFESSOR</span><p>Valencia, Spain</p></div><div class="profile-actions"><a class="button" href="research.html#publications">Publications</a><a class="button" href="cv.html">CV</a><a class="button" href="mailto:jf.blazquizpulido@imtlucca.it">Email</a></div><div class="profile-section"><h3>Find me online</h3>{profiles(icons=True)}</div></aside><article class="biography"><h2>Welcome to my academic website!</h2><p class="intro-note">You can call me <strong>Juanfran</strong>, a Spanish short form of Juan Francisco.</p><p class="eyebrow accent">ABOUT ME</p>{''.join(para(home[i]['html']) for i in [3,4,5])}<div class="text-actions"><a href="research.html">Explore my research <span aria-hidden="true">→</span></a><a href="contact.html">Contact me <span aria-hidden="true">↗</span></a></div>{news_section()}</article></div>'''
# On phones the profile links follow News; CSS shows only one copy at a time.
body=body.replace('<div class="text-actions">', '<p class="muted name-variant">My name is also written as Juan Francisco Blazquiz Pulido, without the accent.</p><div class="text-actions">')
body=body.replace('</article>',f'<section class="mobile-profiles"><h2>Find me online</h2>{profiles(icons=True)}</section></article>')
document('index','Juan Francisco Blázquiz Pulido',body,'Assistant Professor · University of Valencia (UV)',True)

b=blocks('research')
def paper(title,meta,note,abstract=None,link=None):
    for name,url in coauthors.items():
        meta=meta.replace(name, f'<a href="{escape(url,quote=True)}">{escape(name)}</a>')
    title=f'<a href="{link}">{title}<span class="paper-arrow" aria-hidden="true"> ↗</span></a>' if link else title
    return f'<article class="paper"><h3>{title}</h3><p class="paper-meta">{meta}</p>{para(conference_refs(note),"paper-note") if note else ""}'+(f'<details><summary>Read abstract</summary>{para(abstract.removeprefix("Abstract: "),"abstract")}</details>' if abstract else '')+'</article>'
research='<div class="wrap research-layout"><aside class="section-nav" aria-label="Research sections"><p class="eyebrow">ON THIS PAGE</p>'+''.join(f'<a href="#{i}">{t}</a>' for i,t in [('publications','Publications'),('working-papers','Working papers'),('work-in-progress','Work in progress'),('conferences','Conferences'),('seminars','Seminars')])+'</aside><div class="research-content">'
research+='<section id="publications" class="content-section"><div class="section-heading"><h2>Publications</h2><span>01</span></div>'+paper("Who's the deceiver? Identifying deceptive intentions in communication",'With L. Polonio and E. Bilancini · <em>Games and Economic Behavior</em>, 2024',b[6]['html'],b[7]['html'],'https://doi.org/10.1016/j.geb.2024.02.006')+'</section>'
research+='<section id="working-papers" class="content-section"><div class="section-heading"><h2>Working papers</h2><span>01</span></div>'+paper('Evolution of Conventions in Uncertain Environments','With E. Bilancini and L. Boncinelli',b[10]['html'],b[11]['html'],'https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4360114')+'</section>'
research+='<section id="work-in-progress" class="content-section"><div class="section-heading"><h2>Work in progress</h2><span>04</span></div>'
research+=paper('Shooting the Messenger? The Role of Consequences and (Dis)Honesty in Punishment','<span class="tag">Job-market paper</span> Single-authored · Draft soon',b[14]['html'])
research+=paper('Unlocking strategic sophistication: How do we learn from different individuals and transfer it to new environments?','With S. Di Guida and L. Polonio · Collecting data',b[16]['html'])
research+=paper('Identity, Norms, and Anti-Social Behavior','With D. Aycinena and I. Rodríguez-Lara · Collecting data','')
research+=paper('The Role of Instructions on Strategic Sophistication','With T. Celadin, F. Panizza, E. Bilancini and L. Polonio · Drafting phase','')+'</section>'
research+='<section id="conferences" class="content-section"><div class="section-heading"><h2>Conferences</h2><span>2021–2026</span></div>'
opened=False
conference_start = next(i for i, item in enumerate(b) if clean(item['text']) == 'Conferences') + 1
seminars_start = next(i for i, item in enumerate(b) if clean(item['text']) == 'Seminars')
for block in b[conference_start:seminars_start]:
    txt=clean(block['text']);html=clean(block['html'])
    if not txt:continue
    if re.fullmatch(r'20\d{2}',txt):
        if opened:research+='</ol></div>'
        research+=f'<div class="conference-year"><h3>{txt}</h3><ol class="conference-list">';opened=True
    else:
        match=re.match(r'(\d+)\)\s*',txt)
        if match:
            n=match[1];html=re.sub(r'^\d+\)\s*','',html)
            research+=f'<li id="conference-{n}"><span class="conference-number">{n.zfill(2)}</span><p>{html}</p></li>'
if opened:research+='</ol></div>'
research+='</section><section id="seminars" class="content-section"><h2>Seminars</h2>'+para(b[seminars_start+1]['html'])+'</section></div></div>'
document('research','Research',research)

courses=json.loads((DATA/'courses.json').read_text(encoding='utf-8'))
teaching='<div class="wrap teaching-content">'
for level in ['Undergraduate','Graduate']:
    teaching+=f'<section class="teaching-section"><div><p class="eyebrow accent">TEACHING EXPERIENCE</p><h2>{level} level</h2></div><div>'
    for c in [c for c in courses if c['level']==level]:
        language=f'<span>Taught in {escape(c["language"])}</span>' if c.get('language') else ''
        role=f'<p class="course-role">{escape(c["role"])}</p>' if c.get('role') else ''
        teaching+=f'<article class="course"><div class="course-meta"><span>{escape(c["term"])}</span>{language}</div><h3><a href="{escape(c["url"],quote=True)}">{escape(c["title"])}</a></h3>{role}<p>{escape(c["degree"])}<br><span class="muted">{escape(c["institution"])}</span></p></article>'
    teaching+='</div></section>'
teaching+='</div>'
document('teaching','Teaching',teaching)

cv='''<div class="wrap cv-content"><div class="cv-intro"><div><p class="eyebrow accent">CURRICULUM VITAE</p><h2>My academic experience.</h2><p>You can download my CV in PDF format below.</p></div><a class="button" href="assets/CV_Juanfran_Blazquiz.pdf" download>Download CV <span aria-hidden="true">↓</span></a></div><object class="cv-preview" data="assets/CV_Juanfran_Blazquiz.pdf" type="application/pdf" aria-label="Curriculum vitae PDF"><p><a href="assets/CV_Juanfran_Blazquiz.pdf">Open the CV (PDF)</a></p></object><p class="muted"><a href="assets/CV_Juanfran_Blazquiz.pdf">Open PDF in your browser ↗</a></p></div>'''
document('cv','Curriculum vitae',cv)

contact=f'''<div class="wrap contact-content"><div class="contact-grid"><section class="contact-information"><span class="contact-number">EMAIL</span><h3>Email addresses</h3><div class="contact-emails"><a class="email" href="mailto:jf.blazquizpulido@imtlucca.it">jf.blazquizpulido@imtlucca.it ↗</a><a class="email" href="mailto:juan.blazquiz@uv.es">juan.blazquiz@uv.es ↗</a></div></section><section class="contact-information"><span class="contact-number">ADDRESS / SPAIN</span><h3>Universitat de València</h3><address>Departament d’Anàlisi Econòmica<br>Av. dels Tarongers, s/n<br>46022 Valencia, Spain</address></section></div><section class="contact-socials"><h2>Find me online</h2>{profiles(icons=True)}</section></div>'''
document('contact','Contact',contact)
(OUT/'.nojekyll').write_text('')
# Retain the original home-page name for bookmarks and migrated links.
(OUT/'inicio.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=index.html"><title>Juan Francisco Blázquiz Pulido</title><a href="index.html">Go to the homepage</a></html>',encoding='utf-8')
# Only canonical public pages, using the persisted real content-change dates.
urls = [SITE_URL + ('' if page == 'index' else page + '.html') for page, _ in pages]
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{escape(url)}</loc><lastmod>{updates[page]["date"]}</lastmod></url>\n' for (page, _), url in zip(pages, urls)) + '</urlset>\n', encoding='utf-8')
(OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n', encoding='utf-8')
write_records(update_file, updates)
print('Built five pages, home alias, sitemap, robots.txt, stylesheet and assets in dist/')

