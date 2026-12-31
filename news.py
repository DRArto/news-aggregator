"""News Aggregator — Day 10 of a 99-projects series.

Original, dependency-free Python. Articles are supplied by the caller or
parsed from an RSS/Atom string, so everything runs and is tested offline
with no API key and no network calls.
"""

from __future__ import annotations

import json
import math
import re
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

WORDS_PER_MINUTE = 200


def _normalise_url(url: str) -> str:
    parsed = urlparse(url.strip())
    host = parsed.netloc.lower().removeprefix("www.")
    path = parsed.path.rstrip("/") or "/"
    return f"{host}{path}"


def _normalise_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()


@dataclass
class Article:
    title: str
    source: str
    url: str
    category: str = "general"
    summary: str = ""
    published: str = ""  # ISO date, YYYY-MM-DD
    tags: list[str] = field(default_factory=list)
    views: int = 0
    shares: int = 0

    def __post_init__(self) -> None:
        self.title = self.title.strip()
        self.source = self.source.strip()
        self.url = self.url.strip()
        self.category = self.category.strip().lower() or "general"
        self.tags = sorted({t.strip().lower() for t in self.tags if t.strip()})
        if not self.title:
            raise ValueError("title must not be empty")
        if not self.source:
            raise ValueError("source must not be empty")
        if urlparse(self.url).scheme not in {"http", "https"}:
            raise ValueError("url must start with http:// or https://")
        if self.published:
            date.fromisoformat(self.published)  # raises on a bad date
        if self.views < 0 or self.shares < 0:
            raise ValueError("views and shares must not be negative")

    @property
    def reading_minutes(self) -> int:
        words = len(f"{self.title} {self.summary}".split())
        return max(1, math.ceil(words / WORDS_PER_MINUTE))

    @property
    def engagement(self) -> int:
        return self.views + 10 * self.shares


class NewsAggregator:
    """Collect articles from many sources, without duplicates."""

    def __init__(self) -> None:
        self._articles: list[Article] = []
        self._seen_urls: set[str] = set()
        self._seen_titles: set[str] = set()
        self._saved: set[str] = set()
        self._read: set[str] = set()

    def __len__(self) -> int:
        return len(self._articles)

    def add(self, article: Article) -> bool:
        """Add an article; return False if it is a duplicate."""
        url_key = _normalise_url(article.url)
        title_key = _normalise_title(article.title)
        if url_key in self._seen_urls or title_key in self._seen_titles:
            return False
        self._seen_urls.add(url_key)
        self._seen_titles.add(title_key)
        self._articles.append(article)
        return True

    def add_many(self, articles: list[Article]) -> int:
        return sum(1 for article in articles if self.add(article))

    @property
    def articles(self) -> list[Article]:
        return list(self._articles)

    def sources(self) -> list[str]:
        return sorted({a.source for a in self._articles})

    def categories(self) -> list[str]:
        return sorted({a.category for a in self._articles})

    def latest(self, limit: int = 10) -> list[Article]:
        ordered = sorted(
            self._articles, key=lambda a: (a.published, a.engagement), reverse=True
        )
        return ordered[:limit]

    def trending(self, limit: int = 5) -> list[Article]:
        ordered = sorted(self._articles, key=lambda a: a.engagement, reverse=True)
        return ordered[:limit]

    def by_category(self, category: str) -> list[Article]:
        wanted = category.strip().lower()
        return [a for a in self.latest(len(self)) if a.category == wanted]

    def by_source(self, source: str) -> list[Article]:
        wanted = source.strip().lower()
        return [a for a in self.latest(len(self)) if a.source.lower() == wanted]

    def by_tag(self, tag: str) -> list[Article]:
        wanted = tag.strip().lower()
        return [a for a in self.latest(len(self)) if wanted in a.tags]

    def search(self, query: str) -> list[Article]:
        terms = _normalise_title(query).split()
        if not terms:
            return []
        results = []
        for article in self.latest(len(self)):
            haystack = _normalise_title(
                f"{article.title} {article.summary} {' '.join(article.tags)}"
            )
            if all(term in haystack for term in terms):
                results.append(article)
        return results

    def on_or_after(self, day: str) -> list[Article]:
        date.fromisoformat(day)
        return [a for a in self.latest(len(self)) if a.published >= day]

    def import_rss(self, xml_text: str, source: str, category: str = "general") -> int:
        """Import RSS 2.0 <item> entries from a string. Returns count added."""
        root = ET.fromstring(xml_text)
        added = 0
        for item in root.iter("item"):
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            if not title or not link:
                continue
            published = ""
            pub_date = (item.findtext("pubDate") or "").strip()
            match = re.search(r"(\d{4})-(\d{2})-(\d{2})", pub_date)
            if match:
                published = match.group(0)
            article = Article(
                title=title,
                source=source,
                url=link,
                category=category,
                summary=(item.findtext("description") or "").strip(),
                published=published,
            )
            added += 1 if self.add(article) else 0
        return added

    # --- saved reading list -------------------------------------------
    def _find(self, url: str) -> Article | None:
        key = _normalise_url(url)
        return next((a for a in self._articles if _normalise_url(a.url) == key), None)

    def save(self, url: str) -> bool:
        article = self._find(url)
        if article is None:
            return False
        self._saved.add(_normalise_url(article.url))
        return True

    def unsave(self, url: str) -> bool:
        key = _normalise_url(url)
        if key not in self._saved:
            return False
        self._saved.discard(key)
        self._read.discard(key)
        return True

    def saved(self) -> list[Article]:
        return [a for a in self.latest(len(self)) if _normalise_url(a.url) in self._saved]

    def mark_read(self, url: str) -> bool:
        if not self.save(url):
            return False
        self._read.add(_normalise_url(url))
        return True

    def unread_saved(self) -> list[Article]:
        return [a for a in self.saved() if _normalise_url(a.url) not in self._read]

    def digest(self, limit: int = 5, preferred: list[str] | None = None) -> list[Article]:
        """Top stories: preferred categories first, then by engagement."""
        wanted = {c.strip().lower() for c in (preferred or [])}
        ordered = sorted(
            self._articles,
            key=lambda a: (a.category in wanted, a.engagement, a.published),
            reverse=True,
        )
        return ordered[:limit]

    def save_json(self, path: str | Path) -> None:
        data = {
            "articles": [asdict(article) for article in self._articles],
            "saved": sorted(self._saved),
            "read": sorted(self._read),
        }
        Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")

    @classmethod
    def load_json(cls, path: str | Path) -> NewsAggregator:
        aggregator = cls()
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        rows = data["articles"] if isinstance(data, dict) else data
        aggregator.add_many([Article(**row) for row in rows])
        if isinstance(data, dict):
            aggregator._saved = set(data.get("saved", []))
            aggregator._read = set(data.get("read", []))
        return aggregator


def demo() -> NewsAggregator:
    aggregator = NewsAggregator()
    aggregator.add_many(
        [
            Article(
                "Small models, big week: on-device AI goes mainstream",
                "Tech Daily",
                "https://example.com/tech/on-device-ai",
                category="technology",
                summary="Phones now run capable language models locally.",
                published="2026-12-31",
                tags=["ai", "phones"],
                views=4200,
                shares=180,
            ),
            Article(
                "India win a thriller in the final over",
                "Sports Wire",
                "https://example.com/sport/final-over",
                category="sport",
                summary="A last-over chase seals the series.",
                published="2026-12-31",
                tags=["cricket"],
                views=9100,
                shares=640,
            ),
            Article(
                "Monsoon arrives early over the coast",
                "Weather Desk",
                "https://example.com/weather/monsoon",
                category="weather",
                summary="Rainfall is above the seasonal average.",
                published="2026-12-30",
                tags=["rain", "monsoon"],
                views=1500,
                shares=40,
            ),
            # Same story from another outlet: deduped by normalised title.
            Article(
                "India win a thriller in the final over!",
                "Mirror News",
                "https://mirror.example/sport/final-over",
                category="sport",
                published="2026-12-31",
            ),
        ]
    )
    return aggregator


if __name__ == "__main__":
    news = demo()
    print(f"{len(news)} stories from {len(news.sources())} sources")
    for story in news.latest():
        print(
            f"[{story.category}] {story.title} — {story.source} "
            f"({story.reading_minutes} min read)"
        )
    top = news.trending(1)[0]
    print(f"Trending: {top.title} ({top.engagement} engagement)")
