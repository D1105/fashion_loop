import json
import uuid
from datetime import date
from typing import Any
import aiosqlite
from ..models.trend import (
    Trend, TrendSnapshot, Snapshot, SnapshotMeta,
    Category, Phase, LineageEdge, SpiralGraph
)


def _parse_tags(raw: str) -> list[str]:
    try:
        return json.loads(raw)
    except Exception:
        return []


def _row_to_trend(row: aiosqlite.Row) -> Trend:
    return Trend(
        id=row["id"],
        name=row["name"],
        slug=row["slug"],
        category=Category(row["category"]),
        description=row["description"],
        parent_id=row["parent_id"],
        transformation_note=row["transformation_note"],
        first_seen_date=row["first_seen_date"],
        tags=_parse_tags(row["tags"]),
    )


def _row_to_trend_snapshot(row: aiosqlite.Row) -> TrendSnapshot:
    return TrendSnapshot(
        id=row["id"],
        trend_id=row["trend_id"],
        snapshot_date=row["snapshot_date"],
        phase=Phase(row["phase"]),
        phase_score=row["phase_score"],
        momentum_score=row["momentum_score"],
        adoption_index=row["adoption_index"],
        signal_volume=row["signal_volume"],
        is_bubble=bool(row["is_bubble"]),
        bubble_confidence=row["bubble_confidence"],
        sources=_parse_tags(row["sources"]),
        raw_signals=json.loads(row["raw_signals"]) if row["raw_signals"] else {},
        trend_name=row["trend_name"] if "trend_name" in row.keys() else None,
        trend_slug=row["trend_slug"] if "trend_slug" in row.keys() else None,
        trend_category=Category(row["trend_category"]) if "trend_category" in row.keys() and row["trend_category"] else None,
        trend_description=row["trend_description"] if "trend_description" in row.keys() else None,
        trend_tags=_parse_tags(row["trend_tags"]) if "trend_tags" in row.keys() and row["trend_tags"] else [],
        trend_parent_id=row["trend_parent_id"] if "trend_parent_id" in row.keys() else None,
    )


# ---- Trends ----

async def get_all_trends(db: aiosqlite.Connection, category: str | None = None) -> list[Trend]:
    if category:
        cursor = await db.execute("SELECT * FROM trends WHERE category = ? ORDER BY name", (category,))
    else:
        cursor = await db.execute("SELECT * FROM trends ORDER BY name")
    rows = await cursor.fetchall()
    return [_row_to_trend(r) for r in rows]


async def get_trend_by_slug(db: aiosqlite.Connection, slug: str) -> Trend | None:
    cursor = await db.execute("SELECT * FROM trends WHERE slug = ?", (slug,))
    row = await cursor.fetchone()
    return _row_to_trend(row) if row else None


async def upsert_trend(db: aiosqlite.Connection, trend: Trend) -> None:
    await db.execute("""
        INSERT INTO trends (id, name, slug, category, description, parent_id, transformation_note, first_seen_date, tags)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(slug) DO UPDATE SET
            name=excluded.name,
            category=excluded.category,
            description=excluded.description,
            parent_id=excluded.parent_id,
            transformation_note=excluded.transformation_note,
            tags=excluded.tags
    """, (
        trend.id, trend.name, trend.slug, trend.category.value,
        trend.description, trend.parent_id, trend.transformation_note,
        trend.first_seen_date, json.dumps(trend.tags)
    ))


# ---- Snapshots ----

async def get_latest_snapshot(db: aiosqlite.Connection) -> Snapshot | None:
    cursor = await db.execute("SELECT * FROM snapshots ORDER BY snapshot_date DESC LIMIT 1")
    row = await cursor.fetchone()
    if not row:
        return None
    snapshot = Snapshot(
        id=row["id"],
        snapshot_date=row["snapshot_date"],
        label=row["label"],
        editorial_note=row["editorial_note"],
    )
    snapshot.trends = await get_trend_snapshots_for_snapshot(db, snapshot.id)
    return snapshot


async def get_snapshot_by_date(db: aiosqlite.Connection, snapshot_date: str) -> Snapshot | None:
    cursor = await db.execute("SELECT * FROM snapshots WHERE snapshot_date = ?", (snapshot_date,))
    row = await cursor.fetchone()
    if not row:
        return None
    snapshot = Snapshot(
        id=row["id"],
        snapshot_date=row["snapshot_date"],
        label=row["label"],
        editorial_note=row["editorial_note"],
    )
    snapshot.trends = await get_trend_snapshots_for_snapshot(db, snapshot.id)
    return snapshot


async def list_snapshots(db: aiosqlite.Connection) -> list[SnapshotMeta]:
    cursor = await db.execute("""
        SELECT s.id, s.snapshot_date, s.label, COUNT(ts.id) as trend_count
        FROM snapshots s
        LEFT JOIN trend_snapshots ts ON ts.snapshot_id = s.id
        GROUP BY s.id
        ORDER BY s.snapshot_date DESC
    """)
    rows = await cursor.fetchall()
    return [
        SnapshotMeta(id=r["id"], snapshot_date=r["snapshot_date"], label=r["label"], trend_count=r["trend_count"])
        for r in rows
    ]


async def create_snapshot(db: aiosqlite.Connection, snapshot_date: str, label: str, editorial_note: str) -> str:
    sid = str(uuid.uuid4())
    await db.execute(
        "INSERT INTO snapshots (id, snapshot_date, label, editorial_note) VALUES (?, ?, ?, ?)",
        (sid, snapshot_date, label, editorial_note)
    )
    return sid


async def get_trend_snapshots_for_snapshot(db: aiosqlite.Connection, snapshot_id: str) -> list[TrendSnapshot]:
    cursor = await db.execute("""
        SELECT ts.*,
               t.name as trend_name, t.slug as trend_slug,
               t.category as trend_category, t.description as trend_description,
               t.tags as trend_tags, t.parent_id as trend_parent_id
        FROM trend_snapshots ts
        JOIN trends t ON t.id = ts.trend_id
        WHERE ts.snapshot_id = ?
        ORDER BY ts.phase_score
    """, (snapshot_id,))
    rows = await cursor.fetchall()
    return [_row_to_trend_snapshot(r) for r in rows]


async def insert_trend_snapshot(db: aiosqlite.Connection, ts: TrendSnapshot, snapshot_id: str) -> None:
    await db.execute("""
        INSERT INTO trend_snapshots
            (id, trend_id, snapshot_id, snapshot_date, phase, phase_score, momentum_score,
             adoption_index, signal_volume, is_bubble, bubble_confidence, sources, raw_signals)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        ts.id, ts.trend_id, snapshot_id, ts.snapshot_date,
        ts.phase.value, ts.phase_score, ts.momentum_score,
        ts.adoption_index, ts.signal_volume,
        int(ts.is_bubble), ts.bubble_confidence,
        json.dumps(ts.sources), json.dumps(ts.raw_signals)
    ))


# ---- Spiral ----

async def get_spiral_graph(db: aiosqlite.Connection) -> SpiralGraph:
    cursor = await db.execute("SELECT * FROM trends ORDER BY first_seen_date")
    rows = await cursor.fetchall()
    trends = [_row_to_trend(r) for r in rows]

    edges = []
    for t in trends:
        if t.parent_id:
            parent = next((x for x in trends if x.id == t.parent_id), None)
            if parent:
                edges.append(LineageEdge(
                    parent_slug=parent.slug,
                    child_slug=t.slug,
                    transformation_note=t.transformation_note,
                ))
    return SpiralGraph(nodes=trends, edges=edges)


async def get_trend_history(db: aiosqlite.Connection, trend_id: str) -> list[TrendSnapshot]:
    cursor = await db.execute("""
        SELECT ts.*, t.name as trend_name, t.slug as trend_slug,
               t.category as trend_category, t.description as trend_description,
               t.tags as trend_tags, t.parent_id as trend_parent_id
        FROM trend_snapshots ts
        JOIN trends t ON t.id = ts.trend_id
        WHERE ts.trend_id = ?
        ORDER BY ts.snapshot_date DESC
    """, (trend_id,))
    rows = await cursor.fetchall()
    return [_row_to_trend_snapshot(r) for r in rows]
