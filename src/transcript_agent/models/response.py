"""Response models."""

from pydantic import BaseModel, Field


class SearchResult(BaseModel):
    """Search result item (metadata only)."""

    event_id: str = Field(..., description="Event ID")
    score: float | None = Field(None, description="Search relevance score")
    company_name: str = Field(..., description="Company name")
    event_name: str = Field(..., description="Event name (e.g., 'Q4 2024 Earnings Call')")
    event_date: str = Field(..., description="Event date (ISO format)")
    ric: str | None = Field(None, description="Reuters Instrument Code")
    country: str | None = Field(None, description="Country code")
    gics_sector: str | None = Field(None, description="GICS sector code")

    @classmethod
    def from_doc(cls, doc: dict) -> "SearchResult":
        """Create SearchResult from MongoDB aggregation result."""
        headline = doc.get("headline", [{}])
        if isinstance(headline, list):
            headline = headline[0] if headline else {}

        security = doc.get("security", [{}])
        if isinstance(security, list):
            security = security[0] if security else {}

        return cls( 
            event_id=str(doc.get("_id", "")),
            score=doc.get("score"),
            company_name=headline.get("Organization", {}).get("Name", ""),
            event_name=headline.get("Name", ""),
            event_date=headline.get("Duration", {}).get("EndDateTime", ""),
            ric=security.get("RIC"),
            country=security.get("Country"),
            gics_sector=security.get("GICS_SECTOR"),
        )


class Speaker(BaseModel):
    """Speaker information."""

    id: str
    first_name: str | None = None
    last_name: str | None = None
    company_name: str | None = None
    position: str | None = None
    is_organizer: bool = False


class TranscriptSection(BaseModel):
    """Transcript section (presentation or Q&A)."""

    type: str = Field(..., description="Section type (e.g., 'report')")
    name: str = Field(..., description="Section name (e.g., 'presentation', 'qa')")
    content: list[dict] = Field(default_factory=list, description="Section content (turns)")


class TranscriptDetail(BaseModel):
    """Full transcript detail."""

    event_id: str
    event_name: str
    company_name: str
    event_date: str
    ric: str | None = None
    isin: str | None = None
    country: str | None = None
    gics_sector: str | None = None
    speakers: dict[str, Speaker] = Field(default_factory=dict)
    sections: list[TranscriptSection] = Field(default_factory=list)

    @classmethod
    def from_docs(
        cls,
        transcript_doc: dict,
        headline_doc: dict | None = None,
        security_doc: dict | None = None,
    ) -> "TranscriptDetail":
        """Create TranscriptDetail from MongoDB documents."""
        headline = headline_doc or {}
        security = security_doc or {}
        transcript = transcript_doc.get("transcript", {})

        # Parse speakers
        speakers = {}
        for speaker_id, speaker_data in transcript.get("speakers", {}).items():
            speakers[speaker_id] = Speaker(
                id=speaker_id,
                first_name=speaker_data.get("first_name"),
                last_name=speaker_data.get("last_name"),
                company_name=speaker_data.get("company_name"),
                position=speaker_data.get("position"),
                is_organizer=speaker_data.get("organizer", False),
            )

        # Parse sections
        sections = []
        episode = transcript.get("episode", {})
        for section in episode.get("sections", []):
            sections.append(
                TranscriptSection(
                    type=section.get("type", ""),
                    name=section.get("name", ""),
                    content=section.get("turns", []),
                )
            )

        return cls(
            event_id=str(transcript_doc.get("_id", "")),
            event_name=headline.get("Name", ""),
            company_name=headline.get("Organization", {}).get("Name", ""),
            event_date=headline.get("Duration", {}).get("EndDateTime", ""),
            ric=security.get("RIC"),
            isin=security.get("ISIN"),
            country=security.get("Country"),
            gics_sector=security.get("GICS_SECTOR"),
            speakers=speakers,
            sections=sections,
        )
