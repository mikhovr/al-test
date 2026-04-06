# Adaptive Learning MVP Architecture

## Overview
This MVP uses a monorepo with:
- FastAPI backend for deterministic domain logic and REST APIs.
- PostgreSQL for canonical storage, versioning, append-only events.
- Next.js internal admin UI for manual graph authoring workflows.

## Core Components
1. **Competency Graph Service**: Frameworks, versions, skills, edges (semantic / learning / delivery).
2. **Mapping Service**: Skill-resource and skill-item role mappings.
3. **Import Service**: strict upload/validate/commit pipeline for JSON/CSV-like structured payloads.
4. **Learner State Service**: deterministic heuristic mastery/confidence updates from events.
5. **Policy Engine**: deterministic frontier + constraint-based next-best-action selection.
6. **Telemetry Service**: append-only event store with export-friendly fields.
7. **Diagnostics Service**: orphan/missing coverage checks and review tasks.

## Determinism Constraints
- No LLMs, no embeddings, no generative APIs.
- Rule and threshold driven updates only.
- Recommendation traces persisted for explainability.

## Deployment
- Docker Compose launches Postgres, backend, frontend.
- Alembic handles schema evolution.
