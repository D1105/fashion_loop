#!/usr/bin/env python3
"""
Fashion Loop pipeline orchestrator.
Collects signals, classifies trends via Claude API, scores phases, detects lineage.

Usage:
  python backend/pipeline/run_pipeline.py [--dry-run] [--sources google,rss,reddit]
"""
import asyncio
import argparse
import json
import uuid
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from backend.app.config import settings
from backend.app.db.database import init_db, get_db
from backend.app.db import queries
from backend.app.models.trend import Trend, TrendSnapshot, Phase
from backend.app.services.classification import classify_trend, score_phase, detect_lineage
from backend.pipeline.collectors.google_trends import collect_google_trends
from backend.pipeline.collectors.rss_collector import collect_rss
from backend.pipeline.collectors.reddit_collector import collect_reddit

RAW_DIR = Path(settings.snapshots_dir).parent / "raw"


def merge_signals(google: dict, rss: dict, reddit: dict) -> dict[str, dict]:
    """Merge signals from all sources into a unified term map."""
    all_terms: dict[str, dict] = {}

    for term, data in google.items():
        if term.startswith("__"):
            continue
        key = term.lower().strip()
        all_terms[key] = {
            "term": term,
            "google": data,
            "rss": rss.get(key, {}),
            "reddit": reddit.get(key, {}),
        }

    for term, data in rss.items():
        key = term.lower().strip()
        if key not in all_terms:
            all_terms[key] = {"term": term, "google": {}, "rss": data, "reddit": reddit.get(key, {})}

    for term, data in reddit.items():
        key = term.lower().strip()
        if key not in all_terms:
            all_terms[key] = {"term": term, "google": {}, "rss": rss.get(key, {}), "reddit": data}

    return all_terms


async def run_pipeline(dry_run: bool = False, sources: list[str] | None = None):
    if sources is None:
        sources = ["google", "rss", "reddit"]

    print(f"\n{'='*60}")
    print(f"Fashion Loop Pipeline — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"Dry run: {dry_run} | Sources: {sources}")
    print(f"{'='*60}\n")

    await init_db()
    db = await get_db()

    try:
        # ── Step 1: Collect ──────────────────────────────────────────────
        print("Step 1: Collecting signals...")
        google_data = collect_google_trends(RAW_DIR) if "google" in sources else {}
        rss_data = collect_rss(RAW_DIR) if "rss" in sources else {}
        reddit_data = collect_reddit(RAW_DIR) if "reddit" in sources else {}

        merged = merge_signals(google_data, rss_data, reddit_data)
        print(f"  Merged {len(merged)} unique signal clusters\n")

        if not merged:
            print("No signals collected. Exiting.")
            return

        # ── Step 2: Get existing trends for deduplication ────────────────
        existing_trends = await queries.get_all_trends(db)
        existing_names = [t.name for t in existing_trends]
        existing_slugs = {t.slug: t for t in existing_trends}
        existing_ids = {t.id: t for t in existing_trends}

        # ── Step 3: Classify trends ──────────────────────────────────────
        print("Step 2: Classifying trends with Claude API...")
        classified: list[dict] = []

        for key, signals in list(merged.items())[:30]:  # Cap at 30 per run
            term = signals["term"]
            print(f"  Classifying: {term}")
            try:
                result = await classify_trend(term, signals, existing_names)
                if result.get("is_fashion_trend") and result.get("confidence", 0) > 0.6:
                    classified.append(result)
                    print(f"    ✓ {result['name']} ({result['category']})")
                else:
                    print(f"    ✗ Not a trend (confidence: {result.get('confidence', 0):.2f})")
            except Exception as e:
                print(f"    ! Error: {e}")
                continue

        print(f"  Classified {len(classified)} valid trends\n")

        if not classified:
            print("No trends classified. Exiting.")
            return

        # ── Step 4: Score phases ─────────────────────────────────────────
        print("Step 3: Scoring phases with Claude API...")
        scored: list[dict] = []

        for trend_data in classified:
            slug = trend_data["slug"]
            # Find signal data for this trend
            signal_key = next(
                (k for k in merged if trend_data["name"].lower() in k or k in trend_data["name"].lower()),
                None
            )
            signals = merged.get(signal_key, {}) if signal_key else {}

            print(f"  Scoring: {trend_data['name']}")
            try:
                phase_result = await score_phase(
                    trend_name=trend_data["name"],
                    category=trend_data["category"],
                    description=trend_data["description"],
                    signal_data=signals,
                )
                trend_data.update(phase_result)
                scored.append(trend_data)
                print(f"    ✓ {phase_result['phase']} (score={phase_result['phase_score']:.2f}, momentum={phase_result['momentum_score']:.2f})")
            except Exception as e:
                print(f"    ! Error: {e}")
                continue

        print(f"  Scored {len(scored)} trends\n")

        if dry_run:
            print("Dry run — not writing to database.")
            print(json.dumps(scored, indent=2))
            return

        # ── Step 5: Detect lineage ───────────────────────────────────────
        print("Step 4: Detecting lineage...")
        historical = [
            {"slug": t.slug, "name": t.name, "category": t.category.value,
             "description": t.description, "tags": t.tags, "first_seen_date": t.first_seen_date}
            for t in existing_trends
        ]

        for trend_data in scored:
            try:
                lineage = await detect_lineage(trend_data, historical)
                if lineage.get("has_lineage") and lineage.get("confidence", 0) > 0.6:
                    parent_slug = lineage["parent_trend_slug"]
                    parent = existing_slugs.get(parent_slug)
                    if parent:
                        trend_data["parent_id"] = parent.id
                        trend_data["transformation_note"] = lineage["transformation_note"]
                        print(f"  ✓ {trend_data['name']} → parent: {parent.name}")
            except Exception as e:
                print(f"  ! Lineage error for {trend_data.get('name')}: {e}")
                continue

        # ── Step 6: Store ────────────────────────────────────────────────
        print("\nStep 5: Storing to database...")
        today = date.today().isoformat()
        snapshot_label = f"Issue {today}"

        # Build editorial note with Claude (quick pass)
        editorial_note = f"Pipeline snapshot — {len(scored)} trends analysed on {today}."

        snapshot_id = await queries.create_snapshot(db, today, snapshot_label, editorial_note)
        print(f"  Created snapshot: {snapshot_label} ({snapshot_id[:8]}...)")

        for t in scored:
            trend_id = str(uuid.uuid4())
            slug = t["slug"]

            # Upsert trend
            trend = Trend(
                id=existing_slugs[slug].id if slug in existing_slugs else trend_id,
                name=t["name"],
                slug=slug,
                category=t["category"],
                description=t["description"],
                parent_id=t.get("parent_id"),
                transformation_note=t.get("transformation_note"),
                first_seen_date=today,
                tags=t.get("tags", []),
            )
            await queries.upsert_trend(db, trend)

            # Insert snapshot
            phase_map = {
                "INNOVATORS": Phase.INNOVATORS,
                "EARLY_ADOPTERS": Phase.EARLY_ADOPTERS,
                "EARLY_MAJORITY": Phase.EARLY_MAJORITY,
                "LATE_MAJORITY": Phase.LATE_MAJORITY,
                "LAGGARDS": Phase.LAGGARDS,
            }
            phase = phase_map.get(t.get("phase", "EARLY_MAJORITY"), Phase.EARLY_MAJORITY)

            ts = TrendSnapshot(
                id=str(uuid.uuid4()),
                trend_id=trend.id,
                snapshot_date=today,
                phase=phase,
                phase_score=t.get("phase_score", 0.5),
                momentum_score=t.get("momentum_score", 0.0),
                adoption_index=t.get("adoption_index", 0.0),
                signal_volume=sum(
                    s.get("mention_count", 0)
                    for s in [merged.get(slug.lower(), {})]
                ),
                is_bubble=t.get("is_bubble", False),
                bubble_confidence=t.get("bubble_confidence", 0.0),
                sources=["google", "rss", "reddit"],
            )
            await queries.insert_trend_snapshot(db, ts, snapshot_id)
            print(f"  ✓ Stored: {trend.name}")

        await db.commit()
        print(f"\n✓ Pipeline complete. Snapshot: {snapshot_label}")

    finally:
        await db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fashion Loop pipeline")
    parser.add_argument("--dry-run", action="store_true", help="Run without writing to database")
    parser.add_argument("--sources", default="google,rss,reddit", help="Comma-separated sources")
    args = parser.parse_args()

    asyncio.run(run_pipeline(
        dry_run=args.dry_run,
        sources=args.sources.split(","),
    ))
