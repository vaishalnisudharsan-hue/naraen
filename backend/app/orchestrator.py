from __future__ import annotations

import json
from typing import Any

from .config import settings
from .db import db_session, query_all
from .gemini_provider import generate_with_gemini
from .nlp_engine import ParsedQuery, parse_query
from .schemas import ChatResponse, ChartSeries, ChartSpec, Citation, TableSpec
from .tools import (
    compare_states,
    get_conservation_recommendations,
    get_national_overview,
    get_state_status,
    get_state_trend,
    list_assessment_units,
    rank_states,
    search_groundwater_knowledge,
)

CATEGORY_COLORS = {
    "Safe": "#059669",
    "Semi-Critical": "#D97706",
    "Critical": "#EA580C",
    "Over-Exploited": "#DC2626",
    "Saline": "#6366F1",
}


def _extract_last_state(session_id: str) -> str | None:
    rows = query_all(
        "SELECT payload_json FROM chat_history WHERE session_id = ? AND role = 'assistant' ORDER BY id DESC LIMIT 5",
        (session_id,),
    )
    for r in rows:
        if not r.get("payload_json"):
            continue
        try:
            payload = json.loads(r["payload_json"])
            last_state = payload.get("last_state")
            if last_state:
                return str(last_state)
        except Exception:
            continue
    return None


def _get_recent_history(session_id: str) -> list[dict[str, str]]:
    rows = query_all(
        "SELECT role, content FROM chat_history WHERE session_id = ? ORDER BY id DESC LIMIT 8",
        (session_id,),
    )
    return list(reversed(rows))


def _save_turn(
    session_id: str,
    role: str,
    content: str,
    user_role: str,
    engine_mode: str | None = None,
    payload: dict[str, Any] | None = None,
) -> None:
    with db_session() as conn:
        conn.execute(
            "INSERT INTO chat_history (session_id, role, content, user_role, engine_mode, payload_json) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                session_id,
                role,
                content,
                user_role,
                engine_mode,
                json.dumps(payload) if payload else None,
            ),
        )


def _role_note(user_role: str, context: str, category: str = "") -> str:
    if user_role == "government":
        if category in ("Over-Exploited", "Critical"):
            return (
                "\n\n**Policy / Governance Priority:** Prioritize demand-side water security planning under "
                "*Atal Bhujal Yojana*, enforce CGWA NOC telemetry/piezometer compliance, and fast-track pre-monsoon "
                "recharge works under *Jal Shakti Abhiyan*."
            )
        return (
            "\n\n**Policy Note:** " + context
        )
    return "\n\n**Researcher Note:** " + context


def _build_local_payload(parsed: ParsedQuery, user_role: str) -> dict[str, Any]:
    charts: list[ChartSpec] = []
    table: TableSpec | None = None
    citations: list[Citation] = []
    provenance: list[str] = []
    follow_ups: list[str] = []
    metrics: dict[str, Any] | None = None
    last_state: str | None = parsed.states[0] if parsed.states else None

    intent = parsed.intent

    if intent == "greeting_help":
        answer = (
            "### INGRES AI Virtual Assistant\n"
            "Specialized analytical assistant for **Researchers** and **Government Officials** querying India's "
            "dynamic groundwater resource assessments (CGWB / IIT Hyderabad).\n\n"
            "**Capabilities:**\n"
            "- **National & State Budgets:** Recharge, extractable resource, extraction (BCM), sectoral split, and Stage of Extraction (SoE %).\n"
            "- **Multi-State Comparisons & Rankings:** Identify over-exploited hotspots or top-performing safe states.\n"
            "- **Historical Trends (2020–2025):** Visualize multi-year recharge vs. extraction shifts.\n"
            "- **Sub-District Drill-Down:** Query sample Blocks, Taluks, and Mandals (or import official INGRES CSV exports).\n"
            "- **Policy & Methodology RAG:** GEC-2015 equations, SoE categorization rules, Atal Bhujal Yojana, NAQUIM, and CGWA NOC guidelines."
        )
        follow_ups = [
            "India groundwater overview 2025",
            "Compare Punjab, Haryana and Rajasthan",
            "Top 5 over-exploited states",
            "Explain GEC-2015 methodology and SoE formula",
        ]
        return {"answer": answer, "charts": charts, "table": table, "citations": citations, "provenance": ["System Guide"], "follow_ups": follow_ups, "metrics": metrics, "last_state": None}

    if intent == "national_overview":
        data = get_national_overview(parsed.year)
        s = data["summary"]
        hist = data["history"]
        if not s:
            return {"answer": f"No national assessment found for {parsed.year}.", "charts": [], "table": None, "citations": [], "provenance": [], "follow_ups": [], "metrics": None, "last_state": None}

        safe_pct = round(s["safe_units"] / s["total_units"] * 100, 2)
        oe_pct = round(s["over_exploited_units"] / s["total_units"] * 100, 2)
        sc_pct = round(s["semi_critical_units"] / s["total_units"] * 100, 2)
        crit_pct = round(s["critical_units"] / s["total_units"] * 100, 2)

        answer = (
            f"### India Dynamic Ground Water Resources — {s['year']}\n"
            f"- **Total Annual Recharge:** `{s['total_recharge_bcm']} BCM`\n"
            f"- **Annual Extractable Resource:** `{s['extractable_bcm']} BCM`\n"
            f"- **Total Annual Extraction:** `{s['extraction_bcm']} BCM` "
            f"(Irrigation: `{s['extraction_irrigation_bcm']} BCM`, Domestic: `{s['extraction_domestic_bcm']} BCM`, Industrial: `{s['extraction_industrial_bcm']} BCM`)\n"
            f"- **National Stage of Extraction (SoE):** **`{s['soe_pct']}%`**\n"
            f"- **Assessed Units ({s['total_units']:,} total):** Safe `{s['safe_units']:,}` ({safe_pct}%), "
            f"Semi-Critical `{s['semi_critical_units']:,}` ({sc_pct}%), Critical `{s['critical_units']:,}` ({crit_pct}%), "
            f"Over-Exploited `{s['over_exploited_units']:,}` ({oe_pct}%), Saline `{s['saline_units']:,}`."
        )
        answer += _role_note(
            user_role,
            "Between 2024 and 2025, total recharge rose by +1.62 BCM while extraction rose by +1.58 BCM (+0.16 pp in SoE); "
            "compare state-level variance to separate alluvial over-draft from hard-rock seasonality."
            if user_role == "researcher"
            else "Over-Exploited units declined from 751 (2024) to 730 (2025), while Semi-Critical units rose from 711 to 758 — "
            "warranting preventive demand management before transition to Critical/OE status.",
        )

        charts.append(
            ChartSpec(
                id="nat-units-pie",
                type="pie",
                title=f"Assessment Unit Categorization ({s['year']})",
                subtitle=f"{s['total_units']:,} total Blocks/Taluks/Mandals",
                x_key="name",
                unit="units",
                series=[ChartSeries(key="value", label="Units")],
                data=[
                    {"name": "Safe", "value": s["safe_units"], "color": CATEGORY_COLORS["Safe"]},
                    {"name": "Semi-Critical", "value": s["semi_critical_units"], "color": CATEGORY_COLORS["Semi-Critical"]},
                    {"name": "Critical", "value": s["critical_units"], "color": CATEGORY_COLORS["Critical"]},
                    {"name": "Over-Exploited", "value": s["over_exploited_units"], "color": CATEGORY_COLORS["Over-Exploited"]},
                    {"name": "Saline", "value": s["saline_units"], "color": CATEGORY_COLORS["Saline"]},
                ],
            )
        )
        charts.append(
            ChartSpec(
                id="nat-trend-bar",
                type="bar",
                title="National Water Budget Trend (2020–2025)",
                subtitle="Annual Recharge vs Extractable vs Extraction (BCM)",
                x_key="year",
                unit="BCM",
                series=[
                    ChartSeries(key="total_recharge_bcm", label="Recharge", color="#0E7490"),
                    ChartSeries(key="extractable_bcm", label="Extractable", color="#0284C7"),
                    ChartSeries(key="extraction_bcm", label="Extraction", color="#DC2626"),
                ],
                data=[
                    {
                        "year": str(h["year"]),
                        "total_recharge_bcm": h["total_recharge_bcm"],
                        "extractable_bcm": h["extractable_bcm"],
                        "extraction_bcm": h["extraction_bcm"],
                    }
                    for h in hist
                ],
            )
        )
        table = TableSpec(
            title="National Dynamic Ground Water Assessments (2020–2025)",
            columns=["Year", "Recharge (BCM)", "Extractable (BCM)", "Extraction (BCM)", "SoE (%)", "Total Units", "Safe", "Over-Exploited"],
            rows=[
                [h["year"], h["total_recharge_bcm"], h["extractable_bcm"], h["extraction_bcm"], h["soe_pct"], h["total_units"], h["safe_units"], h["over_exploited_units"]]
                for h in hist
            ],
        )
        citations.append(Citation(title=s["source_label"], source_type=s["source_type"], year=s["year"]))
        provenance.append(s["source_label"])
        metrics = {
            "Recharge": f"{s['total_recharge_bcm']} BCM",
            "Extraction": f"{s['extraction_bcm']} BCM",
            "SoE": f"{s['soe_pct']}%",
            "OE Units": f"{s['over_exploited_units']:,}",
        }
        follow_ups = [
            "Top 5 over-exploited states in 2025",
            "Compare Punjab, Haryana and Rajasthan",
            "Compare India 2024 vs 2025 trends",
            "Explain CGWA NOC rules for over-exploited units",
        ]
        return {"answer": answer, "charts": charts, "table": table, "citations": citations, "provenance": provenance, "follow_ups": follow_ups, "metrics": metrics, "last_state": None}

    if intent == "state_status" and parsed.states:
        res = get_state_status(parsed.states[0], parsed.year)
        if not res["found"]:
            return {"answer": f"No assessment record found for **{parsed.states[0]}** ({parsed.year}).", "charts": [], "table": None, "citations": [], "provenance": [], "follow_ups": ["List top 10 states by SoE"], "metrics": None, "last_state": None}
        st = res["state"]
        trend = res["trend"]
        answer = (
            f"### {st['state_name']} Groundwater Assessment ({st['year']})\n"
            f"- **Region / Aquifer:** {st['region']} · *{st['aquifer_type']}*\n"
            f"- **Stage of Extraction (SoE):** **`{st['soe_pct']}%`** (`{st['category']}`)\n"
            f"- **Water Budget:** Recharge `{st['recharge_bcm']} BCM` · Extractable `{st['extractable_bcm']} BCM` · Extraction `{st['extraction_bcm']} BCM`\n"
            f"- **Sectoral Extraction Share:** Irrigation `{st['irrigation_pct']}%` · Domestic `{st['domestic_pct']}%` · Industrial `{st['industrial_pct']}%`\n"
            f"- **Unit Breakdown ({st['total_units']} units):** Safe `{st['safe_units']}`, Semi-Critical `{st['semi_critical_units']}`, "
            f"Critical `{st['critical_units']}`, Over-Exploited `{st['over_exploited_units']}`, Saline `{st['saline_units']}`."
        )
        answer += _role_note(
            user_role,
            f"Natural discharge allocation equals `{round(st['recharge_bcm'] - st['extractable_bcm'], 2)} BCM` "
            f"({round((1 - st['extractable_bcm'] / st['recharge_bcm']) * 100, 1)}% of gross recharge); "
            f"net annual balance is `{round(st['extractable_bcm'] - st['extraction_bcm'], 2)} BCM`."
            if user_role == "researcher"
            else "",
            category=st["category"],
        )
        charts.append(
            ChartSpec(
                id=f"state-units-{st['state_code']}",
                type="pie",
                title=f"{st['state_name']} Unit Categories ({st['year']})",
                x_key="name",
                unit="units",
                series=[ChartSeries(key="value", label="Units")],
                data=[
                    {"name": "Safe", "value": st["safe_units"], "color": CATEGORY_COLORS["Safe"]},
                    {"name": "Semi-Critical", "value": st["semi_critical_units"], "color": CATEGORY_COLORS["Semi-Critical"]},
                    {"name": "Critical", "value": st["critical_units"], "color": CATEGORY_COLORS["Critical"]},
                    {"name": "Over-Exploited", "value": st["over_exploited_units"], "color": CATEGORY_COLORS["Over-Exploited"]},
                    {"name": "Saline", "value": st["saline_units"], "color": CATEGORY_COLORS["Saline"]},
                ],
            )
        )
        charts.append(
            ChartSpec(
                id=f"state-trend-{st['state_code']}",
                type="line",
                title=f"{st['state_name']} SoE Trend (2020–2025)",
                subtitle="Stage of Ground Water Extraction (%)",
                x_key="year",
                unit="%",
                series=[ChartSeries(key="soe_pct", label="SoE (%)", color="#0E7490")],
                data=[{"year": str(t["year"]), "soe_pct": t["soe_pct"]} for t in trend],
            )
        )
        if res["sample_districts"]:
            table = TableSpec(
                title=f"Sample District Summary — {st['state_name']} (Illustrative Sub-District Data)",
                columns=["District", "Sample Units", "Avg SoE (%)", "Over-Exploited Units"],
                rows=[[d["district_name"], d["unit_count"], d["avg_soe_pct"], d["oe_count"]] for d in res["sample_districts"]],
                export_params={"dataset": "units", "state": st["state_name"]},
            )
        citations.append(Citation(title=st["source_label"], source_type=st["source_type"], year=st["year"]))
        provenance.append(st["source_label"])
        metrics = {
            "SoE": f"{st['soe_pct']}%",
            "Category": st["category"],
            "Extraction": f"{st['extraction_bcm']} BCM",
            "OE Units": f"{st['over_exploited_units']}",
        }
        follow_ups = [
            f"Show over-exploited blocks in {st['state_name']}",
            f"Compare {st['state_name']} with Maharashtra",
            f"Conservation recommendations for {st['state_name']}",
            f"What is {st['state_name']}'s trend from 2020 to 2025?",
        ]
        return {"answer": answer, "charts": charts, "table": table, "citations": citations, "provenance": provenance, "follow_ups": follow_ups, "metrics": metrics, "last_state": st["state_name"]}

    if intent == "compare_states":
        res = compare_states(parsed.states, parsed.year)
        rows = res["states"]
        if len(rows) < 2:
            return {"answer": "Please specify at least two valid Indian states to compare (e.g., *Compare Punjab, Haryana and Rajasthan*).", "charts": [], "table": None, "citations": [], "provenance": [], "follow_ups": ["Compare Punjab and Haryana", "Compare Tamil Nadu and Karnataka"], "metrics": None, "last_state": last_state}

        names = ", ".join(r["state_name"] for r in rows)
        lines = [f"### Comparative Groundwater Assessment ({parsed.year}): {names}"]
        for r in rows:
            balance = round(r["extractable_bcm"] - r["extraction_bcm"], 2)
            sign = "+" if balance >= 0 else ""
            lines.append(
                f"- **{r['state_name']}:** SoE **`{r['soe_pct']}%`** (`{r['category']}`) · "
                f"Recharge `{r['recharge_bcm']} BCM` · Extraction `{r['extraction_bcm']} BCM` · "
                f"Net Balance `{sign}{balance} BCM` · OE Units `{r['over_exploited_units']}/{r['total_units']}`"
            )
        answer = "\n".join(lines)
        answer += _role_note(
            user_role,
            f"Highest extraction stress is **{rows[0]['state_name']}** ({rows[0]['soe_pct']}% SoE) "
            f"versus lowest in this cohort **{rows[-1]['state_name']}** ({rows[-1]['soe_pct']}% SoE). "
            f"Compare aquifer storage regimes before generalizing recharge efficiency.",
        )

        charts.append(
            ChartSpec(
                id="compare-soe",
                type="bar",
                title=f"Stage of Extraction Comparison ({parsed.year})",
                x_key="state",
                unit="%",
                series=[ChartSeries(key="soe_pct", label="SoE (%)", color="#0E7490")],
                data=[{"state": r["state_name"], "soe_pct": r["soe_pct"], "color": CATEGORY_COLORS.get(r["category"], "#0E7490")} for r in rows],
            )
        )
        charts.append(
            ChartSpec(
                id="compare-budget",
                type="bar",
                title=f"Recharge vs Extraction ({parsed.year})",
                x_key="state",
                unit="BCM",
                series=[
                    ChartSeries(key="recharge_bcm", label="Recharge", color="#0284C7"),
                    ChartSeries(key="extractable_bcm", label="Extractable", color="#0D9488"),
                    ChartSeries(key="extraction_bcm", label="Extraction", color="#DC2626"),
                ],
                data=[
                    {
                        "state": r["state_name"],
                        "recharge_bcm": r["recharge_bcm"],
                        "extractable_bcm": r["extractable_bcm"],
                        "extraction_bcm": r["extraction_bcm"],
                    }
                    for r in rows
                ],
            )
        )
        table = TableSpec(
            title=f"State Comparison Matrix ({parsed.year})",
            columns=["State", "Aquifer", "Recharge (BCM)", "Extractable (BCM)", "Extraction (BCM)", "SoE (%)", "Category", "OE Units"],
            rows=[
                [r["state_name"], r["aquifer_type"], r["recharge_bcm"], r["extractable_bcm"], r["extraction_bcm"], r["soe_pct"], r["category"], r["over_exploited_units"]]
                for r in rows
            ],
            export_params={"dataset": "states", "year": parsed.year},
        )
        seen_prov: set[str] = set()
        for r in rows:
            if r["source_label"] not in seen_prov:
                seen_prov.add(r["source_label"])
                provenance.append(r["source_label"])
                citations.append(Citation(title=f"{r['state_name']}: {r['source_label']}", source_type=r["source_type"], year=r["year"]))
        follow_ups = [
            f"Show over-exploited blocks in {rows[0]['state_name']}",
            f"Trend of {rows[0]['state_name']} from 2020 to 2025",
            "Conservation interventions for alluvial aquifers",
        ]
        return {"answer": answer, "charts": charts, "table": table, "citations": citations, "provenance": provenance, "follow_ups": follow_ups, "metrics": {"Highest SoE": f"{rows[0]['state_name']} ({rows[0]['soe_pct']}%)", "Lowest SoE": f"{rows[-1]['state_name']} ({rows[-1]['soe_pct']}%)"}, "last_state": rows[0]["state_name"]}

    if intent == "trend_analysis" and parsed.states:
        res = get_state_trend(parsed.states[0])
        if not res["found"]:
            return {"answer": f"No historical trend found for **{parsed.states[0]}**.", "charts": [], "table": None, "citations": [], "provenance": [], "follow_ups": [], "metrics": None, "last_state": None}
        trend = res["trend"]
        first, latest = trend[0], trend[-1]
        delta_soe = round(latest["soe_pct"] - first["soe_pct"], 2)
        delta_ext = round(latest["extraction_bcm"] - first["extraction_bcm"], 2)
        sign_soe = "+" if delta_soe >= 0 else ""
        sign_ext = "+" if delta_ext >= 0 else ""
        answer = (
            f"### {latest['state_name']} Multi-Year Trend ({first['year']}–{latest['year']})\n"
            f"- **SoE Change:** `{first['soe_pct']}%` → **`{latest['soe_pct']}%`** (`{sign_soe}{delta_soe} pp`)\n"
            f"- **Recharge Shift:** `{first['recharge_bcm']} BCM` → `{latest['recharge_bcm']} BCM`\n"
            f"- **Extraction Shift:** `{first['extraction_bcm']} BCM` → `{latest['extraction_bcm']} BCM` (`{sign_ext}{delta_ext} BCM`)\n"
            f"- **Over-Exploited Units:** `{first['over_exploited_units']}` → `{latest['over_exploited_units']}`."
        )
        answer += _role_note(
            user_role,
            "Note that historical sub-2025 state values are compiled reference trend estimates; "
            "validate publication-grade regression fits against official CGWB annual state reports (importable via CSV).",
        )
        charts.append(
            ChartSpec(
                id="trend-budget",
                type="line",
                title=f"{latest['state_name']} Recharge vs Extraction (2020–2025)",
                x_key="year",
                unit="BCM",
                series=[
                    ChartSeries(key="recharge_bcm", label="Recharge (BCM)", color="#0284C7"),
                    ChartSeries(key="extractable_bcm", label="Extractable (BCM)", color="#0D9488"),
                    ChartSeries(key="extraction_bcm", label="Extraction (BCM)", color="#DC2626"),
                ],
                data=[
                    {"year": str(t["year"]), "recharge_bcm": t["recharge_bcm"], "extractable_bcm": t["extractable_bcm"], "extraction_bcm": t["extraction_bcm"]}
                    for t in trend
                ],
            )
        )
        table = TableSpec(
            title=f"{latest['state_name']} Historical Series (2020–2025)",
            columns=["Year", "Recharge (BCM)", "Extractable (BCM)", "Extraction (BCM)", "SoE (%)", "Category", "OE Units"],
            rows=[[t["year"], t["recharge_bcm"], t["extractable_bcm"], t["extraction_bcm"], t["soe_pct"], t["category"], t["over_exploited_units"]] for t in trend],
        )
        provenance.append(latest["source_label"])
        citations.append(Citation(title=f"{latest['state_name']} Trend Series", source_type="compiled_trend", year=2025))
        return {"answer": answer, "charts": charts, "table": table, "citations": citations, "provenance": provenance, "follow_ups": [f"Show sample blocks in {latest['state_name']}", f"Compare {latest['state_name']} with Karnataka"], "metrics": {"SoE Delta": f"{sign_soe}{delta_soe} pp", "2025 SoE": f"{latest['soe_pct']}%"}, "last_state": latest["state_name"]}

    if intent == "ranking":
        res = rank_states(parsed.metric, parsed.order, parsed.limit, parsed.year)
        rows = res["states"]
        label_map = {
            "soe_pct": "Stage of Extraction (%)",
            "recharge_bcm": "Annual Recharge (BCM)",
            "extractable_bcm": "Annual Extractable (BCM)",
            "extraction_bcm": "Annual Extraction (BCM)",
            "over_exploited_units": "Over-Exploited Units",
            "critical_units": "Critical Units",
            "safe_units": "Safe Units",
        }
        m_label = label_map.get(res["metric"], res["metric"])
        prefix = "Lowest" if res["order"] == "asc" else "Top"
        lines = [f"### {prefix} {len(rows)} States by {m_label} ({parsed.year})"]
        for i, r in enumerate(rows, 1):
            lines.append(
                f"{i}. **{r['state_name']}** — `{r[res['metric']]}` "
                f"(SoE `{r['soe_pct']}%`, Category: `{r['category']}`, OE Units: `{r['over_exploited_units']}`)"
            )
        answer = "\n".join(lines)
        unit = "%" if res["metric"] == "soe_pct" else ("BCM" if "bcm" in res["metric"] else "units")
        charts.append(
            ChartSpec(
                id="rank-states",
                type="bar",
                title=f"{prefix} {len(rows)} States — {m_label} ({parsed.year})",
                x_key="state",
                unit=unit,
                series=[ChartSeries(key="value", label=m_label, color="#0E7490")],
                data=[{"state": r["state_name"], "value": r[res["metric"]], "color": CATEGORY_COLORS.get(r["category"], "#0E7490")} for r in rows],
            )
        )
        table = TableSpec(
            title=f"State Ranking — {m_label} ({parsed.year})",
            columns=["Rank", "State", "Region", "Recharge (BCM)", "Extraction (BCM)", "SoE (%)", "Category", "OE Units"],
            rows=[[i, r["state_name"], r["region"], r["recharge_bcm"], r["extraction_bcm"], r["soe_pct"], r["category"], r["over_exploited_units"]] for i, r in enumerate(rows, 1)],
            export_params={"dataset": "states", "year": parsed.year},
        )
        provenance.append("CGWB 2025 Reported SoE (key states) + Compiled State Reference Estimates")
        citations.append(Citation(title="CGWB Dynamic Ground Water Resources 2025", source_type="official_cgwb_2025", year=2025))
        follow_ups = [
            f"Detailed status of {rows[0]['state_name']}",
            f"Compare {rows[0]['state_name']} and {rows[1]['state_name']}" if len(rows) > 1 else "India groundwater overview 2025",
            "Top 5 states by annual recharge",
        ]
        return {"answer": answer, "charts": charts, "table": table, "citations": citations, "provenance": provenance, "follow_ups": follow_ups, "metrics": None, "last_state": rows[0]["state_name"] if rows else None}

    if intent == "block_query":
        st_name = parsed.states[0] if parsed.states else ""
        dist_name = parsed.districts[0] if parsed.districts else ""
        res = list_assessment_units(state_name=st_name, district_name=dist_name, category=parsed.category, year=2025, limit=parsed.limit)
        units = res["units"]
        scope = dist_name or st_name or "All Seeded Regions"
        cat_label = f" ({parsed.category})" if parsed.category else ""
        if not units:
            return {
                "answer": f"No matching sub-district records found for **{scope}**{cat_label}. Try removing the category filter or importing official INGRES CSV data via **Import CSV**.",
                "charts": [],
                "table": None,
                "citations": [],
                "provenance": [],
                "follow_ups": ["Show over-exploited blocks in Punjab", "Show taluks in Coimbatore", "Show blocks in Jaipur"],
                "metrics": None,
                "last_state": st_name or None,
            }
        lines = [f"### Assessment Units — {scope}{cat_label} (2025)"]
        for u in units[:8]:
            lines.append(
                f"- **{u['unit_name']}** ({u['unit_type']}, {u['district_name']}, {u['state_name']}): "
                f"SoE **`{u['soe_pct']}%`** (`{u['category']}`) · Extraction `{u['extraction_ham']:,.0f}` / `{u['extractable_ham']:,.0f} HAM`"
            )
        if len(units) > 8:
            lines.append(f"*…showing top 8 of {len(units)} rows in summary; full table & CSV export below.*")
        lines.append("\n> **Provenance Notice:** Sub-district rows marked `illustrative_sample` demonstrate block/taluk drill-down schema (in HAM). Replace them anytime with official INGRES CSV exports via **Import CSV**.")
        answer = "\n".join(lines)
        charts.append(
            ChartSpec(
                id="unit-soe-bar",
                type="bar",
                title=f"SoE (%) by Assessment Unit — {scope}{cat_label}",
                x_key="unit",
                unit="%",
                series=[ChartSeries(key="soe_pct", label="SoE (%)", color="#0E7490")],
                data=[{"unit": u["unit_name"], "soe_pct": u["soe_pct"], "color": CATEGORY_COLORS.get(u["category"], "#0E7490")} for u in units[:12]],
            )
        )
        table = TableSpec(
            title=f"Sub-District Units — {scope}{cat_label} (HAM)",
            columns=["State", "District", "Unit", "Type", "Extractable (HAM)", "Extraction (HAM)", "SoE (%)", "Category", "Pre/Post WL (m bgl)"],
            rows=[
                [u["state_name"], u["district_name"], u["unit_name"], u["unit_type"], u["extractable_ham"], u["extraction_ham"], u["soe_pct"], u["category"], f"{u['water_level_pre_m']} / {u['water_level_post_m']}"]
                for u in units
            ],
            export_params={"dataset": "units", "state": st_name, "district": dist_name, "category": parsed.category},
        )
        provenance.append(units[0]["source_label"])
        citations.append(Citation(title=units[0]["source_label"], source_type=units[0]["source_type"], year=2025))
        follow_ups = [
            f"Conservation recommendations for {units[0]['category']} units",
            f"Overview of {units[0]['state_name']}",
            "India groundwater overview 2025",
        ]
        return {"answer": answer, "charts": charts, "table": table, "citations": citations, "provenance": provenance, "follow_ups": follow_ups, "metrics": {"Matched Units": len(units), "Peak SoE": f"{units[0]['soe_pct']}%"}, "last_state": st_name or units[0]["state_name"]}

    if intent == "conservation_advice":
        aquifer = ""
        st_name = parsed.states[0] if parsed.states else ""
        category = parsed.category or "Over-Exploited"
        if st_name:
            st = get_state_status(st_name, 2025)
            if st["found"]:
                aquifer = st["state"]["aquifer_type"]
                if not parsed.category:
                    category = st["state"]["category"]
        rec = get_conservation_recommendations(category, aquifer)
        heading = f"### Technical & Policy Recommendations — {st_name + ' · ' if st_name else ''}{rec['category']} Category"
        lines = [heading]
        for idx, action in enumerate(rec["actions"], 1):
            lines.append(f"{idx}. {action}")
        if rec["aquifer_note"]:
            lines.append(f"\n**Aquifer-Specific Note ({rec['aquifer_type']}):** {rec['aquifer_note']}")
        kb_hits = search_groundwater_knowledge("artificial recharge atal bhujal jal shakti cgwa", top_k=2)
        for h in kb_hits:
            citations.append(Citation(title=h["title"], source_type=h["source_type"], excerpt=h["content"][:200] + "...", year=h["year"]))
        provenance.append("CGWB / Ministry of Jal Shakti Technical Reference Corpus")
        return {"answer": "\n".join(lines), "charts": [], "table": None, "citations": citations, "provenance": provenance, "follow_ups": ["Explain CGWA NOC guidelines", "What is Atal Bhujal Yojana?", "India groundwater overview 2025"], "metrics": None, "last_state": st_name or None}

    # policy_methodology or fallback_rag
    hits = search_groundwater_knowledge(parsed.raw, top_k=3)
    if hits:
        lines = [f"### {hits[0]['title']}", hits[0]["content"]]
        if len(hits) > 1:
            lines.append("\n**Related Technical Context:**")
            for h in hits[1:]:
                lines.append(f"- **{h['title']}:** {h['content']}")
        for h in hits:
            citations.append(Citation(title=h["title"], source_type=h["source_type"], excerpt=h["content"][:220] + "...", year=h["year"]))
        provenance.append("Curated CGWB / INGRES Knowledge Base (BM25 RAG)")
        return {
            "answer": "\n".join(lines),
            "charts": [],
            "table": None,
            "citations": citations,
            "provenance": provenance,
            "follow_ups": [
                "India groundwater overview 2025",
                "Top 5 over-exploited states",
                "Compare Punjab, Haryana and Rajasthan",
                "Show over-exploited blocks in Ludhiana",
            ],
            "metrics": None,
            "last_state": last_state,
        }

    return {
        "answer": (
            "I could not match that directly to a groundwater dataset or knowledge record. "
            "Try asking about national totals, state comparisons, historical trends (2020–2025), "
            "block/taluk status, GEC-2015 methodology, or CGWA NOC guidelines."
        ),
        "charts": [],
        "table": None,
        "citations": [],
        "provenance": [],
        "follow_ups": [
            "India groundwater overview 2025",
            "Compare Punjab, Haryana and Rajasthan",
            "Explain GEC-2015 methodology",
        ],
        "metrics": None,
        "last_state": last_state,
    }


def process_chat(message: str, session_id: str, user_role: str) -> ChatResponse:
    last_state = _extract_last_state(session_id)
    history = _get_recent_history(session_id)
    parsed = parse_query(message, last_state=last_state)

    _save_turn(session_id, "user", message, user_role)

    local_payload = _build_local_payload(parsed, user_role)
    answer = local_payload["answer"]
    engine_mode = "local"
    model_name: str | None = None

    # Upgrade narrative synthesis with Gemini when configured (keeping verified charts/tables/citations!)
    if settings.gemini_configured:
        gemini_text = generate_with_gemini(
            message=message,
            user_role=user_role,
            history=history,
            fallback_context=local_payload["answer"],
        )
        if gemini_text:
            answer = gemini_text
            engine_mode = "gemini"
            model_name = settings.gemini_model

    response = ChatResponse(
        session_id=session_id,
        answer=answer,
        intent=parsed.intent,
        engine_mode=engine_mode,
        model_name=model_name,
        provenance=local_payload["provenance"],
        charts=local_payload["charts"],
        table=local_payload["table"],
        citations=local_payload["citations"],
        follow_ups=local_payload["follow_ups"],
        metrics=local_payload["metrics"],
    )

    _save_turn(
        session_id,
        "assistant",
        response.answer,
        user_role,
        engine_mode=engine_mode,
        payload={
            "last_state": local_payload.get("last_state"),
            "intent": response.intent,
            "charts": [c.model_dump() for c in response.charts],
            "table": response.table.model_dump() if response.table else None,
            "citations": [c.model_dump() for c in response.citations],
            "provenance": response.provenance,
            "follow_ups": response.follow_ups,
            "metrics": response.metrics,
        },
    )
    return response
