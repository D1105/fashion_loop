from fastapi import APIRouter, HTTPException, Header
from ..config import settings
from ..models.trend import PipelineRun

router = APIRouter(prefix="/admin", tags=["admin"])


def _check_auth(authorization: str | None):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing authorization")
    token = authorization.removeprefix("Bearer ").strip()
    if token != settings.admin_token:
        raise HTTPException(status_code=403, detail="Invalid token")


@router.post("/pipeline/run")
async def trigger_pipeline(
    body: dict,
    authorization: str | None = Header(None),
):
    _check_auth(authorization)
    # Pipeline execution is done via the standalone script.
    # This endpoint just returns instructions on how to trigger it.
    return {
        "message": "Use the standalone pipeline script: python backend/pipeline/run_pipeline.py",
        "body_received": body,
    }
