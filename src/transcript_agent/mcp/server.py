"""FastMCP Server for transcript search."""

from dotenv import load_dotenv
from fastmcp import FastMCP
from pydantic import Field

from transcript_agent.core.search import search_transcripts
from transcript_agent.core.transcript import get_company_events, get_transcript
from transcript_agent.models.filters import SearchFilters

# Load environment variables
load_dotenv()

mcp = FastMCP(
    "transcript-server",
    instructions="Search and retrieve earnings call transcripts from MongoDB",
)


@mcp.tool()
def search(
    query: str | None = Field(None, description="Search keywords (supports phrases with quotes)"),
    ric: str | None = Field(None, description="Reuters Instrument Code (e.g., 'CFG.N')"),
    isin: str | None = Field(None, description="ISIN code"),
    bbgticker: str | None = Field(None, description="Bloomberg ticker"),
    country: str | None = Field(None, description="Country code (e.g., 'US')"),
    gics_sector: str | None = Field(None, description="GICS sector code (e.g., '40' for Financials)"),
    gics_industry_group: str | None = Field(None, description="GICS industry group code"),
    gics_industry: str | None = Field(None, description="GICS industry code"),
    naics_large: str | None = Field(None, description="NAICS large category code"),
    naics_code: str | None = Field(None, description="NAICS detailed code"),
    start_date: str | None = Field(None, description="Start date (ISO format, e.g., '2024-01-01')"),
    end_date: str | None = Field(None, description="End date (ISO format)"),
    limit: int = Field(20, description="Maximum number of results (1-100)"),
) -> list[dict]:
    """Search transcripts by keyword with optional filters.

    Returns a list of matching transcripts with metadata including:
    - event_id: Unique event identifier
    - company_name: Company name
    - event_name: Event title (e.g., 'Q4 2024 Earnings Call')
    - event_date: Event date
    - ric: Reuters Instrument Code
    - score: Search relevance score (if query provided)
    """
    filters = SearchFilters(
        ric=ric,
        isin=isin,
        bbgticker=bbgticker,
        country=country,
        gics_sector=gics_sector,
        gics_industry_group=gics_industry_group,
        gics_industry=gics_industry,
        naics_large=naics_large,
        naics_code=naics_code,
        start_date=start_date,
        end_date=end_date,
    )
    results = search_transcripts(query, filters, min(limit, 100))
    return [r.model_dump() for r in results]


@mcp.tool()
def get_event_transcript(
    event_id: str = Field(..., description="Event ID to retrieve"),
) -> dict | None:
    """Get full transcript by event ID.

    Returns complete transcript including:
    - Event metadata (name, date, company)
    - Speaker information
    - Full transcript text organized by sections (presentation, Q&A)
    """
    result = get_transcript(event_id)
    if result:
        return result.model_dump()
    return None


@mcp.tool()
def get_company_transcript_list(
    ric: str | None = Field(None, description="Reuters Instrument Code"),
    isin: str | None = Field(None, description="ISIN code"),
    bbgticker: str | None = Field(None, description="Bloomberg ticker"),
    limit: int = Field(50, description="Maximum number of results"),
) -> list[dict]:
    """Get all available transcripts for a company.

    Provide at least one identifier (ric, isin, or bbgticker).

    Returns list of events with:
    - event_id: Event ID
    - event_name: Event title
    - event_type: Type of event
    - event_date: Event date
    """
    return get_company_events(ric=ric, isin=isin, bbgticker=bbgticker, limit=limit)


def main():
    """Run the MCP server (SSE mode)."""
    import argparse

    parser = argparse.ArgumentParser(description="Transcript MCP Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse"],
        default="sse",
        help="Transport mode (default: sse)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8001,
        help="Port for SSE server (default: 8001)",
    )
    args = parser.parse_args()

    mcp.run(transport=args.transport, port=args.port)


if __name__ == "__main__":
    main()
