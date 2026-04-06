from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.entities import (
    AssessmentItem,
    EventLog,
    Framework,
    FrameworkVersion,
    ImportJob,
    LearnerSkillState,
    RecommendationDecision,
    Resource,
    Skill,
    SkillEdge,
    SkillItemMapping,
    SkillResourceMapping,
)
from app.schemas import common as s
from app.services.diagnostics import run_graph_diagnostics
from app.services.imports import commit_import, validate_import
from app.services.learner_state import update_state_from_event
from app.services.policy import recommend_next

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/frameworks", response_model=s.FrameworkRead)
def create_framework(payload: s.FrameworkCreate, db: Session = Depends(get_db)):
    obj = Framework(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/frameworks", response_model=list[s.FrameworkRead])
def list_frameworks(db: Session = Depends(get_db)):
    return db.scalars(select(Framework)).all()


@router.get("/frameworks/{framework_id}", response_model=s.FrameworkRead)
def get_framework(framework_id: str, db: Session = Depends(get_db)):
    obj = db.get(Framework, framework_id)
    if not obj:
        raise HTTPException(404)
    return obj


@router.post("/frameworks/{framework_id}/versions", response_model=s.FrameworkVersionRead)
def create_framework_version(framework_id: str, payload: s.FrameworkVersionCreate, db: Session = Depends(get_db)):
    obj = FrameworkVersion(framework_id=framework_id, version_label=payload.version_label)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/framework-versions/{version_id}", response_model=s.FrameworkVersionRead)
def get_framework_version(version_id: str, db: Session = Depends(get_db)):
    obj = db.get(FrameworkVersion, version_id)
    if not obj:
        raise HTTPException(404)
    return obj


@router.post("/framework-versions/{version_id}/publish", response_model=s.FrameworkVersionRead)
def publish_framework_version(version_id: str, db: Session = Depends(get_db)):
    obj = db.get(FrameworkVersion, version_id)
    if not obj:
        raise HTTPException(404)
    obj.status = "published"
    obj.published_at = datetime.utcnow()
    db.commit()
    db.refresh(obj)
    return obj


@router.post("/framework-versions/{version_id}/clone", response_model=s.FrameworkVersionRead)
def clone_framework_version(version_id: str, db: Session = Depends(get_db)):
    src = db.get(FrameworkVersion, version_id)
    if not src:
        raise HTTPException(404)
    clone = FrameworkVersion(
        framework_id=src.framework_id,
        version_label=f"{src.version_label}-clone",
        status="draft",
        graph_version=src.graph_version + 1,
    )
    db.add(clone)
    db.flush()
    src_skills = db.scalars(select(Skill).where(Skill.framework_version_id == version_id)).all()
    id_map = {}
    for sk in src_skills:
        new_skill = Skill(
            framework_id=sk.framework_id,
            framework_version_id=clone.id,
            external_ref=sk.external_ref,
            title=sk.title,
            description=sk.description,
            skill_type=sk.skill_type,
            granularity=sk.granularity,
            level_band=sk.level_band,
            observable_evidence=sk.observable_evidence,
            status=sk.status,
            version=sk.version,
        )
        db.add(new_skill)
        db.flush()
        id_map[sk.id] = new_skill.id
    for edge in db.scalars(select(SkillEdge).where(SkillEdge.from_skill_id.in_(id_map.keys()))).all():
        if edge.to_skill_id in id_map:
            db.add(
                SkillEdge(
                    from_skill_id=id_map[edge.from_skill_id],
                    to_skill_id=id_map[edge.to_skill_id],
                    layer=edge.layer,
                    relation_type=edge.relation_type,
                    strength=edge.strength,
                    constraint_level=edge.constraint_level,
                    confidence=edge.confidence,
                    source_type=edge.source_type,
                )
            )
    db.commit()
    db.refresh(clone)
    return clone


@router.post("/skills", response_model=s.SkillRead)
def create_skill(payload: s.SkillCreate, db: Session = Depends(get_db)):
    obj = Skill(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/skills", response_model=list[s.SkillRead])
def list_skills(framework_version_id: str | None = None, q: str | None = None, db: Session = Depends(get_db)):
    stmt = select(Skill)
    if framework_version_id:
        stmt = stmt.where(Skill.framework_version_id == framework_version_id)
    if q:
        stmt = stmt.where(or_(Skill.title.ilike(f"%{q}%"), Skill.external_ref.ilike(f"%{q}%"), Skill.id == q))
    return db.scalars(stmt.limit(500)).all()


@router.get("/skills/{skill_id}", response_model=s.SkillRead)
def get_skill(skill_id: str, db: Session = Depends(get_db)):
    obj = db.get(Skill, skill_id)
    if not obj:
        raise HTTPException(404)
    return obj


@router.patch("/skills/{skill_id}", response_model=s.SkillRead)
def patch_skill(skill_id: str, payload: s.SkillPatch, db: Session = Depends(get_db)):
    obj = db.get(Skill, skill_id)
    if not obj:
        raise HTTPException(404)
    for k, v in payload.model_dump(exclude_none=True).items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.post("/skill-edges")
def create_edge(payload: s.SkillEdgeCreate, db: Session = Depends(get_db)):
    obj = SkillEdge(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/skill-edges")
def list_edges(skill_id: str | None = None, db: Session = Depends(get_db)):
    stmt = select(SkillEdge)
    if skill_id:
        stmt = stmt.where(or_(SkillEdge.from_skill_id == skill_id, SkillEdge.to_skill_id == skill_id))
    return db.scalars(stmt.limit(1000)).all()


@router.patch("/skill-edges/{edge_id}")
def patch_edge(edge_id: str, payload: s.SkillEdgePatch, db: Session = Depends(get_db)):
    obj = db.get(SkillEdge, edge_id)
    if not obj:
        raise HTTPException(404)
    for k, v in payload.model_dump(exclude_none=True).items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.post("/resources")
def create_resource(payload: s.ResourceCreate, db: Session = Depends(get_db)):
    obj = Resource(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.post("/assessment-items")
def create_item(payload: s.AssessmentItemCreate, db: Session = Depends(get_db)):
    obj = AssessmentItem(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.post("/skill-resource-mappings")
def create_skill_resource_mapping(payload: s.SkillResourceMappingCreate, db: Session = Depends(get_db)):
    obj = SkillResourceMapping(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.post("/skill-item-mappings")
def create_skill_item_mapping(payload: s.SkillItemMappingCreate, db: Session = Depends(get_db)):
    obj = SkillItemMapping(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.post("/imports")
def create_import(payload: s.ImportCreate, db: Session = Depends(get_db)):
    obj = ImportJob(
        framework_id=payload.framework_id,
        source_type=payload.source_type,
        raw_payload=payload.payload,
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.post("/imports/{import_id}/validate")
def validate_import_endpoint(import_id: str, db: Session = Depends(get_db)):
    obj = db.get(ImportJob, import_id)
    if not obj:
        raise HTTPException(404)
    report = validate_import(obj)
    obj.validation_report = report
    obj.status = "validated" if not report["errors"] else "invalid"
    db.commit()
    return report


@router.post("/imports/{import_id}/commit")
def commit_import_endpoint(import_id: str, framework_version_id: str, db: Session = Depends(get_db)):
    obj = db.get(ImportJob, import_id)
    if not obj:
        raise HTTPException(404)
    if obj.validation_report and obj.validation_report.get("errors"):
        raise HTTPException(400, "Import has validation errors")
    commit_import(db, obj, framework_version_id)
    obj.status = "committed"
    db.commit()
    return {"status": "committed", "import_id": import_id, "framework_version_id": framework_version_id}


@router.get("/graph-diagnostics")
def get_diagnostics(framework_version_id: str, db: Session = Depends(get_db)):
    from app.models.entities import ReviewTask

    return db.scalars(select(ReviewTask).where(ReviewTask.framework_version_id == framework_version_id)).all()


@router.post("/graph-diagnostics/run")
def run_diagnostics(framework_version_id: str, db: Session = Depends(get_db)):
    issues = run_graph_diagnostics(db, framework_version_id)
    db.commit()
    return {"issues": issues, "count": len(issues)}


@router.post("/events")
def ingest_event(payload: s.EventCreate, db: Session = Depends(get_db)):
    obj = EventLog(**payload.model_dump(exclude_none=True))
    db.add(obj)
    db.flush()
    update_state_from_event(db, obj)
    db.commit()
    return {"event_id": obj.event_id}


@router.get("/learners/{learner_id}/skills")
def learner_skills(learner_id: str, db: Session = Depends(get_db)):
    return db.scalars(select(LearnerSkillState).where(LearnerSkillState.learner_id == learner_id)).all()


@router.post("/recommendations/next", response_model=s.RecommendationRead)
def next_recommendation(payload: s.RecommendationRequest, db: Session = Depends(get_db)):
    decision = recommend_next(db, payload.learner_id, payload.framework_version_id, payload.time_budget_minutes)
    db.commit()
    db.refresh(decision)
    return decision


@router.get("/recommendations/{decision_id}", response_model=s.RecommendationRead)
def get_recommendation(decision_id: str, db: Session = Depends(get_db)):
    obj = db.get(RecommendationDecision, decision_id)
    if not obj:
        raise HTTPException(404)
    return obj
