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
