import aiosqlite
import json
from pathlib import Path
from ..config import settings

DB_PATH = settings.db_path


async def get_db() -> aiosqlite.Connection:
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    return db


CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS trends (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    parent_id TEXT REFERENCES trends(id),
    transformation_note TEXT,
    first_seen_date TEXT NOT NULL,
    tags TEXT NOT NULL DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS snapshots (
    id TEXT PRIMARY KEY,
    snapshot_date TEXT NOT NULL UNIQUE,
    label TEXT NOT NULL,
    editorial_note TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS trend_snapshots (
    id TEXT PRIMARY KEY,
    trend_id TEXT NOT NULL REFERENCES trends(id),
    snapshot_id TEXT NOT NULL REFERENCES snapshots(id),
    snapshot_date TEXT NOT NULL,
    phase TEXT NOT NULL,
    phase_score REAL NOT NULL,
    momentum_score REAL NOT NULL DEFAULT 0.0,
    adoption_index REAL NOT NULL DEFAULT 0.0,
    signal_volume INTEGER NOT NULL DEFAULT 0,
    is_bubble INTEGER NOT NULL DEFAULT 0,
    bubble_confidence REAL NOT NULL DEFAULT 0.0,
    sources TEXT NOT NULL DEFAULT '[]',
    raw_signals TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS pipeline_runs (
    id TEXT PRIMARY KEY,
    run_date TEXT NOT NULL,
    sources_collected TEXT NOT NULL DEFAULT '[]',
    trends_processed INTEGER NOT NULL DEFAULT 0,
    trends_classified INTEGER NOT NULL DEFAULT 0,
    errors TEXT NOT NULL DEFAULT '[]',
    snapshot_id TEXT REFERENCES snapshots(id),
    status TEXT NOT NULL DEFAULT 'running'
);

CREATE INDEX IF NOT EXISTS idx_trend_snapshots_snapshot_id ON trend_snapshots(snapshot_id);
CREATE INDEX IF NOT EXISTS idx_trend_snapshots_trend_id ON trend_snapshots(trend_id);
CREATE INDEX IF NOT EXISTS idx_snapshots_date ON snapshots(snapshot_date DESC);
"""


async def init_db():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript(CREATE_TABLES_SQL)
        await db.commit()
