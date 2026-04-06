from sqlalchemy.orm import Session

from app.models.entities import FrameworkVersion, ImportJob, Skill, SkillEdge


def validate_import(job: ImportJob) -> dict:
    payload = job.raw_payload or {}
    skills = payload.get("skills", [])
    edges = payload.get("edges", [])
    errors = []
    warnings = []
    ids = {s.get("id") for s in skills if s.get("id")}
    for s in skills:
        if not s.get("title"):
            errors.append("Skill missing title")
    for e in edges:
        if e.get("from_skill_id") not in ids or e.get("to_skill_id") not in ids:
            errors.append("Edge references unknown skill")
    if len(skills) < 5:
        warnings.append("Small skill set; verify intended scope")

    return {"errors": errors, "warnings": warnings, "skill_count": len(skills), "edge_count": len(edges)}


def commit_import(db: Session, job: ImportJob, framework_version_id: str):
    payload = job.raw_payload
    version = db.get(FrameworkVersion, framework_version_id)
    for s in payload.get("skills", []):
        db.add(
            Skill(
                id=s.get("id"),
                framework_id=version.framework_id,
                framework_version_id=framework_version_id,
                external_ref=s.get("external_ref"),
                title=s["title"],
                description=s.get("description"),
                skill_type=s.get("skill_type", "concept"),
                granularity=s.get("granularity", "atomic"),
                level_band=s.get("level_band"),
                observable_evidence=s.get("observable_evidence"),
            )
        )
    for e in payload.get("edges", []):
        db.add(
            SkillEdge(
                from_skill_id=e["from_skill_id"],
                to_skill_id=e["to_skill_id"],
                layer=e.get("layer", "learning"),
                relation_type=e.get("relation_type", "prerequisite_of"),
                constraint_level=e.get("constraint_level", "soft"),
                strength=e.get("strength", 1.0),
                confidence=e.get("confidence", 0.8),
            )
        )
