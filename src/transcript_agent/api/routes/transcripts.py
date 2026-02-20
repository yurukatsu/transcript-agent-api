"""Transcript API routes."""

from fastapi import APIRouter, HTTPException, Query

from transcript_agent.core.transcript import get_company_events, get_transcript
from transcript_agent.models.response import TranscriptDetail

router = APIRouter(prefix="/transcripts", tags=["transcripts"])


@router.get("/{event_id}", response_model=TranscriptDetail)
def get_transcript_by_id(event_id: str) -> TranscriptDetail:
    """Get full transcript by event ID."""
    result = get_transcript(event_id)
    if not result:
        raise HTTPException(status_code=404, detail=f"Transcript not found: {event_id}")
    return result


@router.get("/company/events")
def get_events_by_company(
    ric: str | None = Query(None, description="Reuters Instrument Code"),
    isin: str | None = Query(None, description="ISIN code"),
    bbgticker: str | None = Query(None, description="Bloomberg ticker"),
    limit: int = Query(50, ge=1, le=200, description="Maximum results"),
) -> list[dict]:
    """Get all events for a company."""
    if not any([ric, isin, bbgticker]):
        raise HTTPException(
            status_code=400, detail="At least one of ric, isin, or bbgticker is required"
        )
    return get_company_events(ric=ric, isin=isin, bbgticker=bbgticker, limit=limit)
