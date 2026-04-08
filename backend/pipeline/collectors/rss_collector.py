"""
RSS collector for fashion publications.
Parses headlines and snippets to extract fashion term mentions.
"""
from __future__ import annotations
import json
import re
from datetime import datetime
from pathlib import Path
from collections import defaultdict

try:
    import feedparser
    FEEDPARSER_AVAILABLE = True
except ImportError:
    FEEDPARSER_AVAILABLE = False

# Fashion publication RSS feeds (tiered by Rogers adoption stage)
RSS_FEEDS = [
    # Tier 2 — Early Adopters
    {"url": "https://www.dazeddigital.com/rss", "publication": "Dazed", "tier": 2},
    {"url": "https://i-d.vice.com/en_uk/rss", "publication": "i-D", "tier": 2},
    # Tier 3 — Early Majority
    {"url": "https://www.vogue.com/feed/rss", "publication": "Vogue", "tier": 3},
    {"url": "https://www.businessoffashion.com/rss/news.xml", "publication": "BoF", "tier": 3},
    {"url": "https://hypebeast.com/feed", "publication": "Hypebeast", "tier": 3},
    {"url": "https://www.highsnobiety.com/feed/", "publication": "Highsnobiety", "tier": 3},
    # Tier 4 — Late Majority
    {"url": "https://www.thecut.com/style/rss.xml", "publication": "The Cut", "tier": 4},
    {"url": "https://www.refinery29.com/rss.xml", "publication": "Refinery29", "tier": 4},
]

# Fashion noun phrase patterns
TREND_PATTERNS = [
    r'\b(?:the\s+)?([A-Z][a-z]+(?:\s+[a-z]+){1,3})\s+(?:trend|aesthetic|look|era|style|moment|movement)\b',
    r'\b([a-z]+core)\b',
    r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:is\s+(?:back|having\s+a\s+moment|trending))\b',
]


def _extract_terms(text: str) -> list[str]:
    terms = []
    for pattern in TREND_PATTERNS:
        matches = re.findall(pattern, text, re.IGNORECASE)
        terms.extend(m.strip() for m in matches if len(m) > 4)
    return list(set(terms))


def collect_rss(output_dir: Path) -> dict:
    """
    Collect RSS data from fashion publications.
    Returns: {term: {mention_count, tier_mentions, sample_headlines, publications}}
    """
    if not FEEDPARSER_AVAILABLE:
        print("  [rss_collector] feedparser not available, skipping")
        return {}

    term_data: dict[str, dict] = defaultdict(lambda: {
        "mention_count": 0,
        "tier_mentions": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
        "sample_headlines": [],
        "publications": [],
    })

    for feed_config in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_config["url"])
            tier = feed_config["tier"]
            pub = feed_config["publication"]

            for entry in feed.entries[:30]:  # Last 30 articles
                text = f"{entry.get('title', '')} {entry.get('summary', '')}"
                terms = _extract_terms(text)

                for term in terms:
                    key = term.lower()
                    term_data[key]["mention_count"] += 1
                    term_data[key]["tier_mentions"][tier] = term_data[key]["tier_mentions"].get(tier, 0) + 1
                    if pub not in term_data[key]["publications"]:
                        term_data[key]["publications"].append(pub)
                    if len(term_data[key]["sample_headlines"]) < 3:
                        term_data[key]["sample_headlines"].append(entry.get("title", ""))

        except Exception as e:
            print(f"  [rss_collector] Error for {feed_config['publication']}: {e}")
            continue

    # Filter: at least 2 mentions
    results = {k: v for k, v in term_data.items() if v["mention_count"] >= 2}

    output_dir.mkdir(parents=True, exist_ok=True)
    date_str = datetime.now().strftime("%Y-%m-%d")
    out_path = output_dir / f"rss_{date_str}.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"  [rss_collector] Saved {len(results)} terms to {out_path}")

    return results
