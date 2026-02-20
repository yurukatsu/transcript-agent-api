"""Search filter models."""

from pydantic import BaseModel, Field


class SearchFilters(BaseModel):
    """Filters for transcript search."""

    # Security identifiers
    ric: str | None = Field(None, description="Reuters Instrument Code (e.g., 'CFG.N')")
    isin: str | None = Field(None, description="ISIN code (e.g., 'US1746101054')")
    bbgticker: str | None = Field(None, description="Bloomberg ticker (e.g., 'CFG US Equity')")

    # Geography
    country: str | None = Field(None, description="Country code (e.g., 'US')")

    # GICS classification
    gics_sector: str | None = Field(None, description="GICS sector code (2 digits, e.g., '40')")
    gics_industry_group: str | None = Field(
        None, description="GICS industry group code (4 digits, e.g., '4010')"
    )
    gics_industry: str | None = Field(
        None, description="GICS industry code (6 digits, e.g., '401010')"
    )
    gics_sub_industry: str | None = Field(
        None, description="GICS sub-industry code (8 digits, e.g., '40101015')"
    )

    # NAICS classification
    naics_large: str | None = Field(
        None, description="NAICS large category code (2 digits, e.g., '52')"
    )
    naics_mid: str | None = Field(None, description="NAICS mid category code (3 digits, e.g., '522')")
    naics_code: str | None = Field(
        None, description="NAICS detailed code (6 digits, e.g., '522110')"
    )

    # Date range
    start_date: str | None = Field(None, description="Start date (ISO format, e.g., '2024-01-01')")
    end_date: str | None = Field(None, description="End date (ISO format, e.g., '2024-12-31')")

    # Direct filter
    event_ids: list[str] | None = Field(None, description="Specific event IDs to filter")
