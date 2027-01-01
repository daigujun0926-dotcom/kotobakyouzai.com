"""Current homepage catalog: static markup, article-backed products and affiliate destinations."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]

class Catalog(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.cards, self.rows, self.links, self.ids = [], [], [], []
        self.current = None
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "article" and "product" in a.get("class", "").split():
            self.current = dict(a, links=[])
            self.cards.append(self.current)
        if tag == "tr" and "data-product-id" in a:
            self.rows.append(a)
        if tag == "a" and "href" in a:
            self.links.append(a)
            if self.current is not None:
                self.current["links"].append(a)

    def handle_endtag(self, tag):
        if tag == "article":
            self.current = None

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.page = Catalog((ROOT / "index.html").read_text())

    def test_thirty_unique_static_cards_and_rows(self):
        cards = self.page.cards
        self.assertEqual(len(cards), 30)
        self.assertEqual(len({c["data-asin"] for c in cards}), 30)
        self.assertEqual(len({c["id"] for c in cards}), 30)
        self.assertEqual([r["data-product-id"] for r in self.page.rows], [c["id"] for c in cards])
        self.assertEqual(len(self.page.ids), len(set(self.page.ids)))
        self.assertTrue(all("hidden" not in c for c in cards))

    def test_purchase_links_and_comparison(self):
        link_by_placement = {}
        for a in self.page.links:
            placement = a.get("data-placement")
            if placement not in ("finder-button", "finder-image", "compare"):
                continue
            u = urlparse(a["href"])
            self.assertEqual(parse_qs(u.query).get("tag"), ["kotobakyouzai-22"])
            self.assertIn("sponsored", a["rel"].split())
            self.assertIn(u.netloc, ("www.amazon.co.jp", "amzn.asia"))
            self.assertTrue(a["aria-label"])
            link_by_placement.setdefault(placement, {})[a["data-asin"]] = a["href"]
        self.assertEqual({k: len(v) for k, v in link_by_placement.items()}, {"finder-image": 30, "finder-button": 30, "compare": 30})
        self.assertEqual(link_by_placement["finder-image"], link_by_placement["finder-button"])
        self.assertEqual(link_by_placement["finder-button"], link_by_placement["compare"])
        details = [a["href"][1:] for a in self.page.links if "compare-detail" in a.get("class", "").split()]
        self.assertEqual(details, [c["id"] for c in self.page.cards])

    def test_22_added_products_have_existing_article_sources(self):
        added = [c for c in self.page.cards if c["id"].startswith("product-asin-")]
        self.assertEqual(len(added), 22)
        for card in added:
            asin = card["data-asin"]
            sources = [a["href"] for a in card["links"] if "source-link" in a.get("class", "").split()]
            self.assertEqual(len(sources), 1)
            source = ROOT / sources[0].strip("/") / "index.html"
            self.assertTrue(source.exists(), source)
            article = Catalog(source.read_text())
            self.assertTrue(any(urlparse(a["href"]).path.startswith("/dp/" + asin) and parse_qs(urlparse(a["href"]).query).get("tag") == ["kotobakyouzai-22"] for a in article.links), asin)
            for a in card["links"]:
                if a.get("data-placement") in ("finder-button", "finder-image"):
                    self.assertEqual(a["href"], f"https://www.amazon.co.jp/dp/{asin}?tag=kotobakyouzai-22")
            self.assertTrue(card["data-description"])
            self.assertEqual(len(re.findall(r"^[A-Z0-9]{10}$", asin)), 1)

if __name__ == "__main__":
    unittest.main()
