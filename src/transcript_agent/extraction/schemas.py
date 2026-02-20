"""Pydantic schemas for transcript extraction results."""

from typing import Literal

from pydantic import BaseModel, Field


# Predefined tone indicators (extensible - add new indicators here)
TONE_INDICATORS = [
    "demand",      # Demand/consumption outlook
    "cost",        # Cost pressure sentiment
    "employment",  # Employment outlook
    "wages",       # Wage pressure sentiment
    "credit",      # Credit/lending conditions
]

# Type alias for known indicators (can be extended)
ToneIndicator = Literal["demand", "cost", "employment", "wages", "credit"] | str


class FinancialHighlights(BaseModel):
    """Financial metrics and highlights from the transcript."""

    revenue: str | None = Field(None, description="Revenue figures mentioned")
    earnings: str | None = Field(None, description="Earnings/profit figures")
    yoy_growth: str | None = Field(None, description="Year-over-year growth rates")
    guidance: str | None = Field(None, description="Forward guidance if provided")


class ToneScore(BaseModel):
    """Individual tone score with confidence and reasoning."""

    score: float = Field(..., ge=-1.0, le=1.0, description="Score from -1.0 (negative) to 1.0 (positive)")
    confidence: float | None = Field(
        None,
        ge=0.0,
        le=1.0,
        description="Confidence level from 0.0 to 1.0",
    )
    reason: str | None = Field(
        None,
        description="Reasoning for the score based on transcript content",
    )


class ToneScores(BaseModel):
    """Sentiment/tone scores for economic indicators.

    Uses a dict for extensibility - new indicators can be added without schema changes.

    Example:
        tone_scores = ToneScores(scores={
            "demand": ToneScore(score=0.5, confidence=0.8, reason="Strong consumer demand mentioned"),
            "cost": ToneScore(score=-0.3, confidence=0.7, reason="Rising input costs discussed"),
        })
    """

    scores: dict[str, ToneScore] = Field(
        default_factory=dict,
        description="Dict of indicator name to ToneScore",
    )

    def get(self, indicator: str) -> ToneScore | None:
        """Get score for a specific indicator."""
        return self.scores.get(indicator)

    def indicators(self) -> list[str]:
        """Get list of available indicator names."""
        return list(self.scores.keys())


class TranscriptAnalysis(BaseModel):
    """Complete analysis result for a single transcript."""

    event_id: str = Field(..., description="Event ID of the transcript")

    # Basic summary
    summary: str = Field(..., description="Executive summary (200-300 words)")
    key_takeaways: list[str] = Field(
        default_factory=list,
        description="Key takeaways as bullet points (3-5 items)",
    )

    # For investment/trading teams
    financial_highlights: FinancialHighlights | None = Field(
        None, description="Financial metrics and highlights"
    )
    management_outlook: str | None = Field(
        None, description="Management's outlook and strategy"
    )
    macro_commentary: str | None = Field(
        None, description="Macroeconomic commentary from management"
    )
    risk_factors: list[str] = Field(
        default_factory=list,
        description="Risk factors mentioned",
    )

    # Tone analysis
    tone_scores: ToneScores | None = Field(
        None, description="Sentiment scores for key indicators"
    )

    # For sales teams (basic extraction, aggregation done separately)
    notable_quotes: list[str] = Field(
        default_factory=list,
        description="Notable quotes from executives",
    )
    competitive_mentions: list[str] = Field(
        default_factory=list,
        description="Mentions of competitors or industry peers",
    )


class TranslatedContent(BaseModel):
    """Translated text content for a transcript analysis.

    Stores translations separately from the original English extraction.
    Only text fields that need translation are included.
    """

    event_id: str = Field(..., description="Event ID of the transcript")
    language: str = Field(..., description="Target language code (e.g., 'ja', 'zh')")

    # Translated text fields
    summary: str = Field(..., description="Translated executive summary")
    key_takeaways: list[str] = Field(
        default_factory=list,
        description="Translated key takeaways",
    )
    management_outlook: str | None = Field(
        None, description="Translated management outlook"
    )
    macro_commentary: str | None = Field(
        None, description="Translated macro commentary"
    )
    risk_factors: list[str] = Field(
        default_factory=list,
        description="Translated risk factors",
    )
    notable_quotes: list[str] = Field(
        default_factory=list,
        description="Translated notable quotes",
    )
    competitive_mentions: list[str] = Field(
        default_factory=list,
        description="Translated competitive mentions",
    )

    # Translated tone score reasons
    tone_reasons: dict[str, str] = Field(
        default_factory=dict,
        description="Translated reasons for tone scores (indicator -> reason)",
    )


class ExtractionMetadata(BaseModel):
    """Metadata about the extraction process."""

    event_id: str
    provider: str
    model: str
    prompt_version: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    latency_ms: int | None = None
    success: bool = True
    error: str | None = None


class TranslationMetadata(BaseModel):
    """Metadata about the translation process."""

    event_id: str
    source_language: str = "en"
    target_language: str
    provider: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    latency_ms: int | None = None
    success: bool = True
    error: str | None = None
