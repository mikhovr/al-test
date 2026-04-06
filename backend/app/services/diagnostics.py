from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import ReviewTask, Skill, SkillEdge, SkillItemMapping, SkillResourceMapping


def run_graph_diagnostics(db: Session, framework_version_id: str) -> list[dict]:
    skills = db.scalars(select(Skill).where(Skill.framework_version_id == framework_version_id)).all()
    skill_ids = {s.id for s in skills}
    edges = db.scalars(select(SkillEdge).where(SkillEdge.from_skill_id.in_(skill_ids))).all() if skill_ids else []

    inbound = {sid: 0 for sid in skill_ids}
    outbound = {sid: 0 for sid in skill_ids}
    for edge in edges:
        outbound[edge.from_skill_id] = outbound.get(edge.from_skill_id, 0) + 1
        inbound[edge.to_skill_id] = inbound.get(edge.to_skill_id, 0) + 1

    issues: list[dict] = []
    for sid in skill_ids:
        if inbound.get(sid, 0) == 0 and outbound.get(sid, 0) == 0:
            issues.append({"type": "orphan_skill", "skill_id": sid, "severity": "warning"})

    for sid in skill_ids:
        has_teach = db.scalar(select(SkillResourceMapping.id).where(SkillResourceMapping.skill_id == sid, SkillResourceMapping.role == "teaches"))
        has_assess = db.scalar(select(SkillItemMapping.id).where(SkillItemMapping.skill_id == sid, SkillItemMapping.role.in_(["assesses", "diagnoses"])))
        if not has_teach:
            issues.append({"type": "missing_teaching_coverage", "skill_id": sid, "severity": "warning"})
        if not has_assess:
            issues.append({"type": "missing_assessment_coverage", "skill_id": sid, "severity": "warning"})

    for issue in issues:
        db.add(
            ReviewTask(
                framework_version_id=framework_version_id,
                task_type=issue["type"],
                severity=issue["severity"],
                details=issue,
            )
        )
    db.flush()
    return issues
