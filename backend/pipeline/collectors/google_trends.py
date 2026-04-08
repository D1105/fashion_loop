"""
Google Trends collector using pytrends.
Collects relative interest data for a seed list of fashion terms,
plus discovers rising queries in the Fashion & Style category.
"""
from __future__ import annotations
import time
import json
from datetime import datetime
from pathlib import Path

try:
    from pytrends.request import TrendReq
    PYTRENDS_AVAILABLE = True
except ImportError:
    PYTRENDS_AVAILABLE = False

# Seed terms — expanded over time
SEED_TERMS = [
    "quiet luxury fashion",
    "gorpcore",
    "ballet core fashion",
    "biopunk fashion",
    "sheer layering outfit",
    "artisanal bag",
    "cobalt jewelry",
    "office siren fashion",
    "normcore",
    "cottagecore",
    "Y2K fashion",
    "logomania",
    "micro bag",
    "chunky chain necklace",
    "statement sneaker",
    "skinny jeans trend",
]


def collect_google_trends(output_dir: Path, timeframe: str = "today 3-m") -> dict:
    """
    Collect Google Trends data for seed terms.
    Returns: {term: {interest_scores, is_rising, related_queries}}
    """
    if not PYTRENDS_AVAILABLE:
        print("  [google_trends] pytrends not available, skipping")
        return {}

    pytrends = TrendReq(hl="en-US", tz=360, timeout=(10, 25))
    results: dict[str, dict] = {}

    # Process in batches of 5 (Google Trends API limit)
    for i in range(0, len(SEED_TERMS), 5):
        batch = SEED_TERMS[i : i + 5]
        try:
            pytrends.build_payload(batch, cat=185, timeframe=timeframe, geo="")  # cat 185 = Fashion & Style
            interest_df = pytrends.interest_over_time()

            for term in batch:
                if term not in interest_df.columns:
                    continue
                series = interest_df[term].tolist()
                if not series:
                    continue
                # Momentum: compare last 4 weeks vs previous 4 weeks
                recent = sum(series[-4:]) / 4 if len(series) >= 4 else sum(series) / max(len(series), 1)
                earlier = sum(series[-8:-4]) / 4 if len(series) >= 8 else recent
                momentum = (recent - earlier) / max(earlier, 1)

                results[term] = {
                    "interest_scores": series,
                    "peak_interest": max(series),
                    "recent_avg": recent,
                    "momentum": momentum,
                    "is_rising": momentum > 0.1,
                }

            time.sleep(2)  # Rate limiting

        except Exception as e:
            print(f"  [google_trends] Error for batch {batch}: {e}")
            continue

    # Discover rising queries in Fashion & Style
    try:
        rising = pytrends.trending_searches(pn="united_states")
        rising_fashion = rising.head(20).values.flatten().tolist()
        results["__rising_queries__"] = {"queries": rising_fashion}
    except Exception:
        pass

    # Save raw output
    output_dir.mkdir(parents=True, exist_ok=True)
    date_str = datetime.now().strftime("%Y-%m-%d")
    out_path = output_dir / f"google_{date_str}.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"  [google_trends] Saved {len(results)} terms to {out_path}")

    return results
