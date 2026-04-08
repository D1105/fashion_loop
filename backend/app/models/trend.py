from __future__ import annotations
from enum import Enum
from typing import Any
from pydantic import BaseModel
import uuid
from datetime import date


class Category(str, Enum):
    CLOTHING = "CLOTHING"
    ACCESSORY = "ACCESSORY"
    JEWELRY = "JEWELRY"
    GENERAL = "GENERAL"


class Phase(str, Enum):
    INNOVATORS = "INNOVATORS"
    EARLY_ADOPTERS = "EARLY_ADOPTERS"
    EARLY_MAJORITY = "EARLY_MAJORITY"
    LATE_MAJORITY = "LATE_MAJORITY"
    LAGGARDS = "LAGGARDS"


class Trend(BaseModel):
    id: str
    name: str
    slug: str
    category: Category
    description: str
    parent_id: str | None = None
    transformation_note: str | None = None
    first_seen_date: str  # ISO date string
    tags: list[str] = []


class TrendSnapshot(BaseModel):
    id: str
    trend_id: str
    snapshot_date: str  # ISO date string
    phase: Phase
    phase_score: float  # 0.0–1.0 — x-position on bell curve
    momentum_score: float  # signed: positive=rising, negative=declining
    adoption_index: float  # 0–100
    signal_volume: int
    is_bubble: bool = False
    bubble_confidence: float = 0.0
    sources: list[str] = []
    raw_signals: dict[str, Any] = {}
    # Joined from Trend for convenience
    trend_name: str | None = None
    trend_slug: str | None = None
    trend_category: Category | None = None
    trend_description: str | None = None
    trend_tags: list[str] = []
    trend_parent_id: str | None = None


class Snapshot(BaseModel):
    id: str
    snapshot_date: str  # ISO date string
    label: str  # e.g. "Spring 2025 No. 3"
    editorial_note: str
    trends: list[TrendSnapshot] = []


class SnapshotMeta(BaseModel):
    id: str
    snapshot_date: str
    label: str
    trend_count: int


class LineageEdge(BaseModel):
    parent_slug: str
    child_slug: str
    transformation_note: str | None = None


class SpiralGraph(BaseModel):
    nodes: list[Trend]
    edges: list[LineageEdge]


class PipelineRun(BaseModel):
    id: str
    run_date: str
    sources_collected: list[str] = []
    trends_processed: int = 0
    trends_classified: int = 0
    errors: list[str] = []
    snapshot_id: str | None = None
    status: str = "running"  # running | completed | failed
