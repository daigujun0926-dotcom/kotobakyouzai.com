from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote
import json
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.attrs = []
        self.links = []
        self.ids = []
        self.headings = []
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        self.attrs.append((tag, d))
        if tag == "a" and "href" in d:
            self.links.append(d)
        if "id" in d:
            self.ids.append(d["id"])
        if tag == "h1":
            self.headings.append(tag)

def source_html():
    return (p for p in ROOT.rglob("*.html") if p.relative_to(ROOT).parts[0] != "dist")

def parse(path):
    return Page(path.read_text())

def target(url, page):
    if not url.path:
        return page
    p = ROOT / unquote(url.path.lstrip("/"))
    return p / "index.html" if p.is_dir() else p

class SiteTests(unittest.TestCase):
    def test_pages_one_heading_unique_ids(self):
        for p in source_html():
            page = parse(p)
            with self.subTest(page=p):
                self.assertEqual(len(page.headings), 1)
                self.assertEqual(len(page.ids), len(set(page.ids)))

    def test_internal_links_assets_and_fragments(self):
        for p in source_html():
            page = parse(p)
            for tag, d in page.attrs:
                for attr in ("href", "src"):
                    v = d.get(attr, "")
                    if not v or v.startswith(("https:", "http:", "mailto:", "data:")):
                        continue
                    u = urlparse(v)
                    t = target(u, p)
                    with self.subTest(page=p, url=v):
                        self.assertTrue(t.exists(), t)
                        if u.fragment:
                            self.assertIn(unquote(u.fragment), parse(t).ids)

    def test_all_affiliate_links_direct_and_tagged(self):
        links = []
        for p in source_html():
            for a in parse(p).links:
                u = urlparse(a["href"])
                self.assertNotEqual(u.netloc, "amzn.asia")
                if u.netloc == "www.amazon.co.jp" and u.path.startswith("/dp/"):
                    with self.subTest(page=p, url=a["href"]):
                        self.assertRegex(u.path, r"^/dp/[A-Z0-9]{10}$")
                        self.assertEqual(parse_qs(u.query), {"tag": ["kotobakyouzai-22"]})
                        self.assertIn("sponsored", a.get("rel", "").split())
                        self.assertEqual(a.get("data-asin"), u.path.split("/")[-1])
                        links.append(u.path)
        self.assertEqual(len(links), 44)
        self.assertEqual(len(set(links)), 15)

    def test_static_cards_comparison(self):
        p = parse(ROOT / "index.html")
        self.assertEqual(len([i for i in p.ids if i.startswith("product-") and i != "product-grid"]), 8)
        self.assertEqual(len([a for a in p.links if a.get("data-placement") == "compare"]), 8)
        self.assertEqual(len([a for a in p.links if a.get("data-placement") == "finder-button"]), 8)

    def test_sitemap_and_canonicals(self):
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [e.text for e in ET.parse(ROOT/"sitemap.xml").findall(".//s:loc", ns)]
        self.assertEqual(len(locs), 5)
        self.assertIn("https://kotobakyouzai.com/articles/toys/", locs)
        self.assertIn("https://kotobakyouzai.com/articles/picture-books/", locs)
        for loc in locs:
            p = target(urlparse(loc), ROOT/"index.html")
            page = parse(p)
            self.assertIn(("link", {"rel": "canonical", "href": loc}), page.attrs)
            raw = p.read_text()
            if "/articles/" in loc:
                schema = re.search(r'<script type="application/ld\+json">(.*?)</script>', raw, re.S)
                self.assertEqual(json.loads(schema[1])["@type"], "Article")
                self.assertIn("参考資料", raw)
        self.assertNotIn("https://kotobakyouzai.com/tools/revenue/", locs)
        self.assertIn('content="noindex,follow"', (ROOT/"tools/revenue/index.html").read_text())

    def test_original_domain_and_image(self):
        self.assertEqual((ROOT/"CNAME").read_text().strip(), "kotobakyouzai.com")
        data = (ROOT/"assets/hero.webp").read_bytes()
        self.assertEqual(data[:4], b"RIFF")
        self.assertEqual(data[8:12], b"WEBP")
        self.assertNotIn("data:image/webp;base64", (ROOT/"index.html").read_text())
        self.assertNotIn("アフィリエイト設定と収益シミュレーション", (ROOT/"index.html").read_text())

if __name__ == "__main__":
    unittest.main()
