import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from news import Article, NewsAggregator, demo  # noqa: E402


def make(title="A story", url="https://example.com/a", **kwargs):
    return Article(title, kwargs.pop("source", "Wire"), url, **kwargs)


class ArticleTests(unittest.TestCase):
    def test_rejects_empty_title(self):
        with self.assertRaises(ValueError):
            make(title="  ")

    def test_rejects_bad_url(self):
        with self.assertRaises(ValueError):
            make(url="ftp://example.com/a")

    def test_rejects_bad_date(self):
        with self.assertRaises(ValueError):
            make(published="31-12-2026")

    def test_tags_normalised(self):
        self.assertEqual(make(tags=[" AI ", "ai", "Phones"]).tags, ["ai", "phones"])

    def test_engagement_weights_shares(self):
        self.assertEqual(make(views=100, shares=3).engagement, 130)


class AggregatorTests(unittest.TestCase):
    def setUp(self):
        self.news = demo()

    def test_demo_dedupes_same_story(self):
        self.assertEqual(len(self.news), 3)

    def test_duplicate_url_ignored(self):
        dupe = make(title="Different headline", url="https://www.example.com/sport/final-over/")
        self.assertFalse(self.news.add(dupe))

    def test_latest_orders_by_date(self):
        self.assertEqual(self.news.latest()[0].published, "2026-12-31")
        self.assertEqual(self.news.latest()[-1].category, "weather")

    def test_trending_by_engagement(self):
        self.assertEqual(self.news.trending(1)[0].category, "sport")

    def test_filters(self):
        self.assertEqual(len(self.news.by_category("Technology")), 1)
        self.assertEqual(len(self.news.by_source("sports wire")), 1)
        self.assertEqual(len(self.news.by_tag("ai")), 1)
        self.assertEqual(len(self.news.on_or_after("2026-12-31")), 2)

    def test_search_needs_all_terms(self):
        self.assertEqual(len(self.news.search("on-device ai")), 1)
        self.assertEqual(self.news.search("ai cricket"), [])
        self.assertEqual(self.news.search(""), [])

    def test_sources_and_categories(self):
        self.assertIn("Tech Daily", self.news.sources())
        self.assertEqual(self.news.categories(), ["sport", "technology", "weather"])

    def test_import_rss(self):
        xml = """<rss version="2.0"><channel>
        <item><title>First</title><link>https://example.com/1</link>
        <description>One</description><pubDate>2026-12-31</pubDate></item>
        <item><title>First</title><link>https://example.com/1b</link></item>
        <item><title>No link</title></item>
        </channel></rss>"""
        fresh = NewsAggregator()
        self.assertEqual(fresh.import_rss(xml, "Feed", "technology"), 1)
        self.assertEqual(fresh.articles[0].published, "2026-12-31")

    def test_saved_reading_list(self):
        url = "https://EXAMPLE.com/tech/on-device-ai/"
        self.assertTrue(self.news.save(url))
        self.assertFalse(self.news.save("https://example.com/missing"))
        self.assertEqual([a.category for a in self.news.saved()], ["technology"])
        self.assertEqual(len(self.news.unread_saved()), 1)
        self.assertTrue(self.news.mark_read(url))
        self.assertEqual(self.news.unread_saved(), [])
        self.assertTrue(self.news.unsave(url))
        self.assertEqual(self.news.saved(), [])
        self.assertFalse(self.news.unsave(url))

    def test_digest_prefers_categories(self):
        digest = self.news.digest(limit=2, preferred=["weather"])
        self.assertEqual(digest[0].category, "weather")
        self.assertEqual(digest[1].category, "sport")  # then trending

    def test_saved_state_survives_json(self):
        self.news.save("https://example.com/sport/final-over")
        self.news.mark_read("https://example.com/sport/final-over")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "news.json"
            self.news.save_json(path)
            loaded = NewsAggregator.load_json(path)
        self.assertEqual(len(loaded.saved()), 1)
        self.assertEqual(loaded.unread_saved(), [])

    def test_json_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "news.json"
            self.news.save_json(path)
            loaded = NewsAggregator.load_json(path)
        self.assertEqual(len(loaded), 3)
        self.assertEqual(loaded.trending(1)[0].title, self.news.trending(1)[0].title)


if __name__ == "__main__":
    unittest.main()
