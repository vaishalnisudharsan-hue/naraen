from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field

UserRole = Literal["researcher", "government"]


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: str = Field(default="default-session", min_length=1, max_length=128)
    user_role: UserRole = Field(default="researcher")


class ChartSeries(BaseModel):
    key: str
    label: str
    color: str | None = None
    stack_id: str | None = None


class ChartSpec(BaseModel):
    id: str
    type: Literal["bar", "line", "pie", "stacked_bar", "composed"]
    title: str
    subtitle: str | None = None
    x_key: str
    unit: str | None = None
    series: list[ChartSeries]
    data: list[dict[str, Any]]


class TableSpec(BaseModel):
    title: str
    columns: list[str]
    rows: list[list[Any]]
    export_params: dict[str, Any] | None = None


class Citation(BaseModel):
    title: str
    source_type: str
    excerpt: str | None = None
    year: int | None = None


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    intent: str
    engine_mode: Literal["local", "gemini"]
    model_name: str | None = None
    provenance: list[str]
    charts: list[ChartSpec] = Field(default_factory=list)
    table: TableSpec | None = None
    citations: list[Citation] = Field(default_factory=list)
    follow_ups: list[str] = Field(default_factory=list)
    metrics: dict[str, Any] | None = None


class GeminiKeyRequest(BaseModel):
    api_key: str = Field(..., min_length=0, max_length=256)
    model: str | None = Field(default=None, max_length=128)
