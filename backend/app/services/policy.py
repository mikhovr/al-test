from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.entities import (
    LearnerSkillState,
    RecommendationDecision,
    Skill,
    SkillEdge,
    SkillItemMapping,
    SkillResourceMapping,
)


MASTERY_GATE = 0.75


def recommend_next(db: Session, learner_id: str, framework_version_id: str, time_budget_minutes: int):
    skills = db.scalars(select(Skill).where(Skill.framework_version_id == framework_version_id)).all()
    states = {
        s.skill_id: s
        for s in db.scalars(select(LearnerSkillState).where(LearnerSkillState.learner_id == learner_id)).all()
    }
    prereq_edges = db.scalars(
        select(SkillEdge).where(
            SkillEdge.layer == "learning", SkillEdge.relation_type == "prerequisite_of"
        )
    ).all()
    prereq_map: dict[str, list[SkillEdge]] = {}
    for edge in prereq_edges:
        prereq_map.setdefault(edge.to_skill_id, []).append(edge)

    candidates = []
    blocked = []
    for skill in skills:
        st = states.get(skill.id)
        mastered = st and st.mastery_score >= MASTERY_GATE
        if mastered:
            continue
        prereqs = prereq_map.get(skill.id, [])
        unmet = []
        for edge in prereqs:
            src = states.get(edge.from_skill_id)
            if (not src or src.mastery_score < MASTERY_GATE) and edge.constraint_level == "hard":
                unmet.append(edge.from_skill_id)
        if unmet:
            blocked.append({"skill_id": skill.id, "reason": "hard_prereqs_unmet", "unmet": unmet})
            continue

        has_content = bool(
            db.scalar(select(SkillResourceMapping.id).where(SkillResourceMapping.skill_id == skill.id))
            or db.scalar(select(SkillItemMapping.id).where(SkillItemMapping.skill_id == skill.id))
        )
        if not has_content:
            blocked.append({"skill_id": skill.id, "reason": "no_content"})
            continue
        score = st.mastery_score if st else 0.0
        candidates.append((skill, score))

    candidates.sort(key=lambda x: x[1])
    chosen_skill = candidates[0][0] if candidates else (skills[0] if skills else None)
    if not chosen_skill:
        raise ValueError("No skills in framework version")

    st = states.get(chosen_skill.id)
    mastery = st.mastery_score if st else 0.0
    if mastery < 0.25:
        action = "teach"
        role = "teaches"
    elif mastery < 0.6:
        action = "practice"
        role = "reinforces"
    else:
        action = "advance"
        role = "assesses"

    resource = db.scalar(
        select(SkillResourceMapping).where(
            SkillResourceMapping.skill_id == chosen_skill.id,
            SkillResourceMapping.role == role,
            SkillResourceMapping.active.is_(True),
        )
    )
    item = db.scalar(
        select(SkillItemMapping).where(
            SkillItemMapping.skill_id == chosen_skill.id,
            SkillItemMapping.role.in_(["assesses", "diagnoses"]),
            SkillItemMapping.active.is_(True),
        )
    )

    selected_content_id = resource.resource_id if resource else (item.assessment_item_id if item else None)
    selected_content_type = "resource" if resource else ("assessment_item" if item else None)

    reason_trace = {
        "candidate_skills": [s.id for s, _ in candidates],
        "blocked_skills": blocked,
        "chosen_skill": chosen_skill.id,
        "action_type": action,
        "content_selection_role": role,
        "time_budget_minutes": time_budget_minutes,
        "policy_version": settings.policy_engine_version,
    }

    decision = RecommendationDecision(
        learner_id=learner_id,
        framework_version_id=framework_version_id,
        chosen_skill_id=chosen_skill.id,
        chosen_action_type=action,
        selected_content_id=selected_content_id,
        selected_content_type=selected_content_type,
        reason_trace=reason_trace,
        policy_engine_version=settings.policy_engine_version,
    )
    db.add(decision)
    db.flush()
    return decision
