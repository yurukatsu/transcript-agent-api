"""Search API routes."""

from fastapi import APIRouter, Query

from transcript_agent.core.search import count_transcripts, search_transcripts
from transcript_agent.models.filters import SearchFilters
from transcript_agent.models.response import SearchResult

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=list[SearchResult])
def search(
    query: str | None = Query(None, description="Search keywords"),
    # Security identifiers
    ric: str | None = Query(None, description="Reuters Instrument Code"),
    isin: str | None = Query(None, description="ISIN code"),
    bbgticker: str | None = Query(None, description="Bloomberg ticker"),
    # Geography
    country: str | None = Query(None, description="Country code"),
    # GICS
    gics_sector: str | None = Query(None, description="GICS sector code"),
    gics_industry_group: str | None = Query(None, description="GICS industry group code"),
    gics_industry: str | None = Query(None, description="GICS industry code"),
    gics_sub_industry: str | None = Query(None, description="GICS sub-industry code"),
    # NAICS
    naics_large: str | None = Query(None, description="NAICS large category code"),
    naics_mid: str | None = Query(None, description="NAICS mid category code"),
    naics_code: str | None = Query(None, description="NAICS detailed code"),
    # Date range
    start_date: str | None = Query(None, description="Start date (ISO format)"),
    end_date: str | None = Query(None, description="End date (ISO format)"),
    # Pagination
    limit: int = Query(20, ge=1, le=100, description="Maximum results"),
    offset: int = Query(0, ge=0, description="Results to skip"),
) -> list[SearchResult]:
    """Search transcripts by keyword with optional filters."""
    filters = SearchFilters(
        ric=ric,
        isin=isin,
        bbgticker=bbgticker,
        country=country,
        gics_sector=gics_sector,
        gics_industry_group=gics_industry_group,
        gics_industry=gics_industry,
        gics_sub_industry=gics_sub_industry,
        naics_large=naics_large,
        naics_mid=naics_mid,
        naics_code=naics_code,
        start_date=start_date,
        end_date=end_date,
    )
    return search_transcripts(query, filters, limit, offset)


@router.get("/count")
def count(
    query: str | None = Query(None, description="Search keywords"),
    # Security identifiers
    ric: str | None = Query(None, description="Reuters Instrument Code"),
    isin: str | None = Query(None, description="ISIN code"),
    bbgticker: str | None = Query(None, description="Bloomberg ticker"),
    # Geography
    country: str | None = Query(None, description="Country code"),
    # GICS
    gics_sector: str | None = Query(None, description="GICS sector code"),
    gics_industry_group: str | None = Query(None, description="GICS industry group code"),
    gics_industry: str | None = Query(None, description="GICS industry code"),
    gics_sub_industry: str | None = Query(None, description="GICS sub-industry code"),
    # NAICS
    naics_large: str | None = Query(None, description="NAICS large category code"),
    naics_mid: str | None = Query(None, description="NAICS mid category code"),
    naics_code: str | None = Query(None, description="NAICS detailed code"),
    # Date range
    start_date: str | None = Query(None, description="Start date (ISO format)"),
    end_date: str | None = Query(None, description="End date (ISO format)"),
) -> dict:
    """Count transcripts matching the search criteria."""
    filters = SearchFilters(
        ric=ric,
        isin=isin,
        bbgticker=bbgticker,
        country=country,
        gics_sector=gics_sector,
        gics_industry_group=gics_industry_group,
        gics_industry=gics_industry,
        gics_sub_industry=gics_sub_industry,
        naics_large=naics_large,
        naics_mid=naics_mid,
        naics_code=naics_code,
        start_date=start_date,
        end_date=end_date,
    )
    return {"count": count_transcripts(query, filters)}
