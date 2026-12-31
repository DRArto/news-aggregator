# News Aggregator

Day 10 of a 99-projects series — an original, dependency-free Python
implementation of a news aggregator. No code copied from any reference
repository; the project list was inspiration only. Articles are supplied by
the caller or parsed from an RSS string, so everything runs and is tested
offline with no API key.

## Features

- Collect articles from many sources, with title, source, URL, category,
  summary, publish date, tags, views and shares
- Duplicate detection by normalised URL and headline, so the same story
  from two outlets lands once
- Latest feed (newest first) and trending (views + weighted shares)
- Filter by category, source, tag or date; full-text search over title,
  summary and tags
- Import RSS 2.0 feeds from an XML string
- Reading-time estimate per article
- Save/load the whole collection as JSON
- Saved reading list: save/unsave stories, mark read, unread list
- Daily digest: top stories with your preferred categories first

## How to use (step by step)

No install and no dependencies — you only need Python 3.9+. It runs offline; there is no API key and no live fetching.

1. Clone the repo and enter it:
   ```bash
   git clone https://github.com/DRArto/news-aggregator.git
   cd news-aggregator
   ```
2. Check Python is available: `python3 --version` (3.9 or newer).
3. Run the built-in demo:
   ```bash
   python3 news.py
   ```
   Output:
   ```text
   3 stories from 3 sources
   [sport] India win a thriller in the final over — Sports Wire (1 min read)
   [technology] Small models, big week: on-device AI goes mainstream — Tech Daily (1 min read)
   [weather] Monsoon arrives early over the coast — Weather Desk (1 min read)
   Trending: India win a thriller in the final over (15500 engagement)
   ```
4. Use it as a library with your own articles. Load the sample JSON, then query it:
   ```python
   from news import NewsAggregator

   agg = NewsAggregator.load_json("examples/sample_news.json")
   print(len(agg), agg.categories())          # 2 ['technology', 'weather']
   for article in agg.latest(2):              # newest first
       print(article.category, article.title)
   print([a.title for a in agg.search("models")])
   ```
   Run that as `python3 your_script.py` from inside the repo folder.
5. Add your own stories with `agg.add(Article(...))` or `agg.add_many([...])` (duplicates by URL/headline are skipped), or import RSS 2.0 XML with `agg.import_rss(xml_text, source="My Feed")`. Save the collection back with `agg.save_json("my_news.json")`. See `examples/sample_news.json` for the article fields.

### Main methods
- `latest(limit)` / `trending(limit)` — newest feed / views + weighted shares.
- `by_category(name)`, `by_source(name)`, `by_tag(tag)`, `on_or_after("YYYY-MM-DD")` — filters.
- `search(query)` — full-text search over title, summary and tags.
- `save(url)`, `mark_read(url)`, `unread_saved()`, `digest(limit, preferred=[...])` — reading list and daily digest.
- Tests: `python3 -m unittest discover -s tests -v`.

## Run

```bash
python3 news.py
python3 -m unittest discover -s tests -v
```

Example output:

```text
3 stories from 3 sources
[sport] India win a thriller in the final over — Sports Wire (1 min read)
[technology] Small models, big week: on-device AI goes mainstream — Tech Daily (1 min read)
[weather] Monsoon arrives early over the coast — Weather Desk (1 min read)
Trending: India win a thriller in the final over (15500 engagement)
```

See `examples/sample_news.json` for the JSON format.
