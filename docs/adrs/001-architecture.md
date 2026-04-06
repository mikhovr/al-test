# ADR-001: Monolithic deterministic MVP on FastAPI + Postgres + Next.js

## Status
Accepted

## Context
Need rapid MVP that supports deterministic adaptive learning without any AI/LLM dependency.

## Decision
Use a modular monolith:
- FastAPI + SQLAlchemy for APIs and business logic.
- PostgreSQL for relational + graph-edge storage (adjacency model).
- Next.js for internal admin tooling.
- Alembic for migrations.

## Consequences
- Faster implementation and iteration.
- Straightforward deterministic testing.
- Scales to future model-provider interface (BKT/IRT/CDM) without rewriting core APIs.
