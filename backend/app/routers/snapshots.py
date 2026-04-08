from fastapi import APIRouter, HTTPException
from ..db.database import get_db
from ..db import queries
from ..models.trend import Snapshot, SnapshotMeta

router = APIRouter(prefix="/snapshots", tags=["snapshots"])


@router.get("", response_model=list[SnapshotMeta])
async def list_snapshots():
    db = await get_db()
    try:
        return await queries.list_snapshots(db)
    finally:
        await db.close()


@router.get("/latest", response_model=Snapshot)
async def get_latest():
    db = await get_db()
    try:
        snapshot = await queries.get_latest_snapshot(db)
        if not snapshot:
            raise HTTPException(status_code=404, detail="No snapshots found")
        return snapshot
    finally:
        await db.close()


@router.get("/{snapshot_date}", response_model=Snapshot)
async def get_by_date(snapshot_date: str):
    db = await get_db()
    try:
        snapshot = await queries.get_snapshot_by_date(db, snapshot_date)
        if not snapshot:
            raise HTTPException(status_code=404, detail=f"Snapshot for {snapshot_date} not found")
        return snapshot
    finally:
        await db.close()
