"""
Seed the database with 20 curated fashion trends, manually classified.
Run from the repo root: python scripts/seed_db.py
"""
import asyncio
import json
import sys
import uuid
from pathlib import Path
from datetime import date

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.app.db.database import init_db, get_db
from backend.app.db.queries import upsert_trend, create_snapshot, insert_trend_snapshot
from backend.app.models.trend import (
    Trend, TrendSnapshot, Category, Phase
)

TRENDS = [
    # ── INNOVATORS (phase_score 0.04–0.14) ─────────────────────────────────
    {
        "name": "Demna Void Silhouette",
        "slug": "demna-void-silhouette",
        "category": Category.CLOTHING,
        "description": "Extreme volume meets negative space — oversized forms that obscure the body entirely, pioneered at Balenciaga and echoed by emerging Eastern European labels.",
        "tags": ["avant-garde", "silhouette", "eastern-european", "2020s"],
        "first_seen_date": "2023-09-01",
        "phase": Phase.INNOVATORS,
        "phase_score": 0.06,
        "momentum_score": 0.85,
        "adoption_index": 4.2,
        "is_bubble": False,
    },
    {
        "name": "Cobalt Armor Jewellery",
        "slug": "cobalt-armor-jewellery",
        "category": Category.JEWELRY,
        "description": "Structural, body-wrapping metal pieces in vivid cobalt-toned alloys — wearable sculpture at the intersection of brutalism and adornment.",
        "tags": ["structural", "brutalism", "statement", "2020s"],
        "first_seen_date": "2024-01-15",
        "phase": Phase.INNOVATORS,
        "phase_score": 0.09,
        "momentum_score": 0.72,
        "adoption_index": 3.1,
        "is_bubble": False,
    },
    # ── EARLY ADOPTERS (phase_score 0.18–0.32) ─────────────────────────────
    {
        "name": "Sheer Layering",
        "slug": "sheer-layering",
        "category": Category.CLOTHING,
        "description": "Multiple translucent fabrics worn in deliberate layers — organza over slip dresses, mesh over tailoring — creating depth and a sense of intimate exposure.",
        "tags": ["transparency", "layering", "feminine", "2020s"],
        "first_seen_date": "2023-02-01",
        "phase": Phase.EARLY_ADOPTERS,
        "phase_score": 0.21,
        "momentum_score": 0.65,
        "adoption_index": 18.4,
        "is_bubble": False,
    },
    {
        "name": "Artisanal Bag Craft",
        "slug": "artisanal-bag-craft",
        "category": Category.ACCESSORY,
        "description": "Hand-woven, crochet, and rattan bags from independent makers — a reaction against logo-dominated luxury, favouring visible human labour.",
        "tags": ["craft", "handmade", "slow-fashion", "accessories"],
        "first_seen_date": "2022-06-01",
        "phase": Phase.EARLY_ADOPTERS,
        "phase_score": 0.26,
        "momentum_score": 0.48,
        "adoption_index": 22.7,
        "is_bubble": False,
    },
    {
        "name": "Biopunk Textile",
        "slug": "biopunk-textile",
        "category": Category.CLOTHING,
        "description": "Garments grown from mycelium, kombucha leather, and lab-cultivated silk — biology as material, sustainability as aesthetic statement.",
        "tags": ["sustainability", "biotech", "experimental", "2020s"],
        "first_seen_date": "2023-05-01",
        "phase": Phase.EARLY_ADOPTERS,
        "phase_score": 0.30,
        "momentum_score": 0.55,
        "adoption_index": 14.9,
        "is_bubble": False,
    },
    # ── EARLY MAJORITY — RISING (phase_score 0.36–0.48) ────────────────────
    {
        "name": "Ballet Core",
        "slug": "ballet-core",
        "category": Category.CLOTHING,
        "description": "Wrap skirts, ribbon-tied flats, legwarmers, and soft pastel knitwear borrowing the vocabulary of classical dance for everyday dressing.",
        "tags": ["feminine", "dancewear", "pastel", "2020s-revival"],
        "first_seen_date": "2022-01-01",
        "phase": Phase.EARLY_MAJORITY,
        "phase_score": 0.38,
        "momentum_score": 0.42,
        "adoption_index": 46.2,
        "is_bubble": False,
    },
    {
        "name": "Polished Office Siren",
        "slug": "polished-office-siren",
        "category": Category.CLOTHING,
        "description": "Power dressing returned: sharp tailoring with deliberate seduction — thigh-high skirts under blazers, pointed mules, silk button-downs.",
        "tags": ["officewear", "tailoring", "2020s", "power-dressing"],
        "first_seen_date": "2023-01-01",
        "phase": Phase.EARLY_MAJORITY,
        "phase_score": 0.43,
        "momentum_score": 0.38,
        "adoption_index": 51.8,
        "is_bubble": False,
    },
    {
        "name": "Micro-Bag Resurgence",
        "slug": "micro-bag-resurgence",
        "category": Category.ACCESSORY,
        "description": "Bags too small to be functional reappear as pure status objects — the accessory as sculpture, carried on the wrist or pinched between fingers.",
        "tags": ["accessories", "luxury", "status", "2020s-revival"],
        "first_seen_date": "2023-06-01",
        "phase": Phase.EARLY_MAJORITY,
        "phase_score": 0.46,
        "momentum_score": 0.28,
        "adoption_index": 48.3,
        "is_bubble": True,
        "bubble_confidence": 0.71,
    },
    # ── PEAK (phase_score ~0.50) ────────────────────────────────────────────
    {
        "name": "Quiet Luxury",
        "slug": "quiet-luxury",
        "category": Category.GENERAL,
        "description": "Stealth wealth dressing — unbranded, impeccably cut, understated palettes. The uniform of the genuinely affluent, popularised by Succession and Loro Piana.",
        "tags": ["minimalism", "luxury", "logoless", "2020s"],
        "first_seen_date": "2022-01-01",
        "phase": Phase.EARLY_MAJORITY,
        "phase_score": 0.50,
        "momentum_score": 0.05,
        "adoption_index": 68.9,
        "is_bubble": False,
    },
    {
        "name": "Gorpcore",
        "slug": "gorpcore",
        "category": Category.CLOTHING,
        "description": "Outdoor performance gear worn as fashion — Arc'teryx shells, trail runners, hiking poles as accessories. Nature signalling as status.",
        "tags": ["outdoor", "technical-wear", "streetwear", "2010s-origin"],
        "first_seen_date": "2017-01-01",
        "phase": Phase.EARLY_MAJORITY,
        "phase_score": 0.52,
        "momentum_score": -0.08,
        "adoption_index": 72.1,
        "is_bubble": False,
    },
    # ── EARLY MAJORITY — DECLINING (phase_score 0.54–0.64) ─────────────────
    {
        "name": "Y2K Revival",
        "slug": "y2k-revival",
        "category": Category.CLOTHING,
        "description": "Low-rise jeans, butterfly clips, rhinestones, and velour tracksuits recycled from the early 2000s — nostalgia as aesthetic engine.",
        "tags": ["nostalgia", "2000s-revival", "youth", "2020s"],
        "first_seen_date": "2020-06-01",
        "phase": Phase.EARLY_MAJORITY,
        "phase_score": 0.58,
        "momentum_score": -0.32,
        "adoption_index": 64.5,
        "is_bubble": False,
    },
    {
        "name": "Chunky Chain Jewellery",
        "slug": "chunky-chain-jewellery",
        "category": Category.JEWELRY,
        "description": "Oversized gold and silver chain links worn as necklaces, bracelets, and belts — the democratisation of luxury hardware.",
        "tags": ["jewelry", "gold", "statement", "2010s-origin"],
        "first_seen_date": "2019-01-01",
        "phase": Phase.EARLY_MAJORITY,
        "phase_score": 0.62,
        "momentum_score": -0.41,
        "adoption_index": 61.2,
        "is_bubble": False,
    },
    # ── LATE MAJORITY (phase_score 0.68–0.82) ──────────────────────────────
    {
        "name": "Cottagecore",
        "slug": "cottagecore",
        "category": Category.GENERAL,
        "description": "Pastoral fantasy — prairie dresses, embroidery, linen, wildflowers. A pandemic-era longing for rural simplicity that reached mainstream retailers.",
        "tags": ["romantic", "pastoral", "pandemic-era", "mainstream"],
        "first_seen_date": "2020-01-01",
        "phase": Phase.LATE_MAJORITY,
        "phase_score": 0.70,
        "momentum_score": -0.55,
        "adoption_index": 55.8,
        "is_bubble": False,
    },
    {
        "name": "Athleisure 1.0",
        "slug": "athleisure-1",
        "category": Category.CLOTHING,
        "description": "Leggings and hoodies as everyday wear — the first wave of activewear leaving the gym. Now fully absorbed into the fashion mainstream.",
        "tags": ["activewear", "comfort", "casual", "2010s"],
        "first_seen_date": "2014-01-01",
        "phase": Phase.LATE_MAJORITY,
        "phase_score": 0.74,
        "momentum_score": -0.62,
        "adoption_index": 48.9,
        "is_bubble": False,
    },
    {
        "name": "Logomania",
        "slug": "logomania",
        "category": Category.ACCESSORY,
        "description": "All-over monogram prints and visible branding as status display — LV pattern, Gucci GG, Fendi FF. The explicit opposite of quiet luxury.",
        "tags": ["luxury", "logo", "status", "2010s"],
        "first_seen_date": "2017-01-01",
        "phase": Phase.LATE_MAJORITY,
        "phase_score": 0.78,
        "momentum_score": -0.70,
        "adoption_index": 43.1,
        "is_bubble": False,
    },
    {
        "name": "Statement Sneaker",
        "slug": "statement-sneaker",
        "category": Category.ACCESSORY,
        "description": "Chunky, maximalist sneakers as the centrepiece of an outfit — Balenciaga Triple S, Nike Air Max. Elevated streetwear now ubiquitous.",
        "tags": ["streetwear", "sneakers", "luxury", "2010s"],
        "first_seen_date": "2016-01-01",
        "phase": Phase.LATE_MAJORITY,
        "phase_score": 0.80,
        "momentum_score": -0.65,
        "adoption_index": 41.7,
        "is_bubble": False,
    },
    # ── LAGGARDS (phase_score 0.86–0.96) ───────────────────────────────────
    {
        "name": "Fast Fashion Maximalism",
        "slug": "fast-fashion-maximalism",
        "category": Category.GENERAL,
        "description": "High-quantity, trend-chasing wardrobes from ultra-fast retailers — Shein, Zara at volume. The cultural backlash is accelerating its decline.",
        "tags": ["maximalism", "fast-fashion", "overconsumption", "2010s"],
        "first_seen_date": "2015-01-01",
        "phase": Phase.LAGGARDS,
        "phase_score": 0.87,
        "momentum_score": -0.80,
        "adoption_index": 31.4,
        "is_bubble": False,
    },
    {
        "name": "Normcore",
        "slug": "normcore",
        "category": Category.GENERAL,
        "description": "Deliberate ordinariness — Gap jeans, white New Balance, beige anoraks. Anti-fashion as fashion statement, now fully absorbed and culturally exhausted.",
        "tags": ["minimalism", "anti-fashion", "2010s", "exhausted"],
        "first_seen_date": "2014-01-01",
        "phase": Phase.LAGGARDS,
        "phase_score": 0.91,
        "momentum_score": -0.85,
        "adoption_index": 22.3,
        "is_bubble": False,
        "parent_slug": "quiet-luxury",
        "transformation_note": "Quiet Luxury is Normcore's spiritual successor — same anti-logo ethos but inflected with genuine material quality rather than ironic cheapness.",
    },
    {
        "name": "Skinny Jean",
        "slug": "skinny-jean",
        "category": Category.CLOTHING,
        "description": "The defining silhouette of the 2000s–2010s — body-skimming denim from ankle to hip. Now culturally coded as dated; the subject of generational discourse.",
        "tags": ["denim", "2010s", "silhouette", "exhausted"],
        "first_seen_date": "2005-01-01",
        "phase": Phase.LAGGARDS,
        "phase_score": 0.94,
        "momentum_score": -0.90,
        "adoption_index": 18.6,
        "is_bubble": False,
    },
    {
        "name": "Boho Chic",
        "slug": "boho-chic",
        "category": Category.GENERAL,
        "description": "Fringe, macramé, peasant blouses, and layered necklaces — festival-ready bohemian style. A 1970s revival that has fully run its course.",
        "tags": ["bohemian", "70s-revival", "festival", "exhausted"],
        "first_seen_date": "2010-01-01",
        "phase": Phase.LAGGARDS,
        "phase_score": 0.96,
        "momentum_score": -0.88,
        "adoption_index": 14.2,
        "is_bubble": False,
    },
]

SNAPSHOT_DATE = "2025-03-15"
SNAPSHOT_LABEL = "Spring 2025 — Issue No. 1"
EDITORIAL_NOTE = (
    "The curve reveals a fashion moment suspended between excess and restraint. "
    "Quiet Luxury holds its peak — but the innovators have already moved on, toward "
    "structural void and biological material. Ballet Core and Office Siren carry the "
    "rising edge, while Y2K and Gorpcore begin their graceful descent. "
    "Watch the bubble: the Micro-Bag resurfaces on borrowed momentum."
)


async def seed():
    await init_db()
    db = await get_db()

    try:
        # Build slug → id map for parent resolution
        slug_to_id: dict[str, str] = {}
        trend_objects: list[tuple[dict, Trend]] = []

        for t in TRENDS:
            trend_id = str(uuid.uuid4())
            slug_to_id[t["slug"]] = trend_id
            trend = Trend(
                id=trend_id,
                name=t["name"],
                slug=t["slug"],
                category=t["category"],
                description=t["description"],
                first_seen_date=t["first_seen_date"],
                tags=t.get("tags", []),
            )
            trend_objects.append((t, trend))

        # Resolve parent_id after all slugs are assigned
        for t_data, trend in trend_objects:
            parent_slug = t_data.get("parent_slug")
            if parent_slug and parent_slug in slug_to_id:
                trend.parent_id = slug_to_id[parent_slug]
                trend.transformation_note = t_data.get("transformation_note")
            await upsert_trend(db, trend)

        # Create snapshot
        snapshot_id = await create_snapshot(db, SNAPSHOT_DATE, SNAPSHOT_LABEL, EDITORIAL_NOTE)

        # Create trend snapshots
        for t_data, trend in trend_objects:
            ts = TrendSnapshot(
                id=str(uuid.uuid4()),
                trend_id=trend.id,
                snapshot_date=SNAPSHOT_DATE,
                phase=t_data["phase"],
                phase_score=t_data["phase_score"],
                momentum_score=t_data["momentum_score"],
                adoption_index=t_data.get("adoption_index", 0.0),
                signal_volume=int(t_data.get("adoption_index", 0) * 100),
                is_bubble=t_data.get("is_bubble", False),
                bubble_confidence=t_data.get("bubble_confidence", 0.0),
                sources=["manual_seed"],
            )
            await insert_trend_snapshot(db, ts, snapshot_id)

        await db.commit()
        print(f"✓ Seeded {len(TRENDS)} trends into snapshot '{SNAPSHOT_LABEL}'")
    finally:
        await db.close()


if __name__ == "__main__":
    asyncio.run(seed())
