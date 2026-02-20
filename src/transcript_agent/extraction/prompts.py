"""Prompt templates for transcript extraction."""

SYSTEM_PROMPT = """You are a financial analyst expert specializing in earnings call transcript analysis.
Your task is to extract structured information from earnings call transcripts.

Guidelines:
- Be precise and factual - only extract information explicitly stated in the transcript
- Use exact figures when available (e.g., "$1.2 billion", "15% YoY growth")
- For tone scores, use the range -1.0 (very negative) to 1.0 (very positive)
- If information is not available or not mentioned, leave the field as null
- Keep summaries concise but comprehensive
- Notable quotes should be verbatim from the transcript
"""

EXTRACTION_PROMPT = """Analyze the following earnings call transcript and extract the requested information.

## Transcript
Company: {company_name}
Event: {event_name}
Date: {event_date}

{transcript_text}

## Instructions
Extract the following information:
1. Executive summary (200-300 words)
2. Key takeaways (3-5 bullet points)
3. Financial highlights (revenue, earnings, growth rates, guidance)
4. Management outlook and strategy
5. Macroeconomic commentary
6. Risk factors mentioned
7. Tone scores for: demand, cost, employment, wages, credit conditions
8. Notable quotes from executives
9. Mentions of competitors or industry peers

Return the analysis in the specified JSON format.
"""
