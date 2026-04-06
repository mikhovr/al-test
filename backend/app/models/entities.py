from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import uuid4

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def uid() -> str:
    return str(uuid4())


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )


class Framework(Base, TimestampMixin):
    __tablename__ = "frameworks"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    name: Mapped[str] = mapped_column(String(255), unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(32), default="active")


class FrameworkVersion(Base, TimestampMixin):
    __tablename__ = "framework_versions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    framework_id: Mapped[str] = mapped_column(ForeignKey("frameworks.id"), index=True)
    version_label: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(32), default="draft")
    graph_version: Mapped[int] = mapped_column(Integer, default=1)
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime)


class Skill(Base, TimestampMixin):
    __tablename__ = "skills"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    framework_id: Mapped[str] = mapped_column(ForeignKey("frameworks.id"), index=True)
    framework_version_id: Mapped[str] = mapped_column(
        ForeignKey("framework_versions.id"), index=True
    )
    external_ref: Mapped[Optional[str]] = mapped_column(String(255), index=True)
    title: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[Optional[str]] = mapped_column(Text)
    skill_type: Mapped[str] = mapped_column(String(32))
    granularity: Mapped[str] = mapped_column(String(32))
    level_band: Mapped[Optional[str]] = mapped_column(String(64))
    observable_evidence: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(32), default="draft")
    version: Mapped[int] = mapped_column(Integer, default=1)


class SkillAlias(Base, TimestampMixin):
    __tablename__ = "skill_aliases"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id"), index=True)
    alias: Mapped[str] = mapped_column(String(255), index=True)


class SkillEdge(Base, TimestampMixin):
    __tablename__ = "skill_edges"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    from_skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id"), index=True)
    to_skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id"), index=True)
    layer: Mapped[str] = mapped_column(String(32), index=True)
    relation_type: Mapped[str] = mapped_column(String(64), index=True)
    strength: Mapped[float] = mapped_column(Float, default=1.0)
    constraint_level: Mapped[str] = mapped_column(String(32), default="soft")
    confidence: Mapped[float] = mapped_column(Float, default=0.8)
    source_type: Mapped[str] = mapped_column(String(32), default="manual")
    status: Mapped[str] = mapped_column(String(32), default="draft")
    version: Mapped[int] = mapped_column(Integer, default=1)


class Resource(Base, TimestampMixin):
    __tablename__ = "resources"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    framework_version_id: Mapped[str] = mapped_column(
        ForeignKey("framework_versions.id"), index=True
    )
    title: Mapped[str] = mapped_column(String(255))
    content_type: Mapped[str] = mapped_column(String(32))
    difficulty: Mapped[int] = mapped_column(Integer, default=1)
    uri: Mapped[Optional[str]] = mapped_column(String(1024))


class AssessmentItem(Base, TimestampMixin):
    __tablename__ = "assessment_items"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    framework_version_id: Mapped[str] = mapped_column(
        ForeignKey("framework_versions.id"), index=True
    )
    prompt: Mapped[str] = mapped_column(Text)
    item_type: Mapped[str] = mapped_column(String(64), default="mcq")
    difficulty: Mapped[int] = mapped_column(Integer, default=1)


class SkillResourceMapping(Base, TimestampMixin):
    __tablename__ = "skill_resource_mappings"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id"), index=True)
    resource_id: Mapped[str] = mapped_column(ForeignKey("resources.id"), index=True)
    role: Mapped[str] = mapped_column(String(32), index=True)
    priority: Mapped[int] = mapped_column(Integer, default=1)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class SkillItemMapping(Base, TimestampMixin):
    __tablename__ = "skill_item_mappings"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id"), index=True)
    assessment_item_id: Mapped[str] = mapped_column(
        ForeignKey("assessment_items.id"), index=True
    )
    role: Mapped[str] = mapped_column(String(32), index=True)
    priority: Mapped[int] = mapped_column(Integer, default=1)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class EvidenceRule(Base, TimestampMixin):
    __tablename__ = "evidence_rules"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    framework_version_id: Mapped[str] = mapped_column(
        ForeignKey("framework_versions.id"), index=True
    )
    name: Mapped[str] = mapped_column(String(255))
    rule_definition: Mapped[dict] = mapped_column(JSON)
    version: Mapped[int] = mapped_column(Integer, default=1)


class LearnerSkillState(Base, TimestampMixin):
    __tablename__ = "learner_skill_states"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    learner_id: Mapped[str] = mapped_column(String(128), index=True)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skills.id"), index=True)
    mastery_score: Mapped[float] = mapped_column(Float, default=0.0)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(String(32), default="unknown")
    attempts_total: Mapped[int] = mapped_column(Integer, default=0)
    correct_total: Mapped[int] = mapped_column(Integer, default=0)
    hints_total: Mapped[int] = mapped_column(Integer, default=0)
    avg_latency_ms: Mapped[float] = mapped_column(Float, default=0.0)
    last_seen_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    last_mastery_update_reason: Mapped[Optional[str]] = mapped_column(String(255))
    state_version: Mapped[str] = mapped_column(String(64), default="v1-heuristic")


class LearningSession(Base, TimestampMixin):
    __tablename__ = "learning_sessions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    learner_id: Mapped[str] = mapped_column(String(128), index=True)
    framework_version_id: Mapped[str] = mapped_column(
        ForeignKey("framework_versions.id"), index=True
    )
    status: Mapped[str] = mapped_column(String(32), default="active")
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime)


class EventLog(Base):
    __tablename__ = "event_logs"

    event_id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    event_type: Mapped[str] = mapped_column(String(64), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    learner_id: Mapped[Optional[str]] = mapped_column(String(128), index=True)
    session_id: Mapped[Optional[str]] = mapped_column(String, index=True)
    framework_version_id: Mapped[Optional[str]] = mapped_column(String, index=True)
    content_id: Mapped[Optional[str]] = mapped_column(String, index=True)
    content_type: Mapped[Optional[str]] = mapped_column(String(64))
    primary_skill_id: Mapped[Optional[str]] = mapped_column(String, index=True)
    secondary_skill_ids: Mapped[Optional[list]] = mapped_column(JSON)
    attempt_no: Mapped[Optional[int]] = mapped_column(Integer)
    correct: Mapped[Optional[bool]] = mapped_column(Boolean)
    score: Mapped[Optional[float]] = mapped_column(Float)
    latency_ms: Mapped[Optional[int]] = mapped_column(Integer)
    hint_used: Mapped[Optional[bool]] = mapped_column(Boolean)
    policy_reason: Mapped[Optional[dict]] = mapped_column(JSON)
    model_version: Mapped[Optional[str]] = mapped_column(String(64))
    graph_version: Mapped[Optional[str]] = mapped_column(String(64))
    payload: Mapped[Optional[dict]] = mapped_column(JSON)


class RecommendationDecision(Base, TimestampMixin):
    __tablename__ = "recommendation_decisions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    learner_id: Mapped[str] = mapped_column(String(128), index=True)
    framework_version_id: Mapped[str] = mapped_column(String, index=True)
    chosen_skill_id: Mapped[str] = mapped_column(String, index=True)
    chosen_action_type: Mapped[str] = mapped_column(String(64))
    selected_content_id: Mapped[Optional[str]] = mapped_column(String)
    selected_content_type: Mapped[Optional[str]] = mapped_column(String(64))
    reason_trace: Mapped[dict] = mapped_column(JSON)
    policy_engine_version: Mapped[str] = mapped_column(String(64))


class ImportJob(Base, TimestampMixin):
    __tablename__ = "import_jobs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    framework_id: Mapped[Optional[str]] = mapped_column(String, index=True)
    source_type: Mapped[str] = mapped_column(String(32), default="json")
    status: Mapped[str] = mapped_column(String(32), default="uploaded")
    raw_payload: Mapped[dict] = mapped_column(JSON)
    normalized_payload: Mapped[Optional[dict]] = mapped_column(JSON)
    validation_report: Mapped[Optional[dict]] = mapped_column(JSON)


class ReviewTask(Base, TimestampMixin):
    __tablename__ = "review_tasks"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    framework_version_id: Mapped[str] = mapped_column(String, index=True)
    task_type: Mapped[str] = mapped_column(String(64))
    severity: Mapped[str] = mapped_column(String(32), default="info")
    details: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(32), default="open")


class GraphRevision(Base, TimestampMixin):
    __tablename__ = "graph_revisions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    framework_version_id: Mapped[str] = mapped_column(String, index=True)
    revision_no: Mapped[int] = mapped_column(Integer)
    summary: Mapped[Optional[str]] = mapped_column(Text)


class GraphEditOperation(Base, TimestampMixin):
    __tablename__ = "graph_edit_operations"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=uid)
    graph_revision_id: Mapped[str] = mapped_column(String, index=True)
    operation_type: Mapped[str] = mapped_column(String(64))
    target_entity_type: Mapped[str] = mapped_column(String(64))
    target_entity_id: Mapped[str] = mapped_column(String)
    payload: Mapped[dict] = mapped_column(JSON)
