"""Search functionality."""

from transcript_agent.core.db import get_collection_names, get_db
from transcript_agent.models.filters import SearchFilters
from transcript_agent.models.response import SearchResult


def _build_security_filter(filters: SearchFilters) -> dict:
    """Build MongoDB filter for securities collection."""
    query = {}

    if filters.ric:
        query["RIC"] = filters.ric
    if filters.isin:
        query["ISIN"] = filters.isin
    if filters.bbgticker:
        query["bbgticker"] = filters.bbgticker
    if filters.country:
        query["Country"] = filters.country
    if filters.gics_sector:
        query["GICS_SECTOR"] = filters.gics_sector
    if filters.gics_industry_group:
        query["GICS_INDUSTRY_GROUP"] = filters.gics_industry_group
    if filters.gics_industry:
        query["GICS_INDUSTRY"] = filters.gics_industry
    if filters.gics_sub_industry:
        query["GICS_SUB_INDUSTRY"] = filters.gics_sub_industry
    if filters.naics_large:
        query["NAICS_CODE_LARGE"] = filters.naics_large
    if filters.naics_mid:
        query["NAICS_CODE_MID"] = filters.naics_mid
    if filters.naics_code:
        query["ID_NAICS_CODE"] = filters.naics_code

    return query


def _build_headline_filter(filters: SearchFilters) -> dict:
    """Build MongoDB filter for headlines collection."""
    query = {}

    if filters.start_date or filters.end_date:
        date_filter = {}
        if filters.start_date:
            date_filter["$gte"] = filters.start_date
        if filters.end_date:
            date_filter["$lte"] = filters.end_date
        query["Duration.EndDateTime"] = date_filter

    return query


def _get_filtered_event_ids(filters: SearchFilters | None) -> list[str] | None:
    """Get event IDs filtered by securities and headlines criteria."""
    if not filters:
        return None

    db = get_db()
    collections = get_collection_names()
    event_ids = None

    # Filter by direct event_ids
    if filters.event_ids:
        event_ids = set(filters.event_ids)

    # Filter by securities criteria
    security_filter = _build_security_filter(filters)
    if security_filter:
        securities = db[collections["securities"]]
        sec_ids = set(doc["_id"] for doc in securities.find(security_filter, {"_id": 1}))
        event_ids = sec_ids if event_ids is None else event_ids & sec_ids

    # Filter by headlines criteria (date range)
    headline_filter = _build_headline_filter(filters)
    if headline_filter:
        headlines = db[collections["headlines"]]
        head_ids = set(doc["_id"] for doc in headlines.find(headline_filter, {"_id": 1}))
        event_ids = head_ids if event_ids is None else event_ids & head_ids

    return list(event_ids) if event_ids is not None else None


def search_transcripts(
    query: str | None = None,
    filters: SearchFilters | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[SearchResult]:
    """Search transcripts by keyword with optional filters.

    Args:
        query: Search keywords (supports MongoDB text search syntax)
        filters: Optional filters for securities and date range
        limit: Maximum number of results
        offset: Number of results to skip

    Returns:
        List of search results with metadata
    """
    db = get_db()
    collections = get_collection_names()
    transcripts = db[collections["transcripts"]]

    # Get filtered event IDs
    event_ids = _get_filtered_event_ids(filters)

    # Build aggregation pipeline
    pipeline = []

    # Match stage
    match_stage: dict = {}
    if query:
        match_stage["$text"] = {"$search": query}
    if event_ids is not None:
        match_stage["_id"] = {"$in": event_ids}

    if match_stage:
        pipeline.append({"$match": match_stage})

    # Add text score if query provided
    if query:
        pipeline.append({"$addFields": {"score": {"$meta": "textScore"}}})
        pipeline.append({"$sort": {"score": -1}})
    else:
        pipeline.append({"$sort": {"_id": -1}})

    # Pagination
    pipeline.append({"$skip": offset})
    pipeline.append({"$limit": limit})

    # Join headlines
    pipeline.append(
        {
            "$lookup": {
                "from": collections["headlines"],
                "localField": "_id",
                "foreignField": "_id",
                "as": "headline",
            }
        }
    )

    # Join securities
    pipeline.append(
        {
            "$lookup": {
                "from": collections["securities"],
                "localField": "_id",
                "foreignField": "_id",
                "as": "security",
            }
        }
    )

    # Project only needed fields
    pipeline.append(
        {
            "$project": {
                "_id": 1,
                "score": 1,
                "headline": {"$arrayElemAt": ["$headline", 0]},
                "security": {"$arrayElemAt": ["$security", 0]},
            }
        }
    )

    results = list(transcripts.aggregate(pipeline))
    return [SearchResult.from_doc(doc) for doc in results]


def count_transcripts(
    query: str | None = None,
    filters: SearchFilters | None = None,
) -> int:
    """Count transcripts matching the search criteria."""
    db = get_db()
    collections = get_collection_names()
    transcripts = db[collections["transcripts"]]

    event_ids = _get_filtered_event_ids(filters)

    match_stage: dict = {}
    if query:
        match_stage["$text"] = {"$search": query}
    if event_ids is not None:
        match_stage["_id"] = {"$in": event_ids}

    if match_stage:
        return transcripts.count_documents(match_stage)
    return transcripts.count_documents({})
