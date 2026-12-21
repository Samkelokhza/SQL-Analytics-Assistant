"""Gemini API wrapper: prompt -> raw text -> parsed response."""

import os
import re

from google import genai


def call_llm(system_prompt: str, user_question: str) -> str:
    """Call Gemini and return the raw text response."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Copy .env.example to .env and fill it in."
        )

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=os.environ.get("GEMINI_MODEL", "gemini-2.0-flash"),
        contents=f"{system_prompt}\n\nUser question: {user_question}",
    )
    return (response.text or "").strip()


def parse_llm_response(raw: str) -> dict:
    """Classify LLM output into sql / ambiguity / unanswerable."""
    raw = raw.strip()
    if raw.upper().startswith("AMBIGUITY:"):
        return {"type": "ambiguity", "message": raw.split(":", 1)[1].strip()}
    if raw.upper().startswith("UNANSWERABLE:"):
        return {"type": "unanswerable", "message": raw.split(":", 1)[1].strip()}
    # Strip markdown code fences if present
    sql = re.sub(r"^```(?:sql)?\s*|\s*```$", "", raw, flags=re.IGNORECASE).strip()
    return {"type": "sql", "sql": sql}
