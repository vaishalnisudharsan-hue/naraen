from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Any, Iterator

from .config import settings


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS national_summary (
    year INTEGER PRIMARY KEY,
    total_recharge_bcm REAL NOT NULL,
    extractable_bcm REAL NOT NULL,
    extraction_bcm REAL NOT NULL,
    extraction_irrigation_bcm REAL,
    extraction_domestic_bcm REAL,
    extraction_industrial_bcm REAL,
    soe_pct REAL NOT NULL,
    total_units INTEGER NOT NULL,
    safe_units INTEGER NOT NULL,
    semi_critical_units INTEGER NOT NULL,
    critical_units INTEGER NOT NULL,
    over_exploited_units INTEGER NOT NULL,
    saline_units INTEGER NOT NULL,
    source_type TEXT NOT NULL,
    source_label TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS state_assessments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state_name TEXT NOT NULL,
    state_code TEXT NOT NULL,
    region TEXT NOT NULL,
    year INTEGER NOT NULL,
    recharge_bcm REAL NOT NULL,
    extractable_bcm REAL NOT NULL,
    extraction_bcm REAL NOT NULL,
    irrigation_pct REAL NOT NULL,
    domestic_pct REAL NOT NULL,
    industrial_pct REAL NOT NULL,
    soe_pct REAL NOT NULL,
    category TEXT NOT NULL,
    total_units INTEGER NOT NULL,
    safe_units INTEGER NOT NULL,
    semi_critical_units INTEGER NOT NULL,
    critical_units INTEGER NOT NULL,
    over_exploited_units INTEGER NOT NULL,
    saline_units INTEGER NOT NULL,
    aquifer_type TEXT NOT NULL,
    source_type TEXT NOT NULL,
    source_label TEXT NOT NULL,
    UNIQUE(state_name, year)
);

CREATE TABLE IF NOT EXISTS block_assessments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state_name TEXT NOT NULL,
    district_name TEXT NOT NULL,
    unit_name TEXT NOT NULL,
    unit_type TEXT NOT NULL,
    year INTEGER NOT NULL,
    recharge_ham REAL NOT NULL,
    extractable_ham REAL NOT NULL,
    extraction_ham REAL NOT NULL,
    soe_pct REAL NOT NULL,
    category TEXT NOT NULL,
    rainfall_mm REAL,
    water_level_pre_m REAL,
    water_level_post_m REAL,
    aquifer_type TEXT,
    source_type TEXT NOT NULL,
    source_label TEXT NOT NULL,
    UNIQUE(state_name, district_name, unit_name, year)
);

CREATE TABLE IF NOT EXISTS chat_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    user_role TEXT NOT NULL,
    engine_mode TEXT,
    payload_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_state_year ON state_assessments(state_name, year);
CREATE INDEX IF NOT EXISTS idx_block_lookup ON block_assessments(state_name, district_name, category, year);
CREATE INDEX IF NOT EXISTS idx_chat_session ON chat_history(session_id, id);
"""


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(settings.db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


@contextmanager
def db_session() -> Iterator[sqlite3.Connection]:
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)
    with db_session() as conn:
        conn.executescript(SCHEMA_SQL)


def query_all(sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    with db_session() as conn:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]


def query_one(sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
    with db_session() as conn:
        row = conn.execute(sql, params).fetchone()
        return dict(row) if row else None


def classify_soe(soe_pct: float, is_saline: bool = False) -> str:
    if is_saline:
        return "Saline"
    if soe_pct > 100.0:
        return "Over-Exploited"
    if soe_pct > 90.0:
        return "Critical"
    if soe_pct > 70.0:
        return "Semi-Critical"
    return "Safe"
