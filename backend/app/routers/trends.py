from fastapi import APIRouter, HTTPException, Query
from ..db.database import get_db
from ..db import queries
from ..models.trend import Trend, TrendSnapshot

router = APIRouter(prefix="/trends", tags=["trends"])


@router.get("", response_model=list[Trend])
async def list_trends(category: str | None = Query(None)):
    db = await get_db()
    try:
        return await queries.get_all_trends(db, category=category)
    finally:
        await db.close()


@router.get("/{slug}", response_model=dict)
async def get_trend(slug: str):
    db = await get_db()
    try:
        trend = await queries.get_trend_by_slug(db, slug)
        if not trend:
            raise HTTPException(status_code=404, detail=f"Trend '{slug}' not found")
        history = await queries.get_trend_history(db, trend.id)
        return {"trend": trend.model_dump(), "history": [h.model_dump() for h in history]}
    finally:
        await db.close()
