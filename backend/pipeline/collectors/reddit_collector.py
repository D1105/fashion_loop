"""
Reddit collector using PRAW.
Scrapes fashion subreddits for trend term mentions.
"""
from __future__ import annotations
import os
import json
from datetime import datetime
from pathlib import Path
from collections import defaultdict

try:
    import praw
    PRAW_AVAILABLE = True
except ImportError:
    PRAW_AVAILABLE = False

SUBREDDITS = [
    "femalefashionadvice",
    "malefashionadvice",
    "streetwear",
    "findfashion",
    "fashionadvice",
]

# Common fashion trend terms to track
TRACK_TERMS = [
    "quiet luxury", "gorpcore", "ballet core", "cottagecore", "dark academia",
    "normcore", "old money", "y2k", "coastal grandmother", "mob wife",
    "bimbo", "coquette", "soft girl", "dark feminine", "mermaidcore",
    "barbiecore", "sheer", "office siren", "clean girl", "indie sleaze",
    "logomania", "micro bag", "chunky chain", "statement sneaker",
]


def collect_reddit(output_dir: Path) -> dict:
    """
    Collect Reddit mention data for fashion trends.
    Returns: {term: {mention_count, sentiment_score, sample_posts, subreddits}}
    """
    if not PRAW_AVAILABLE:
        print("  [reddit_collector] praw not available, skipping")
        return {}

    client_id = os.getenv("REDDIT_CLIENT_ID", "")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET", "")

    if not client_id or not client_secret:
        print("  [reddit_collector] REDDIT_CLIENT_ID/SECRET not set, skipping")
        return {}

    reddit = praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent="fashion_loop_collector/0.1",
    )

    term_data: dict[str, dict] = defaultdict(lambda: {
        "mention_count": 0,
        "upvotes": 0,
        "sample_posts": [],
        "subreddits": [],
    })

    for subreddit_name in SUBREDDITS:
        try:
            subreddit = reddit.subreddit(subreddit_name)
            posts = list(subreddit.hot(limit=50)) + list(subreddit.new(limit=50))

            for post in posts:
                text = f"{post.title} {post.selftext}".lower()

                for term in TRACK_TERMS:
                    if term in text:
                        term_data[term]["mention_count"] += 1
                        term_data[term]["upvotes"] += post.score
                        if subreddit_name not in term_data[term]["subreddits"]:
                            term_data[term]["subreddits"].append(subreddit_name)
                        if len(term_data[term]["sample_posts"]) < 2:
                            term_data[term]["sample_posts"].append({
                                "title": post.title[:100],
                                "score": post.score,
                                "subreddit": subreddit_name,
                            })

        except Exception as e:
            print(f"  [reddit_collector] Error for r/{subreddit_name}: {e}")
            continue

    results = {k: v for k, v in term_data.items() if v["mention_count"] >= 1}

    output_dir.mkdir(parents=True, exist_ok=True)
    date_str = datetime.now().strftime("%Y-%m-%d")
    out_path = output_dir / f"reddit_{date_str}.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"  [reddit_collector] Saved {len(results)} terms to {out_path}")

    return results
