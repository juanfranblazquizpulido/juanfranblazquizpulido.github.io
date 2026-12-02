from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,re,hashlib
from update_dates import english_date
root=Path(__file__).parent
out=root/'dist'
updates=json.loads((root/'content/updated.json').read_text(encoding='utf-8'))
for name in ('index', 'research', 'teaching', 'cv', 'contact'):
    html=(out/(name+'.html')).read_text(encoding='utf-8')
    assert 'Content last updated: '+english_date(updates[name]['date']) in html, name
    assert '__UPDATED__' not in html, name
class Page(HTMLParser):
    def __init__(self,text):
        super().__init__();self.ids=set();self.links=[];self.images=[];self.h1=0;self.feed(text)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'):self.ids.add(a['id'])
        if tag in ['a','link'] and a.get('href'):self.links.append(a['href'])
        if tag=='img':self.images.append(a.get('src'))
        if tag=='h1':self.h1+=1
verification_files = list(out.glob('google*.html'))
for p in verification_files:
    assert re.fullmatch(r'google[a-zA-Z0-9]+\.html', p.name), p.name
    assert p.read_text(encoding='utf-8').strip() == 'google-site-verification: ' + p.name, p.name
pages={p.name:Page(p.read_text(encoding='utf-8')) for p in out.glob('*.html') if p not in verification_files}
for name,page in pages.items():
    for href in page.links:
        u=urlsplit(href)
        if u.scheme or u.netloc:continue
        target=unquote(u.path) or name
        assert (out/target).exists(),(name,href)
        if u.fragment:assert u.fragment in pages[target].ids,(name,href)
    if name!='inicio.html':assert page.h1==1,name
    for src in page.images:
        assert not urlsplit(src).scheme,('Expected local image',name,src)
        assert (out/src).is_file(),(name,src)
research=(out/'research.html').read_text(encoding='utf-8')
for n in range(1,25):assert f'conference-{n}' in pages['research.html'].ids,n
assert research.count('<details>')==2
for idx in [7,11]:
    b=json.loads((root/'content/research.json').read_text(encoding='utf-8'))[idx]
    assert b['html'].removeprefix('Abstract: ').strip() in research
home=(out/'index.html').read_text(encoding='utf-8')
assert '<h2 id="news-title">News</h2>' in home
assert home.index('Explore my research') < home.index('id="news-title"')
assert 'conference-24' in pages['research.html'].ids
assert 'href="#conference-24">24</a>' in research
assert '16–18 December 2026' in research
for dest in ['x.com/juanfranbp4','linkedin.com/in/juan-francisco-blazquiz-pulido','scholar.google.es/citations?user=8MHfUIMAAAAJ','github.com/juanfranbp4','orcid.org/0000-0001-9426-1583','researchgate.net/profile/Juan-Francisco-Blazquiz-Pulido']:assert dest in home,dest
contact=(out/'contact.html').read_text(encoding='utf-8')
for email in ['jf.blazquizpulido@imtlucca.it','juan.blazquiz@uv.es']:assert 'mailto:'+email in contact
assert (out/'assets/CV_Juanfran_Blazquiz.pdf').read_bytes().startswith(b'%PDF')
cv_bytes=(out/'assets/CV_Juanfran_Blazquiz.pdf').read_bytes()
assert cv_bytes==(root/'public/assets/CV_Juanfran_Blazquiz.pdf').read_bytes()
cv_url='assets/CV_Juanfran_Blazquiz.pdf?v='+hashlib.sha256(cv_bytes).hexdigest()[:12]
cv_page=(out/'cv.html').read_text(encoding='utf-8')
assert f'data="{cv_url}"' in cv_page, 'CV viewer must use the current PDF version'
for name in ['index.html','cv.html']:
    cv_links=[link for link in pages[name].links if urlsplit(link).path=='assets/CV_Juanfran_Blazquiz.pdf']
    if name=='cv.html': assert cv_links, 'Missing CV download links'
    assert all(link==cv_url for link in cv_links), ('Stale CV link',name)
images=json.loads((root/'content/images.json').read_text(encoding='utf-8'))
for key in ['inicio','research','teaching','cv','contact']:
    assert images[key] in pages[('index' if key=='inicio' else key)+'.html'].images
    assert not urlsplit(images[key]).scheme,('Background must be local',key)
    assert (out/images[key]).is_file(),key
assert images['portrait'] in pages['index.html'].images
socials=json.loads((root/'content/socials.json').read_text(encoding='utf-8'))
assert len(socials)==7
assert [s['name'] for s in socials][:2]==['X','Bluesky']
for social in socials:
    assert social['url'] in pages['index.html'].links
    assert social['icon'] in pages['index.html'].images
assert '>Home</a>' in home
assert home.index('Welcome to my academic website!') < home.index('ABOUT ME')
assert home.index('You can call me <strong>Juanfran</strong>') < home.index('ABOUT ME')
assert '<span class="surname">Blázquiz Pulido</span>' in home
assert 'Spring 2022' in (out/'teaching.html').read_text(encoding='utf-8')
assert '<!-- HOME_HERO_TAGLINE:' in home
assert home.index('class="social-icons"') < home.index('</aside>')
assert 'class="brand-photo"' in home
assert 'research.html#publications' in pages['index.html'].links
assert 'mailto:jf.blazquizpulido@imtlucca.it' in pages['index.html'].links
assert '<br>Previously known as' in research
assert 'Piazza S. Francesco' not in contact
assert contact.index('EMAIL') < contact.index('ADDRESS / SPAIN')
assert images['contact_photo'] not in pages['contact.html'].images
assert 'class="hero-subtitle"' not in contact
assert contact.count('<section class="contact-information">') == 2
assert 'Graduate and undergraduate courses' not in (out/'teaching.html').read_text(encoding='utf-8')
for social in socials:assert social['icon'] in pages['contact.html'].images
for url in json.loads((root/'content/coauthors.json').read_text(encoding='utf-8')).values():assert url in pages['research.html'].links
print('PASS: internal links, local images, five pages, 24 conferences, both abstracts, seven profiles and icons, both emails, local CV, updated Home layout and commented tagline.')
from xml.etree import ElementTree
site_url='https://juanfranblazquizpulido.github.io/'
expected=[site_url]+[site_url+p+'.html' for p in ['research','teaching','cv','contact']]
locations=[node.text for node in ElementTree.parse(out/'sitemap.xml').findall('{*}url/{*}loc')]
assert locations==expected, locations
for page, url in zip(['index','research','teaching','cv','contact'],expected):
    html=(out/(page+'.html')).read_text(encoding='utf-8')
    assert html.count('rel="canonical"') == 1
    assert f'<link rel="canonical" href="{url}">' in html
    structured = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)[1])
    assert structured['url'] == url
    assert 'href="index.html"' not in html
    assert ElementTree.parse(out/'sitemap.xml').findall('{*}url/{*}lastmod')[expected.index(url)].text == updates[page]['date']
    if page == 'index':
        assert structured['@type'] == 'ProfilePage'
        assert structured['mainEntity']['name'] == 'Juan Francisco Blázquiz Pulido'
        assert 'Juan Francisco Blazquiz Pulido' in structured['mainEntity']['alternateName']
        assert '<p class="muted name-variant">My name is also written as Juan Francisco Blazquiz Pulido, without the accent.</p>' in html
        assert structured['mainEntity']['sameAs'] == [s['url'] for s in socials]
assert f'Sitemap: {site_url}sitemap.xml' in (out/'robots.txt').read_text(encoding='utf-8')
print('PASS: canonical URLs, sitemap, robots.txt and Google verification files.')
print('No browser visual test was performed.')
