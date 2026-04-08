from fastapi import APIRouter, HTTPException
from ..db.database import get_db
from ..db import queries
from ..models.trend import SpiralGraph

router = APIRouter(prefix="/spiral", tags=["spiral"])


@router.get("", response_model=SpiralGraph)
async def get_spiral():
    db = await get_db()
    try:
        return await queries.get_spiral_graph(db)
    finally:
        await db.close()


@router.get("/{slug}", response_model=dict)
async def get_trend_lineage(slug: str):
    db = await get_db()
    try:
        trend = await queries.get_trend_by_slug(db, slug)
        if not trend:
            raise HTTPException(status_code=404, detail=f"Trend '{slug}' not found")

        graph = await queries.get_spiral_graph(db)

        # Collect ancestors
        ancestors = []
        current_id = trend.parent_id
        while current_id:
            ancestor = next((n for n in graph.nodes if n.id == current_id), None)
            if not ancestor:
                break
            ancestors.insert(0, ancestor)
            current_id = ancestor.parent_id

        # Collect descendants (direct children only for now)
        descendants = [n for n in graph.nodes if n.parent_id == trend.id]

        return {
            "trend": trend.model_dump(),
            "ancestors": [a.model_dump() for a in ancestors],
            "descendants": [d.model_dump() for d in descendants],
        }
    finally:
        await db.close()
