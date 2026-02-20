"""Transcript retrieval functionality."""

from transcript_agent.core.db import get_collection_names, get_db
from transcript_agent.models.response import TranscriptDetail


def get_transcript(event_id: str) -> TranscriptDetail | None:
    """Get full transcript by event ID.

    Args:
        event_id: Event ID

    Returns:
        TranscriptDetail if found, None otherwise
    """
    db = get_db()
    collections = get_collection_names()

    # Get transcript
    transcript_doc = db[collections["transcripts"]].find_one({"_id": event_id})
    if not transcript_doc:
        return None

    # Get headline
    headline_doc = db[collections["headlines"]].find_one({"_id": event_id})

    # Get security
    security_doc = db[collections["securities"]].find_one({"_id": event_id})

    return TranscriptDetail.from_docs(transcript_doc, headline_doc, security_doc)


def get_company_events(
    ric: str | None = None,
    isin: str | None = None,
    bbgticker: str | None = None,
    limit: int = 50,
) -> list[dict]:
    """Get all events for a company.

    Args:
        ric: Reuters Instrument Code
        isin: ISIN code
        bbgticker: Bloomberg ticker
        limit: Maximum number of results

    Returns:
        List of event metadata
    """
    db = get_db()
    collections = get_collection_names()

    # Find matching securities
    sec_filter = {}
    if ric:
        sec_filter["RIC"] = ric
    elif isin:
        sec_filter["ISIN"] = isin
    elif bbgticker:
        sec_filter["bbgticker"] = bbgticker
    else:
        return []

    securities = db[collections["securities"]]
    event_ids = [doc["_id"] for doc in securities.find(sec_filter, {"_id": 1})]

    if not event_ids:
        return []

    # Get headlines for these events
    headlines = db[collections["headlines"]]
    results = list(
        headlines.find(
            {"_id": {"$in": event_ids}},
            {"_id": 1, "Name": 1, "EventType": 1, "Duration.EndDateTime": 1, "Organization.Name": 1},
        )
        .sort("Duration.EndDateTime", -1)
        .limit(limit)
    )

    return [
        {
            "event_id": str(doc["_id"]),
            "event_name": doc.get("Name", ""),
            "event_type": doc.get("EventType", ""),
            "event_date": doc.get("Duration", {}).get("EndDateTime", ""),
            "company_name": doc.get("Organization", {}).get("Name", ""),
        }
        for doc in results
    ]
