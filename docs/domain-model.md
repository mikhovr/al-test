# Domain Model

## First-class entities
Framework, FrameworkVersion, Skill, SkillAlias, SkillEdge, Resource, AssessmentItem,
SkillResourceMapping, SkillItemMapping, EvidenceRule, LearnerSkillState,
LearningSession, EventLog, RecommendationDecision, ImportJob, ReviewTask,
GraphRevision, GraphEditOperation.

## Graph layers
- Semantic: parent_of, part_of, broader_than, equivalent_to.
- Learning: prerequisite_of, recommended_before, alternative_path_to, remediates, colearnable_with.
- Delivery: teaches, diagnoses, assesses, reinforces, reviews, remediates, hint_for.

## ER summary
- Framework 1..N FrameworkVersion.
- FrameworkVersion 1..N Skill, Resource, AssessmentItem.
- Skill N..N Skill via SkillEdge with typed layer+relation.
- Skill N..N Resource via SkillResourceMapping(role).
- Skill N..N AssessmentItem via SkillItemMapping(role).
- EventLog -> LearnerSkillState derived updater.
- RecommendationDecision references learner, framework version, selected skill/content + reason trace.
