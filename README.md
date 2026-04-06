# Adaptive Learning MVP (Deterministic)

## Quickstart
```bash
docker compose up --build
```

Backend: `http://localhost:8000/docs`
Frontend: `http://localhost:3000`

## Deterministic constraint
This implementation intentionally uses **no LLM or external AI services**.

## Seed demo
After stack is up:
```bash
docker compose exec backend python scripts/seed_demo.py
```
