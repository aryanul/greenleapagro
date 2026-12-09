# One-off: pull content out of the old greenleapagro.com product pages into data/products.json
import json, re, sys, glob, os
from bs4 import BeautifulSoup
src = sys.argv[1]; out = sys.argv[2]
T = lambda el: re.sub(r'\s+', ' ', el.get_text(' ', strip=True)).strip() if el else ''
def img(el): return os.path.basename(el['src']) if el and el.get('src') else ''
data = []
for f in sorted(glob.glob(f'{src}/products/*.html')):
    s = BeautifulSoup(open(f, encoding='utf-8'), 'html.parser')
    m = s.find('main') or s
    hero = m.find(class_='page-hero')
    p = {'slug': os.path.basename(f)[:-5], 'title': T(s.title).replace(' | GreenLeap', ''),
         'desc': (s.find('meta', attrs={'name': 'description'}) or {}).get('content', ''),
         'category': T(hero.find(class_='eyebrow')), 'name': T(hero.find('h1')),
         'lede': T(hero.find(class_='lede')), 'hero': img(hero.find('img'))}
    sec = lambda i: m.find(id=i)
    o = sec('overview')
    if o: p['overview'] = {'h': T(o.find('h2')), 'p': [T(x) for x in o.select('.prose p')]}
    o = sec('features')
    if o: p['features'] = {'h': T(o.find('h2')), 'items': [[T(x.find('h3')), T(x.find('p'))] for x in o.select('.feature')]}
    o = sec('specs')
    if o:
        tbl = o.find('table')
        rows = [[T(c) for c in r.find_all(['th', 'td'])] for r in tbl.find_all('tr')] if tbl else []
        lists = [[T(h), [T(li) for li in h.find_next('ul').find_all('li')]] for h in o.find_all('h3') if h.find_next('ul')]
        notes = [T(x) for x in o.find_all('p') if 'eyebrow' not in (x.get('class') or []) and T(x)]
        p['specs'] = {'h': T(o.find('h2')), 'notes': notes, 'table': rows, 'lists': lists}
    o = sec('applications')
    if o: p['applications'] = {'h': T(o.find('h2')), 'lede': T(o.find(class_='lede')), 'tags': [T(x) for x in o.select('.tag')]}
    o = sec('advantages')
    if o: p['advantages'] = {'h': T(o.find('h2')), 'lede': T(o.find(class_='lede')) or T(o.find('p', class_=False)), 'items': [T(x) for x in o.find_all('li')]}
    o = sec('gallery')
    if o: p['gallery'] = [[img(a.find('img')), T(a.find(class_='masonry__cap'))] for a in o.select('.masonry__item')]
    o = sec('faq')
    if o: p['faq'] = [[T(x.find(['h3', 'button', 'summary'])), T(x.find(class_='faq__a'))] for x in o.select('.faq__item')]
    a = m.find(class_='prod-aside')
    if a:
        facts = [c for c in a.find_all(class_='aside-card') if 'Quick facts' in T(c)]
        p['facts'] = [T(li) for li in facts[0].find_all('li')] if facts else []
    sel = m.find('select', id='f-config')
    p['options'] = [T(o) for o in sel.find_all('option')][1:] if sel else []
    p['related'] = [a['href'].split('/')[-1][:-5] for a in m.select('article.card a[href$=".html"]')]
    data.append(p)
json.dump(data, open(out, 'w'), indent=1, ensure_ascii=False)
print(len(data), 'products'); [print(d['slug'], d['category'], len(d.get('features',{}).get('items',[])), len(d.get('specs',{}).get('table',[])), len(d.get('faq',[])), d['hero']) for d in data]
