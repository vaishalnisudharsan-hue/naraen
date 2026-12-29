from __future__ import annotations

import logging
from typing import Any

from .config import settings
from .tools import GEMINI_TOOLS

logger = logging.getLogger(__name__)


def generate_with_gemini(
    message: str,
    user_role: str,
    history: list[dict[str, str]],
    fallback_context: str = "",
) -> str | None:
    """Call Google Gemini via the official google-genai SDK with automatic function calling.

    Returns synthesized Markdown text, or None if Gemini is unconfigured or fails.
    """
    if not settings.gemini_configured:
        return None

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        logger.warning("google-genai package is not installed; falling back to local mode.")
        return None

    role_persona = (
        "hydrogeology researcher requiring analytical rigor, exact BCM/HAM units, GEC-2015 terminology, "
        "uncertainty/provenance caveats, and comparative quantitative insights"
        if user_role == "researcher"
        else "government water-resources official requiring concise executive summaries, stress prioritization, "
        "CGWA NOC regulatory context, Atal Bhujal / Jal Shakti policy levers, and actionable recommendations"
    )

    system_instruction = (
        "You are the INGRES AI Virtual Assistant (India-Groundwater Resource Estimation System, CGWB & IIT Hyderabad, "
        "Ministry of Jal Shakti). Your audience consists strictly of Researchers and Government Officials. "
        f"Tailor this response for a {role_persona}. "
        "ALWAYS call the provided SQL/RAG tool functions to retrieve real groundwater data before quoting numbers. "
        "NEVER fabricate or guess numerical statistics. Always cite source provenance honestly (distinguishing "
        "official CGWB 2024/2025 reports from compiled estimates or illustrative sub-district samples). "
        "Format answers in clean Markdown with short headings, bullet points, and exact units (BCM or HAM)."
    )

    history_text = ""
    if history:
        recent = history[-6:]
        lines = [f"{h['role'].upper()}: {h['content'][:400]}" for h in recent]
        history_text = "Recent conversation context:\n" + "\n".join(lines) + "\n\n"

    extra = f"\nVerified pre-fetched context (optional reference):\n{fallback_context[:2500]}\n" if fallback_context else ""
    prompt = f"{history_text}User question: {message}{extra}"

    try:
        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                tools=GEMINI_TOOLS,
                temperature=0.2,
            ),
        )
        text = (response.text or "").strip()
        return text or None
    except Exception as exc:
        logger.warning("Gemini API call failed (%s); falling back to local analytical engine.", exc)
        return None
