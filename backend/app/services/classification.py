"""
Claude API integration for trend classification, phase scoring, and lineage detection.
"""
import json
import asyncio
import re
from pathlib import Path
from anthropic import AsyncAnthropic
from ..config import settings

PROMPTS_DIR = Path(__file__).resolve().parent.parent.parent / "pipeline" / "prompts"
_client: AsyncAnthropic | None = None

# Max concurrent Claude API calls
SEMAPHORE = asyncio.Semaphore(5)


def get_client() -> AsyncAnthropic:
    global _client
    if _client is None:
        _client = AsyncAnthropic(api_key=settings.anthropic_api_key)
    return _client


def load_prompt(name: str) -> str:
    return (PROMPTS_DIR / name).read_text(encoding="utf-8")


def extract_json(text: str) -> dict:
    """Extract JSON object from model response, handling markdown fences."""
    # Strip markdown code fences if present
    cleaned = re.sub(r"```(?:json)?\s*", "", text).strip()
    cleaned = cleaned.rstrip("`").strip()
    # Find first { and last }
    start = cleaned.find("{")
    end = cleaned.rfind("}") + 1
    if start == -1 or end == 0:
        raise ValueError(f"No JSON found in response: {text[:200]}")
    return json.loads(cleaned[start:end])


async def classify_trend(
    term: str,
    signal_sources: dict,
    existing_trend_names: list[str],
) -> dict:
    """
    Given a raw signal cluster, classify whether it's a fashion trend and produce metadata.
    Returns the parsed JSON response from Claude.
    """
    prompt = load_prompt("classify_trend.txt").format(
        term=term,
        signal_sources=json.dumps(signal_sources, indent=2, ensure_ascii=False),
        existing_trend_names=json.dumps(existing_trend_names, ensure_ascii=False),
    )

    async with SEMAPHORE:
        response = await get_client().messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )

    return extract_json(response.content[0].text)


async def score_phase(
    trend_name: str,
    category: str,
    description: str,
    signal_data: dict,
) -> dict:
    """
    Assign Rogers diffusion phase and scores to a trend.
    Returns: {phase, phase_score, momentum_score, adoption_index, is_bubble, bubble_confidence, reasoning}
    """
    prompt = load_prompt("score_phase.txt").format(
        trend_name=trend_name,
        category=category,
        description=description,
        signal_data=json.dumps(signal_data, indent=2, ensure_ascii=False),
    )

    async with SEMAPHORE:
        response = await get_client().messages.create(
            model="claude-sonnet-4-5",
            max_tokens=512,
            messages=[{"role": "user", "content": prompt}],
        )

    return extract_json(response.content[0].text)


async def detect_lineage(
    new_trend: dict,
    historical_trends: list[dict],
) -> dict:
    """
    Detect if a new trend is a transformed recurrence of a historical trend.
    Returns: {has_lineage, parent_trend_slug, transformation_note, confidence}
    """
    if not historical_trends:
        return {"has_lineage": False, "parent_trend_slug": None, "transformation_note": None, "confidence": 0.0}

    prompt = load_prompt("detect_lineage.txt").format(
        new_trend_name=new_trend["name"],
        new_trend_category=new_trend["category"],
        new_trend_description=new_trend["description"],
        new_trend_tags=", ".join(new_trend.get("tags", [])),
        first_seen_date=new_trend.get("first_seen_date", "unknown"),
        historical_trends_json=json.dumps(
            [
                {
                    "slug": t["slug"],
                    "name": t["name"],
                    "category": t["category"],
                    "description": t["description"],
                    "tags": t.get("tags", []),
                    "first_seen_date": t.get("first_seen_date"),
                }
                for t in historical_trends
            ],
            indent=2,
            ensure_ascii=False,
        ),
    )

    async with SEMAPHORE:
        response = await get_client().messages.create(
            model="claude-sonnet-4-5",
            max_tokens=512,
            messages=[{"role": "user", "content": prompt}],
        )

    return extract_json(response.content[0].text)
