"""Seed fractions/arithmetic demo data for MVP."""
from app.db.session import SessionLocal
from app.models.entities import (
    AssessmentItem,
    Framework,
    FrameworkVersion,
    Resource,
    Skill,
    SkillEdge,
    SkillItemMapping,
    SkillResourceMapping,
)

SKILLS = [
    "Number sense",
    "Equivalent fractions",
    "Compare fractions",
    "Add like fractions",
    "Add unlike fractions",
    "Subtract fractions",
    "Multiply fractions",
    "Divide fractions",
    "Mixed numbers",
    "Simplify fractions",
    "Common denominator",
    "Fraction to decimal",
    "Decimal to fraction",
    "Percent to fraction",
    "Fraction word problems",
    "Unit fractions",
    "Improper fractions",
    "Least common multiple",
    "Greatest common factor",
    "Ratio basics",
    "Proportion basics",
    "Order of operations",
    "Number line fractions",
    "Fraction estimation",
    "Fraction models",
]


def run() -> None:
    db = SessionLocal()
    fw = Framework(name="Fractions and Arithmetic", description="Demo domain")
    db.add(fw)
    db.flush()
    pub = FrameworkVersion(framework_id=fw.id, version_label="v1", status="published", graph_version=1)
    draft = FrameworkVersion(framework_id=fw.id, version_label="v2-draft", status="draft", graph_version=2)
    db.add_all([pub, draft])
    db.flush()

    skill_objs = []
    for i, title in enumerate(SKILLS):
        s = Skill(
            framework_id=fw.id,
            framework_version_id=pub.id,
            external_ref=f"FRA-{i+1:03d}",
            title=title,
            description=f"Skill for {title.lower()}",
            skill_type="concept" if i % 2 == 0 else "procedure",
            granularity="atomic",
            level_band="grades_4_6",
            observable_evidence="Learner solves aligned tasks",
            status="approved",
        )
        db.add(s)
        skill_objs.append(s)
    db.flush()

    for i in range(len(skill_objs) - 1):
        layer = ["semantic", "learning", "delivery"][i % 3]
        relation = (
            "parent_of" if layer == "semantic" else "prerequisite_of" if layer == "learning" else "remediates"
        )
        db.add(
            SkillEdge(
                from_skill_id=skill_objs[i].id,
                to_skill_id=skill_objs[i + 1].id,
                layer=layer,
                relation_type=relation,
                constraint_level="hard" if relation == "prerequisite_of" and i % 4 == 0 else "soft",
                status="approved",
            )
        )
    for i in range(12):
        db.add(
            SkillEdge(
                from_skill_id=skill_objs[i].id,
                to_skill_id=skill_objs[(i + 5) % len(skill_objs)].id,
                layer="learning",
                relation_type="recommended_before",
                constraint_level="supportive",
                status="approved",
            )
        )
    db.flush()

    for i in range(45):
        r = Resource(
            framework_version_id=pub.id,
            title=f"Resource {i+1}",
            content_type="lesson",
            difficulty=(i % 5) + 1,
            uri=f"https://example.org/resource/{i+1}",
        )
        item = AssessmentItem(
            framework_version_id=pub.id,
            prompt=f"Item prompt {i+1}",
            item_type="mcq",
            difficulty=(i % 5) + 1,
        )
        db.add_all([r, item])
        db.flush()
        skill = skill_objs[i % len(skill_objs)]
        db.add(
            SkillResourceMapping(
                skill_id=skill.id,
                resource_id=r.id,
                role=["teaches", "reinforces", "reviews", "remediates", "hint_for"][i % 5],
                priority=1,
            )
        )
        db.add(
            SkillItemMapping(
                skill_id=skill.id,
                assessment_item_id=item.id,
                role=["diagnoses", "assesses", "reviews"][i % 3],
                priority=1,
            )
        )

    db.commit()
    db.close()


if __name__ == "__main__":
    run()
