from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class FrameworkCreate(BaseModel):
    name: str
    description: Optional[str] = None


class FrameworkRead(FrameworkCreate):
    id: str
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FrameworkVersionCreate(BaseModel):
    version_label: str


class FrameworkVersionRead(BaseModel):
    id: str
    framework_id: str
    version_label: str
    status: str
    graph_version: int

    class Config:
        from_attributes = True


class SkillCreate(BaseModel):
    framework_id: str
    framework_version_id: str
    external_ref: Optional[str] = None
    title: str
    description: Optional[str] = None
    skill_type: str
    granularity: str
    level_band: Optional[str] = None
    observable_evidence: Optional[str] = None


class SkillPatch(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


class SkillRead(BaseModel):
    id: str
    framework_id: str
    framework_version_id: str
    title: str
    status: str
    skill_type: str
    granularity: str

    class Config:
        from_attributes = True


class SkillEdgeCreate(BaseModel):
    from_skill_id: str
    to_skill_id: str
    layer: str
    relation_type: str
    strength: float = 1.0
    constraint_level: str = "soft"
    confidence: float = 0.8


class SkillEdgePatch(BaseModel):
    relation_type: Optional[str] = None
    layer: Optional[str] = None
    strength: Optional[float] = None
    constraint_level: Optional[str] = None
    status: Optional[str] = None


class ResourceCreate(BaseModel):
    framework_version_id: str
    title: str
    content_type: str
    difficulty: int = 1
    uri: Optional[str] = None


class AssessmentItemCreate(BaseModel):
    framework_version_id: str
    prompt: str
    item_type: str = "mcq"
    difficulty: int = 1


class SkillResourceMappingCreate(BaseModel):
    skill_id: str
    resource_id: str
    role: str
    priority: int = 1


class SkillItemMappingCreate(BaseModel):
    skill_id: str
    assessment_item_id: str
    role: str
    priority: int = 1


class ImportCreate(BaseModel):
    framework_id: Optional[str] = None
    source_type: str = "json"
    payload: dict[str, Any]


class EventCreate(BaseModel):
    event_type: str
    ts: Optional[datetime] = None
    learner_id: Optional[str] = None
    session_id: Optional[str] = None
    framework_version_id: Optional[str] = None
    content_id: Optional[str] = None
    content_type: Optional[str] = None
    primary_skill_id: Optional[str] = None
    secondary_skill_ids: Optional[list[str]] = None
    attempt_no: Optional[int] = None
    correct: Optional[bool] = None
    score: Optional[float] = None
    latency_ms: Optional[int] = None
    hint_used: Optional[bool] = None
    policy_reason: Optional[dict[str, Any]] = None
    model_version: Optional[str] = None
    graph_version: Optional[str] = None
    payload: dict[str, Any] = Field(default_factory=dict)


class RecommendationRequest(BaseModel):
    learner_id: str
    framework_version_id: str
    time_budget_minutes: int = 15


class RecommendationRead(BaseModel):
    id: str
    learner_id: str
    chosen_skill_id: str
    chosen_action_type: str
    selected_content_id: Optional[str] = None
    selected_content_type: Optional[str] = None
    reason_trace: dict[str, Any]

    class Config:
        from_attributes = True
