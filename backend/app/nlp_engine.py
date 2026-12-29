from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from .tools import VALID_YEARS, list_all_district_names, list_all_state_names

STATE_ALIASES = {
    "up": "Uttar Pradesh",
    "u.p.": "Uttar Pradesh",
    "tn": "Tamil Nadu",
    "mp": "Madhya Pradesh",
    "m.p.": "Madhya Pradesh",
    "ap": "Andhra Pradesh",
    "wb": "West Bengal",
    "hp": "Himachal Pradesh",
    "mh": "Maharashtra",
    "gj": "Gujarat",
    "rj": "Rajasthan",
    "pb": "Punjab",
    "hr": "Haryana",
    "ka": "Karnataka",
    "ts": "Telangana",
    "kl": "Kerala",
    "cg": "Chhattisgarh",
    "jh": "Jharkhand",
    "nct delhi": "Delhi",
    "new delhi": "Delhi",
    "orissa": "Odisha",
}

CATEGORY_KEYWORDS = {
    "over-exploited": "Over-Exploited",
    "over exploited": "Over-Exploited",
    "overexploited": "Over-Exploited",
    "semi-critical": "Semi-Critical",
    "semi critical": "Semi-Critical",
    "semicritical": "Semi-Critical",
    "critical": "Critical",
    "saline": "Saline",
    "brackish": "Saline",
    "safe": "Safe",
}


@dataclass
class ParsedQuery:
    raw: str
    intent: str
    states: list[str] = field(default_factory=list)
    districts: list[str] = field(default_factory=list)
    year: int = 2025
    category: str = ""
    metric: str = "soe_pct"
    order: str = "desc"
    limit: int = 8
    context_reused: bool = False


def extract_year(text: str) -> int:
    matches = re.findall(r"\b(202[0-5])\b", text)
    for m in reversed(matches):
        yr = int(m)
        if yr in VALID_YEARS:
            return yr
        if yr == 2021:
            return 2022
    return 2025


def extract_limit(text: str, default: int = 8) -> int:
    m = re.search(r"\btop\s+(\d{1,2})\b|\bbottom\s+(\d{1,2})\b|\b(\d{1,2})\s+(?:states|blocks|taluks|mandals|units)\b", text.lower())
    if m:
        for grp in m.groups():
            if grp:
                return max(1, min(20, int(grp)))
    return default


def extract_states(text: str) -> list[str]:
    lower = text.lower()
    found: list[tuple[int, str]] = []
    all_states = list_all_state_names()

    for state in all_states:
        pat = rf"\b{re.escape(state.lower())}\b"
        m = re.search(pat, lower)
        if m:
            found.append((m.start(), state))

    for alias, canonical in STATE_ALIASES.items():
        if any(s == canonical for _, s in found):
            continue
        pat = rf"\b{re.escape(alias)}\b"
        m = re.search(pat, lower)
        if m:
            found.append((m.start(), canonical))

    found.sort(key=lambda x: x[0])
    return [s for _, s in found]


def extract_districts(text: str) -> list[str]:
    lower = text.lower()
    all_districts = list_all_district_names()
    found: list[str] = []
    for d in all_districts:
        # Handle "bengaluru rural" etc.
        if re.search(rf"\b{re.escape(d.lower())}\b", lower):
            found.append(d)
    return found


def extract_category(text: str) -> str:
    lower = text.lower()
    # Check longest phrases first so "semi-critical" beats "critical" and "over-exploited" beats generic words
    for key in sorted(CATEGORY_KEYWORDS.keys(), key=len, reverse=True):
        if re.search(rf"\b{re.escape(key)}\b", lower):
            return CATEGORY_KEYWORDS[key]
    return ""


def parse_query(message: str, last_state: str | None = None) -> ParsedQuery:
    lower = message.lower().strip()
    states = extract_states(message)
    districts = extract_districts(message)
    year = extract_year(message)
    category = extract_category(message)
    limit = extract_limit(message, default=8)
    context_reused = False

    # Check greeting / help
    if re.fullmatch(r"(hi|hello|hey|help|what can you do|menu|start)[!?.]*", lower):
        return ParsedQuery(raw=message, intent="greeting_help", year=year)

    # Carry over last state for follow-up pronoun queries
    if not states and not districts and last_state:
        if re.search(r"\b(it|its|that state|this state|same state|there|trend|blocks|taluks|mandals)\b", lower):
            if not re.search(r"\b(india|national|country|all states|states|top|highest|lowest|safest|worst)\b", lower):
                states = [last_state]
                context_reused = True

    # Methodology / policy / knowledge intents
    kb_triggers = (
        "gec-2015", "gec 2015", "methodology", "formula", "calculate soe", "what is soe",
        "stage of extraction", "atal bhujal", "atal jal", "jal shakti", "catch the rain",
        "naquim", "cgwa", "noc", "guideline", "regulation", "ingres", "who built", "iit hyderabad",
        "what does", "difference between", "define ", "explain ", "meaning of",
    )
    conservation_triggers = (
        "recommend", "intervention", "conservation", "mitigation", "artificial recharge",
        "how to recharge", "rainwater harvesting", "measure", "action plan", "policy action",
        "manage", "restore", "remediation", "solution",
    )

    is_unit_query = bool(re.search(r"\b(block|blocks|taluk|taluks|mandal|mandals|tehsil|unit|units|district|districts|sub-district)\b", lower))
    is_compare = len(states) >= 2 or bool(re.search(r"\b(compare|comparison|versus|vs\.?)\b", lower))
    is_trend = bool(re.search(r"\b(trend|history|historical|over time|trajectory|2020|change|changed|evolution|time series|growth)\b", lower))
    is_rank = bool(re.search(r"\b(top|highest|lowest|worst|best|most|least|safest|rank|ranking|list states|stressed states|which states)\b", lower))
    is_national = bool(re.search(r"\b(india|national|country|all-india|overall|summary|overview)\b", lower))

    if any(k in lower for k in ("difference between", "what does", "define ", "meaning of")) and category and not is_unit_query:
        return ParsedQuery(raw=message, intent="policy_methodology", category=category, states=states, year=year)

    if any(k in lower for k in ("gec-2015", "gec 2015", "methodology", "formula", "atal bhujal", "atal jal", "jal shakti", "naquim", "cgwa", "noc", "guideline", "who built", "iit hyderabad")):
        return ParsedQuery(raw=message, intent="policy_methodology", states=states, category=category, year=year)

    if any(k in lower for k in conservation_triggers) and not is_unit_query and not is_compare:
        return ParsedQuery(
            raw=message,
            intent="conservation_advice",
            states=states,
            category=category or "Over-Exploited",
            year=year,
            context_reused=context_reused,
        )

    if is_unit_query or districts:
        if "safe" in lower and not category:
            category = "Safe"
        return ParsedQuery(
            raw=message,
            intent="block_query",
            states=states,
            districts=districts,
            category=category,
            year=2025,
            limit=max(limit, 12),
            context_reused=context_reused,
        )

    if is_compare and len(states) >= 2:
        return ParsedQuery(raw=message, intent="compare_states", states=states[:5], year=year)

    if is_trend and states:
        return ParsedQuery(
            raw=message,
            intent="trend_analysis",
            states=[states[0]],
            year=year,
            context_reused=context_reused,
        )

    if is_rank or (category and not states and not is_national):
        metric = "soe_pct"
        order = "desc"
        if "recharge" in lower:
            metric = "recharge_bcm"
        elif "extractable" in lower:
            metric = "extractable_bcm"
        elif "extraction" in lower and "stage" not in lower and "soe" not in lower:
            metric = "extraction_bcm"
        elif "over-exploited" in lower or "over exploited" in lower or "overexploited" in lower:
            metric = "over_exploited_units"
        elif "critical" in lower:
            metric = "critical_units"
        elif "safe" in lower or "safest" in lower or "lowest" in lower or "best" in lower or "least" in lower:
            if "safe unit" in lower or "most safe" in lower:
                metric = "safe_units"
                order = "desc"
            else:
                metric = "soe_pct"
                order = "asc"
        return ParsedQuery(
            raw=message,
            intent="ranking",
            metric=metric,
            order=order,
            limit=limit,
            year=year,
            category=category,
        )

    if states:
        if is_trend:
            return ParsedQuery(raw=message, intent="trend_analysis", states=[states[0]], year=year, context_reused=context_reused)
        return ParsedQuery(raw=message, intent="state_status", states=[states[0]], year=year, context_reused=context_reused)

    if is_national or is_trend:
        return ParsedQuery(raw=message, intent="national_overview", year=year)

    if any(k in lower for k in kb_triggers):
        return ParsedQuery(raw=message, intent="policy_methodology", year=year)

    return ParsedQuery(raw=message, intent="fallback_rag", year=year)
