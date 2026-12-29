from __future__ import annotations

from typing import Any

from .db import query_all, query_one
from .rag import retriever

VALID_YEARS = (2020, 2022, 2023, 2024, 2025)

RANK_METRICS = {
    "soe_pct": "soe_pct",
    "recharge_bcm": "recharge_bcm",
    "extractable_bcm": "extractable_bcm",
    "extraction_bcm": "extraction_bcm",
    "over_exploited_units": "over_exploited_units",
    "safe_units": "safe_units",
    "critical_units": "critical_units",
}


def get_national_overview(year: int = 2025) -> dict[str, Any]:
    """Retrieve official CGWB national dynamic groundwater resource summary for a given year."""
    if year not in VALID_YEARS:
        year = 2025
    row = query_one("SELECT * FROM national_summary WHERE year = ?", (year,))
    history = query_all("SELECT * FROM national_summary ORDER BY year ASC")
    return {"year": year, "summary": row, "history": history}


def get_state_status(state_name: str, year: int = 2025) -> dict[str, Any]:
    """Get state-level groundwater recharge, extraction, SoE, category, sectoral split, and unit breakdown."""
    if year not in VALID_YEARS:
        year = 2025
    row = query_one(
        "SELECT * FROM state_assessments WHERE LOWER(state_name) = LOWER(?) AND year = ?",
        (state_name.strip(), year),
    )
    if not row:
        return {"found": False, "state_name": state_name, "year": year}
    trend = query_all(
        "SELECT year, recharge_bcm, extractable_bcm, extraction_bcm, soe_pct, over_exploited_units, safe_units "
        "FROM state_assessments WHERE LOWER(state_name) = LOWER(?) ORDER BY year ASC",
        (row["state_name"],),
    )
    districts = query_all(
        "SELECT district_name, COUNT(*) AS unit_count, ROUND(AVG(soe_pct), 2) AS avg_soe_pct, "
        "SUM(CASE WHEN category='Over-Exploited' THEN 1 ELSE 0 END) AS oe_count "
        "FROM block_assessments WHERE LOWER(state_name) = LOWER(?) AND year = 2025 "
        "GROUP BY district_name ORDER BY avg_soe_pct DESC",
        (row["state_name"],),
    )
    return {"found": True, "state": row, "trend": trend, "sample_districts": districts}


def compare_states(state_names: list[str], year: int = 2025) -> dict[str, Any]:
    """Compare two or more Indian states across recharge, extraction, SoE, and unit categorization."""
    if year not in VALID_YEARS:
        year = 2025
    cleaned = [s.strip() for s in state_names if s.strip()]
    if not cleaned:
        return {"year": year, "states": []}
    placeholders = ",".join("?" for _ in cleaned)
    rows = query_all(
        f"SELECT * FROM state_assessments WHERE year = ? AND LOWER(state_name) IN ({placeholders}) ORDER BY soe_pct DESC",
        tuple([year, *[s.lower() for s in cleaned]]),
    )
    return {"year": year, "states": rows}


def get_state_trend(state_name: str) -> dict[str, Any]:
    """Get multi-year (2020-2025) groundwater trend for a state."""
    rows = query_all(
        "SELECT * FROM state_assessments WHERE LOWER(state_name) = LOWER(?) ORDER BY year ASC",
        (state_name.strip(),),
    )
    return {"found": bool(rows), "state_name": state_name, "trend": rows}


def rank_states(metric: str = "soe_pct", order: str = "desc", limit: int = 8, year: int = 2025) -> dict[str, Any]:
    """Rank Indian states by a groundwater metric (soe_pct, recharge_bcm, extraction_bcm, over_exploited_units, safe_units)."""
    if year not in VALID_YEARS:
        year = 2025
    col = RANK_METRICS.get(metric, "soe_pct")
    direction = "ASC" if str(order).lower() == "asc" else "DESC"
    safe_limit = max(1, min(20, int(limit)))
    rows = query_all(
        f"SELECT * FROM state_assessments WHERE year = ? ORDER BY {col} {direction} LIMIT ?",
        (year, safe_limit),
    )
    return {"year": year, "metric": col, "order": direction.lower(), "states": rows}


def list_assessment_units(
    state_name: str = "",
    district_name: str = "",
    category: str = "",
    year: int = 2025,
    limit: int = 15,
) -> dict[str, Any]:
    """Query sub-district assessment units (Blocks, Taluks, Mandals) with optional filters."""
    clauses = ["year = ?"]
    params: list[Any] = [year]
    if state_name.strip():
        clauses.append("LOWER(state_name) = LOWER(?)")
        params.append(state_name.strip())
    if district_name.strip():
        clauses.append("LOWER(district_name) LIKE LOWER(?)")
        params.append(f"%{district_name.strip()}%")
    if category.strip():
        clauses.append("LOWER(category) = LOWER(?)")
        params.append(category.strip())
    safe_limit = max(1, min(50, int(limit)))
    sql = (
        f"SELECT * FROM block_assessments WHERE {' AND '.join(clauses)} "
        f"ORDER BY soe_pct DESC LIMIT ?"
    )
    params.append(safe_limit)
    rows = query_all(sql, tuple(params))
    return {"year": year, "count": len(rows), "units": rows}


def search_groundwater_knowledge(query: str, top_k: int = 3) -> list[dict[str, Any]]:
    """Search curated CGWB/INGRES methodology, policy, GEC-2015, and CGWA NOC knowledge base."""
    return retriever.search(query, top_k=top_k)


def get_conservation_recommendations(category: str, aquifer_type: str = "") -> dict[str, Any]:
    """Return technical supply-side and demand-side recommendations for a given CGWB category and aquifer."""
    cat = category.strip().title()
    if cat == "Over-Exploited":
        actions = [
            "Enforce moratorium / strict CGWA NOC controls on fresh industrial abstraction (exempting drinking water).",
            "Deploy telemetry-linked digital flow meters and community piezometers across high-draft wells.",
            "Prioritize demand-side interventions: micro-irrigation (drip/sprinkler), Direct-Seeded Rice (DSR), and crop diversification.",
            "Construct scientifically sited artificial recharge structures under NAQUIM aquifer plans.",
        ]
    elif cat == "Critical":
        actions = [
            "Institute annual participatory water budgeting and seasonal pre-/post-monsoon level monitoring.",
            "Scale Jal Shakti Abhiyan recharge works (check dams, percolation tanks, recharge shafts) pre-monsoon.",
            "Mandate rainwater harvesting and wastewater recycling for urban/industrial clusters.",
        ]
    elif cat == "Semi-Critical":
        actions = [
            "Promote micro-irrigation subsidies and canal-groundwater conjunctive use to stabilize extraction < 70%.",
            "Restore traditional water bodies / Amrit Sarovars and track trend anomalies across consecutive assessments.",
        ]
    elif cat == "Saline":
        actions = [
            "Restrict deep high-discharge pumping to prevent upward coning or lateral saltwater intrusion.",
            "Adopt skimming wells, subsurface dykes, tidal regulators, and salt-tolerant crop varieties.",
        ]
    else:
        actions = [
            "Maintain sustainable abstraction within 70% of annual extractable recharge with periodic piezometer auditing.",
            "Protect natural recharge zones from urbanization and encourage conjunctive surface-groundwater planning.",
        ]

    aq_lower = aquifer_type.lower()
    aquifer_note = ""
    if "alluvial" in aq_lower:
        aquifer_note = "Alluvial aquifers respond effectively to recharge shafts, injection wells, and canal seepage augmentation."
    elif "hard rock" in aq_lower or "granite" in aq_lower or "basalt" in aq_lower:
        aquifer_note = "Hard-rock/basalt aquifers require lineament/fracture-zone check dams, percolation tanks, and contour bunding."
    elif "coastal" in aq_lower:
        aquifer_note = "Coastal aquifers need fresh-saline interface monitoring and subsurface dykes to arrest intrusion."

    return {"category": cat, "aquifer_type": aquifer_type, "actions": actions, "aquifer_note": aquifer_note}


def list_all_state_names() -> list[str]:
    rows = query_all("SELECT DISTINCT state_name FROM state_assessments ORDER BY state_name ASC")
    return [r["state_name"] for r in rows]


def list_all_district_names() -> list[str]:
    rows = query_all("SELECT DISTINCT district_name FROM block_assessments ORDER BY district_name ASC")
    return [r["district_name"] for r in rows]


GEMINI_TOOLS = [
    get_national_overview,
    get_state_status,
    compare_states,
    get_state_trend,
    rank_states,
    list_assessment_units,
    search_groundwater_knowledge,
    get_conservation_recommendations,
]
