from __future__ import annotations

import csv
import io
import json
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from .config import settings
from .db import classify_soe, db_session, init_db, query_all, query_one
from .kb_corpus import KB_DOCUMENTS
from .orchestrator import process_chat
from .rag import retriever
from .schemas import ChatRequest, ChatResponse, GeminiKeyRequest
from .seed_data import seed_database


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    seed_database()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "AI-Driven Virtual Assistant API for INGRES (India-Groundwater Resource Estimation System, "
        "CGWB / IIT Hyderabad, Ministry of Jal Shakti). Designed for Researchers & Government Officials."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> dict[str, Any]:
    nat_count = (query_one("SELECT COUNT(*) AS c FROM national_summary") or {"c": 0})["c"]
    state_count = (query_one("SELECT COUNT(DISTINCT state_name) AS c FROM state_assessments") or {"c": 0})["c"]
    unit_count = (query_one("SELECT COUNT(*) AS c FROM block_assessments") or {"c": 0})["c"]
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
        "engine_mode": "gemini" if settings.gemini_configured else "local",
        "gemini_configured": settings.gemini_configured,
        "gemini_model": settings.gemini_model,
        "language": "en",
        "audience": ["researcher", "government"],
        "db_counts": {
            "national_years": nat_count,
            "states": state_count,
            "assessment_units": unit_count,
            "kb_docs": len(KB_DOCUMENTS),
        },
    }


@app.post("/api/config/gemini")
def configure_gemini(req: GeminiKeyRequest) -> dict[str, Any]:
    """Set or clear the runtime Gemini API key (in-memory only; use backend/.env to persist)."""
    settings.set_runtime_gemini_key(req.api_key)
    if req.model and req.model.strip():
        settings.gemini_model = req.model.strip()
    return {
        "gemini_configured": settings.gemini_configured,
        "engine_mode": "gemini" if settings.gemini_configured else "local",
        "gemini_model": settings.gemini_model,
    }


@app.post("/api/chat", response_model=ChatResponse)
def chat_endpoint(req: ChatRequest) -> ChatResponse:
    text = req.message.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    return process_chat(text, req.session_id, req.user_role)


@app.get("/api/history/{session_id}")
def get_history(session_id: str) -> dict[str, Any]:
    rows = query_all(
        "SELECT id, role, content, user_role, engine_mode, payload_json, created_at "
        "FROM chat_history WHERE session_id = ? ORDER BY id ASC",
        (session_id,),
    )
    messages: list[dict[str, Any]] = []
    for r in rows:
        payload = json.loads(r["payload_json"]) if r.get("payload_json") else {}
        messages.append(
            {
                "id": r["id"],
                "role": r["role"],
                "content": r["content"],
                "user_role": r["user_role"],
                "engine_mode": r["engine_mode"],
                "created_at": r["created_at"],
                **payload,
            }
        )
    return {"session_id": session_id, "messages": messages}


@app.delete("/api/history/{session_id}")
def clear_history(session_id: str) -> dict[str, Any]:
    with db_session() as conn:
        cur = conn.execute("DELETE FROM chat_history WHERE session_id = ?", (session_id,))
    return {"session_id": session_id, "deleted": cur.rowcount}


@app.get("/api/overview")
def national_overview(year: int = Query(default=2025)) -> dict[str, Any]:
    current = query_one("SELECT * FROM national_summary WHERE year = ?", (year,))
    if not current:
        current = query_one("SELECT * FROM national_summary ORDER BY year DESC LIMIT 1")
    history = query_all("SELECT * FROM national_summary ORDER BY year ASC")
    return {"current": current, "history": history}


@app.get("/api/states")
def list_states(
    year: int = Query(default=2025),
    region: str = Query(default=""),
    category: str = Query(default=""),
) -> dict[str, Any]:
    clauses = ["year = ?"]
    params: list[Any] = [year]
    if region.strip():
        clauses.append("LOWER(region) = LOWER(?)")
        params.append(region.strip())
    if category.strip():
        clauses.append("LOWER(category) = LOWER(?)")
        params.append(category.strip())
    rows = query_all(
        f"SELECT * FROM state_assessments WHERE {' AND '.join(clauses)} ORDER BY soe_pct DESC",
        tuple(params),
    )
    return {"year": year, "count": len(rows), "states": rows}


@app.get("/api/states/{state_name}")
def state_detail(state_name: str, year: int = Query(default=2025)) -> dict[str, Any]:
    st = query_one(
        "SELECT * FROM state_assessments WHERE LOWER(state_name) = LOWER(?) AND year = ?",
        (state_name.strip(), year),
    )
    if not st:
        raise HTTPException(status_code=404, detail=f"State '{state_name}' not found for year {year}.")
    trend = query_all(
        "SELECT * FROM state_assessments WHERE LOWER(state_name) = LOWER(?) ORDER BY year ASC",
        (st["state_name"],),
    )
    units = query_all(
        "SELECT * FROM block_assessments WHERE LOWER(state_name) = LOWER(?) ORDER BY soe_pct DESC",
        (st["state_name"],),
    )
    return {"state": st, "trend": trend, "units": units}


@app.get("/api/units")
def list_units(
    state: str = Query(default=""),
    district: str = Query(default=""),
    category: str = Query(default=""),
    year: int = Query(default=2025),
    search: str = Query(default=""),
    limit: int = Query(default=100, ge=1, le=500),
) -> dict[str, Any]:
    clauses = ["year = ?"]
    params: list[Any] = [year]
    if state.strip():
        clauses.append("LOWER(state_name) = LOWER(?)")
        params.append(state.strip())
    if district.strip():
        clauses.append("LOWER(district_name) LIKE LOWER(?)")
        params.append(f"%{district.strip()}%")
    if category.strip():
        clauses.append("LOWER(category) = LOWER(?)")
        params.append(category.strip())
    if search.strip():
        q = f"%{search.strip()}%"
        clauses.append("(LOWER(unit_name) LIKE LOWER(?) OR LOWER(district_name) LIKE LOWER(?) OR LOWER(state_name) LIKE LOWER(?))")
        params.extend([q, q, q])
    params.append(limit)
    rows = query_all(
        f"SELECT * FROM block_assessments WHERE {' AND '.join(clauses)} ORDER BY soe_pct DESC LIMIT ?",
        tuple(params),
    )
    return {"year": year, "count": len(rows), "units": rows}


@app.get("/api/knowledge")
def get_knowledge(q: str = Query(default="")) -> dict[str, Any]:
    if q.strip():
        hits = retriever.search(q, top_k=5)
        return {"query": q, "documents": hits}
    return {"query": "", "documents": KB_DOCUMENTS}


@app.get("/api/export/csv")
def export_csv(
    dataset: str = Query(default="states"),
    year: int = Query(default=2025),
    state: str = Query(default=""),
    district: str = Query(default=""),
    category: str = Query(default=""),
) -> StreamingResponse:
    buf = io.StringIO()
    writer = csv.writer(buf)

    if dataset == "units":
        clauses = ["year = ?"]
        params: list[Any] = [year]
        if state.strip():
            clauses.append("LOWER(state_name) = LOWER(?)")
            params.append(state.strip())
        if district.strip():
            clauses.append("LOWER(district_name) LIKE LOWER(?)")
            params.append(f"%{district.strip()}%")
        if category.strip():
            clauses.append("LOWER(category) = LOWER(?)")
            params.append(category.strip())
        rows = query_all(
            f"SELECT state_name, district_name, unit_name, unit_type, year, recharge_ham, extractable_ham, "
            f"extraction_ham, soe_pct, category, rainfall_mm, water_level_pre_m, water_level_post_m, "
            f"aquifer_type, source_type FROM block_assessments WHERE {' AND '.join(clauses)} ORDER BY state_name, soe_pct DESC",
            tuple(params),
        )
        headers = [
            "state_name", "district_name", "unit_name", "unit_type", "year",
            "recharge_ham", "extractable_ham", "extraction_ham", "soe_pct", "category",
            "rainfall_mm", "water_level_pre_m", "water_level_post_m", "aquifer_type", "source_type",
        ]
        filename = f"ingres_units_{year}.csv"
    else:
        rows = query_all(
            "SELECT state_name, state_code, region, year, recharge_bcm, extractable_bcm, extraction_bcm, "
            "irrigation_pct, domestic_pct, industrial_pct, soe_pct, category, total_units, safe_units, "
            "semi_critical_units, critical_units, over_exploited_units, saline_units, aquifer_type, source_type "
            "FROM state_assessments WHERE year = ? ORDER BY soe_pct DESC",
            (year,),
        )
        headers = [
            "state_name", "state_code", "region", "year", "recharge_bcm", "extractable_bcm", "extraction_bcm",
            "irrigation_pct", "domestic_pct", "industrial_pct", "soe_pct", "category", "total_units",
            "safe_units", "semi_critical_units", "critical_units", "over_exploited_units", "saline_units",
            "aquifer_type", "source_type",
        ]
        filename = f"ingres_states_{year}.csv"

    writer.writerow(headers)
    for r in rows:
        writer.writerow([r.get(h, "") for h in headers])

    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/api/export/template")
def export_template() -> StreamingResponse:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "state_name", "district_name", "unit_name", "unit_type", "year",
        "recharge_ham", "extractable_ham", "extraction_ham",
        "rainfall_mm", "water_level_pre_m", "water_level_post_m", "aquifer_type", "is_saline",
    ])
    writer.writerow([
        "Tamil Nadu", "Erode", "Gobichettipalayam", "Block", "2025",
        "11200", "10080", "8450", "815", "11.2", "8.4", "Hard Rock", "false",
    ])
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="ingres_import_template.csv"'},
    )


@app.post("/api/import/csv")
async def import_csv(file: UploadFile = File(...)) -> dict[str, Any]:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a valid .csv file.")

    raw = await file.read()
    try:
        decoded = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="CSV must be UTF-8 encoded.") from exc

    reader = csv.DictReader(io.StringIO(decoded))
    required = {"state_name", "district_name", "unit_name", "year", "recharge_ham", "extractable_ham", "extraction_ham"}
    if not reader.fieldnames or not required.issubset({f.strip() for f in reader.fieldnames}):
        missing = sorted(required - {f.strip() for f in (reader.fieldnames or [])})
        raise HTTPException(status_code=400, detail=f"Missing required CSV columns: {', '.join(missing)}")

    imported = 0
    errors: list[str] = []

    with db_session() as conn:
        for idx, row in enumerate(reader, start=2):
            try:
                state_name = (row.get("state_name") or "").strip()
                district_name = (row.get("district_name") or "").strip()
                unit_name = (row.get("unit_name") or "").strip()
                unit_type = (row.get("unit_type") or "Block").strip()
                year = int((row.get("year") or "2025").strip())
                recharge = float((row.get("recharge_ham") or "0").strip())
                extractable = float((row.get("extractable_ham") or "0").strip())
                extraction = float((row.get("extraction_ham") or "0").strip())
                if not state_name or not district_name or not unit_name or extractable <= 0:
                    errors.append(f"Row {idx}: invalid identity fields or non-positive extractable_ham.")
                    continue
                soe = round((extraction / extractable) * 100.0, 2)
                is_saline = str(row.get("is_saline", "")).strip().lower() in ("true", "1", "yes", "saline")
                category = classify_soe(soe, is_saline=is_saline)
                rainfall = float(row["rainfall_mm"]) if (row.get("rainfall_mm") or "").strip() else None
                pre_m = float(row["water_level_pre_m"]) if (row.get("water_level_pre_m") or "").strip() else None
                post_m = float(row["water_level_post_m"]) if (row.get("water_level_post_m") or "").strip() else None
                aquifer = (row.get("aquifer_type") or "").strip() or None

                conn.execute(
                    """
                    INSERT INTO block_assessments (
                        state_name, district_name, unit_name, unit_type, year,
                        recharge_ham, extractable_ham, extraction_ham, soe_pct,
                        category, rainfall_mm, water_level_pre_m, water_level_post_m,
                        aquifer_type, source_type, source_label
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(state_name, district_name, unit_name, year) DO UPDATE SET
                        unit_type=excluded.unit_type,
                        recharge_ham=excluded.recharge_ham,
                        extractable_ham=excluded.extractable_ham,
                        extraction_ham=excluded.extraction_ham,
                        soe_pct=excluded.soe_pct,
                        category=excluded.category,
                        rainfall_mm=excluded.rainfall_mm,
                        water_level_pre_m=excluded.water_level_pre_m,
                        water_level_post_m=excluded.water_level_post_m,
                        aquifer_type=excluded.aquifer_type,
                        source_type=excluded.source_type,
                        source_label=excluded.source_label
                    """,
                    (
                        state_name, district_name, unit_name, unit_type, year,
                        recharge, extractable, extraction, soe, category,
                        rainfall, pre_m, post_m, aquifer,
                        "user_imported", f"Imported CSV: {file.filename}",
                    ),
                )
                imported += 1
            except Exception as exc:
                errors.append(f"Row {idx}: {exc}")

    return {"filename": file.filename, "imported": imported, "errors": errors[:20]}
