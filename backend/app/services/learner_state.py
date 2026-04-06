from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.entities import EventLog, LearnerSkillState


STATUS_THRESHOLDS = [
    (0.85, "mastered"),
    (0.6, "practicing"),
    (0.3, "emerging"),
    (0.0, "unknown"),
]


def _status(score: float) -> str:
    for threshold, label in STATUS_THRESHOLDS:
        if score >= threshold:
            return label
    return "unknown"


def update_state_from_event(db: Session, event: EventLog) -> None:
    if not event.learner_id or not event.primary_skill_id:
        return

    stmt = select(LearnerSkillState).where(
        LearnerSkillState.learner_id == event.learner_id,
        LearnerSkillState.skill_id == event.primary_skill_id,
    )
    state = db.scalar(stmt)
    if not state:
        state = LearnerSkillState(
            learner_id=event.learner_id,
            skill_id=event.primary_skill_id,
            state_version=settings.learner_state_version,
        )
        db.add(state)
        db.flush()

    prev_attempts = state.attempts_total
    prev_avg = state.avg_latency_ms

    if event.event_type == "answer_submitted":
        state.attempts_total += 1
        if event.correct:
            state.correct_total += 1
            delta = 0.08 if event.hint_used else 0.13
            state.mastery_score = min(1.0, state.mastery_score + delta)
            state.confidence_score = min(1.0, state.confidence_score + (0.1 if prev_attempts > 2 else 0.06))
            state.last_mastery_update_reason = "correct_answer"
        else:
            state.confidence_score = max(0.0, state.confidence_score - 0.12)
            state.mastery_score = max(0.0, state.mastery_score - 0.05)
            state.last_mastery_update_reason = "incorrect_answer"

    if event.hint_used:
        state.hints_total += 1

    if event.latency_ms:
        state.avg_latency_ms = (
            (prev_avg * prev_attempts + event.latency_ms) / max(1, state.attempts_total)
        )

    last_seen = event.ts or datetime.now(timezone.utc)
    state.last_seen_at = last_seen

    if state.last_seen_at and state.last_seen_at < datetime.now(timezone.utc).replace(tzinfo=None):
        pass

    state.status = _status(state.mastery_score)
