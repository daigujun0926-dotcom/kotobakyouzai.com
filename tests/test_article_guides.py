"""Validate the new article cluster, homepage discovery, and affiliate URLs."""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import unittest
import xml.etree.ElementTree as ET
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parents[1]
SLUGS = ('shiritori', 'nakamawake', 'dekigoto')
BASE = 'https://kotobakyouzai.com'
VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
class Page(HTMLParser):
    def __init__(self, raw):
        super().__init__()
        self.tags, self.links, self.ids, self.cards, self.stack = [], [], [], [], []
        self.feed(raw)
    def handle_starttag(self, tag, attrs):
        d=dict(attrs)
        self.tags.append((tag,d))
        cls=d.get('class','').split()
        if 'article-card' in cls:
            self.cards.append(self.stack[-1][1] if self.stack else [])
        if 'id' in d: self.ids.append(d['id'])
        if tag=='a' and 'href' in d: self.links.append(d)
        if tag not in VOID: self.stack.append((tag,cls))
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==tag:
                del self.stack[i:]
                break

def read(path):
    return (ROOT/path).read_text()

class GuideTests(unittest.TestCase):
    def test_home_and_sitemap_discover_guides(self):
        home=Page(read('index.html'))
        links=[a['href'] for a in home.links if 'read-link' in a.get('class','').split()]
        locs=[e.text for e in ET.parse(ROOT/'sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        self.assertEqual(len(links),len(set(links)))
        self.assertEqual(len(locs),len(set(locs)))
        self.assertEqual(set(BASE+x for x in links),set(x for x in locs if '/articles/' in x))
        self.assertTrue(all('article-list' in parent for parent in home.cards))
        overview=Page(read('articles/nenchou/index.html'))
        for slug in SLUGS:
            p=f'/articles/{slug}/'
            self.assertIn(p,links)
            self.assertIn(p,[a['href'] for a in overview.links])

    def test_guides_metadata_and_navigation(self):
        site=Page(read('index.html'))
        sitemap=ET.parse(ROOT/'sitemap.xml')
        locs=[e.text.removeprefix(BASE) for e in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        for slug in SLUGS:
            raw=read(f'articles/{slug}/index.html')
            p=Page(raw)
            url=f'{BASE}/articles/{slug}/'
            self.assertEqual(sum(tag=='h1' for tag,_ in p.tags),1)
            self.assertEqual(len(p.ids),len(set(p.ids)))
            self.assertIn(('link',{'rel':'canonical','href':url}),p.tags)
            schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',raw,re.S)[1])
            self.assertEqual(schema['@type'],'Article')
            self.assertEqual(schema['mainEntityOfPage'],url)
            self.assertEqual(schema['datePublished'],'2027-01-01')
            self.assertIn('参考資料・商品情報',raw)
            self.assertIn('実使用レビューではありません',raw)
            for a in p.links:
                u=urlparse(a['href'])
                if not u.netloc:
                    if u.path.startswith('/articles/'):
                        self.assertIn(u.path,locs)
                    if u.fragment and u.path in ('','/'):
                        self.assertIn(u.fragment,site.ids if u.path=='/' else p.ids)

    def test_purchase_links_use_catalog_asins(self):
        catalog=Page(read('index.html'))
        asins={d['data-asin'] for tag,d in catalog.tags if tag=='article' and 'data-asin' in d}
        for slug in SLUGS:
            p=Page(read(f'articles/{slug}/index.html'))
            purchase=[]
            for a in p.links:
                u=urlparse(a['href'])
                if u.netloc=='www.amazon.co.jp':
                    asin=a['data-asin']
                    self.assertIn(asin,asins)
                    self.assertEqual(u.path,f'/dp/{asin}')
                    self.assertEqual(parse_qs(u.query),{'tag':['kotobakyouzai-22']})
                    self.assertIn('sponsored',a['rel'].split())
                    self.assertEqual(a['data-placement'],'article')
                    self.assertTrue(a.get('aria-label'))
                    purchase.append(asin)
            self.assertGreaterEqual(len(purchase),2)
            self.assertEqual(len(set(purchase)),len(purchase))

if __name__=='__main__':
    unittest.main()
