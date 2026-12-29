from __future__ import annotations

import io
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.config import settings
from app.db import init_db
from app.main import app
from app.seed_data import seed_database


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    tmp_db = tmp_path_factory.mktemp("data") / "test_ingres.db"
    settings.db_path = tmp_db
    settings.set_runtime_gemini_key("")
    init_db()
    seed_database()
    with TestClient(app) as c:
        yield c


def test_health_and_official_national_totals(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["engine_mode"] == "local"
    assert body["db_counts"]["states"] == 20

    ov = client.get("/api/overview?year=2025")
    assert ov.status_code == 200
    cur = ov.json()["current"]
    assert cur["total_recharge_bcm"] == 448.52
    assert cur["extractable_bcm"] == 407.75
    assert cur["extraction_bcm"] == 247.22
    assert cur["soe_pct"] == 60.63
    assert cur["total_units"] == 6762
    assert cur["over_exploited_units"] == 730


def test_chat_national_and_role_differentiation(client: TestClient):
    r1 = client.post("/api/chat", json={"message": "India groundwater overview 2025", "session_id": "t1", "user_role": "researcher"})
    assert r1.status_code == 200
    b1 = r1.json()
    assert b1["intent"] == "national_overview"
    assert "448.52 BCM" in b1["answer"]
    assert "Researcher Note" in b1["answer"]
    assert len(b1["charts"]) == 2

    r2 = client.post("/api/chat", json={"message": "India groundwater overview 2025", "session_id": "t2", "user_role": "government"})
    assert r2.status_code == 200
    assert "Policy Note" in r2.json()["answer"]


def test_chat_compare_and_context_carryover(client: TestClient):
    r1 = client.post("/api/chat", json={"message": "Status of Punjab in 2025", "session_id": "ctx1", "user_role": "researcher"})
    assert r1.status_code == 200
    assert "156.36" in r1.json()["answer"] or "156.3" in r1.json()["answer"]

    # Pronoun follow-up should resolve to Punjab
    r2 = client.post("/api/chat", json={"message": "What is its trend from 2020 to 2025?", "session_id": "ctx1", "user_role": "researcher"})
    assert r2.status_code == 200
    assert r2.json()["intent"] == "trend_analysis"
    assert "Punjab" in r2.json()["answer"]

    r3 = client.post("/api/chat", json={"message": "Compare Punjab, Haryana and Rajasthan", "session_id": "cmp1", "user_role": "government"})
    assert r3.status_code == 200
    assert r3.json()["intent"] == "compare_states"
    assert len(r3.json()["table"]["rows"]) == 3


def test_chat_ranking_blocks_and_rag(client: TestClient):
    rank = client.post("/api/chat", json={"message": "Top 5 over-exploited states", "session_id": "rk1", "user_role": "government"})
    assert rank.status_code == 200
    assert rank.json()["intent"] == "ranking"
    assert len(rank.json()["table"]["rows"]) == 5

    blk = client.post("/api/chat", json={"message": "Show over-exploited blocks in Ludhiana", "session_id": "bl1", "user_role": "researcher"})
    assert blk.status_code == 200
    assert blk.json()["intent"] == "block_query"
    assert "Ludhiana" in blk.json()["answer"]
    assert "illustrative_sample" in blk.json()["answer"]

    rag = client.post("/api/chat", json={"message": "Explain GEC-2015 methodology and CGWA NOC rules", "session_id": "rg1", "user_role": "researcher"})
    assert rag.status_code == 200
    assert rag.json()["intent"] == "policy_methodology"
    assert len(rag.json()["citations"]) >= 1


def test_csv_export_and_import(client: TestClient):
    exp = client.get("/api/export/csv?dataset=states&year=2025")
    assert exp.status_code == 200
    assert "Punjab" in exp.text

    csv_data = (
        "state_name,district_name,unit_name,unit_type,year,recharge_ham,extractable_ham,extraction_ham,rainfall_mm,water_level_pre_m,water_level_post_m,aquifer_type,is_saline\n"
        "Tamil Nadu,Erode,TestBlockX,Block,2025,10000,9000,9900,720,14.5,12.1,Hard Rock,false\n"
    )
    imp = client.post("/api/import/csv", files={"file": ("test_upload.csv", io.BytesIO(csv_data.encode("utf-8")), "text/csv")})
    assert imp.status_code == 200
    assert imp.json()["imported"] == 1

    units = client.get("/api/units?state=Tamil%20Nadu&district=Erode").json()
    assert units["count"] == 1
    assert units["units"][0]["unit_name"] == "TestBlockX"
    assert units["units"][0]["category"] == "Over-Exploited"
    assert units["units"][0]["source_type"] == "user_imported"
