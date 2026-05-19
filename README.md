# Price Labyrinth — Enterprise-Grade Pricing Decision Platform

**Price Labyrinth** is a complete, production-ready platform for pricing strategy,
rule-based optimization, scenario simulation, elasticity experimentation, and
explainable AI-driven pricing decisions.

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Key Features](#key-features)
4. [Tech Stack](#tech-stack)
5. [Quick Start](#quick-start)
6. [Configuration](#configuration)
7. [API Reference](#api-reference)
8. [Development](#development)
9. [Testing](#testing)
10. [Deployment](#deployment)
11. [CI/CD](#cicd)
12. [Glossary](#glossary)
13. [Roadmap](#roadmap)
14. [Changelog](#changelog)
15. [License](#license)

---

## Overview

Price Labyrinth tackles the core challenge of modern e-commerce and SaaS businesses:
**how to price every product correctly, at the right time, across every channel, while
preserving transparency, auditability, and strategic flexibility.**

The platform unifies:
- **Pricing Rules Engine** — a configurable, policy-driven rule layer
- **Simulation / Scenario Engine** — run what-if analyses before touching live prices
- **Elasticity Lab** — train and compare price-demand models
- **Comparison & Governance** — validate decisions and trace every change

### Why "Price Labyrinth"?

The pricing problem is a labyrinth:
- hundreds of rules, products, segments, and regions,
- elastic demand curves that shift daily,
- business constraints that interact in non-obvious ways.

Price Labyrinth lights up the maze with **explicit rules, explainable simulations,
and traceable decisions** — so teams never price by guesswork.

---

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│   Frontend      │────▶│   Backend        │────▶│  Go Core Engine  │
│  (React/Vite)   │     │  (FastAPI/Python)│     │  (eval & sim)    │
└─────────────────┘     └──────────────────┘     └──────────────────┘
                                                          │
                                                          ▼
                                                   ┌─────────────┐
                                                   │   Redis     │
                                                   │ (optional)  │
                                                   └─────────────┘
```

### Backend — Python / FastAPI

| Layer | Responsibility |
|---|---|
| `app/models/` | Pydantic v2 schemas (rules, scenarios, elasticity, comparison, audit) |
| `app/rules/` | Rule engine: condition evaluation, action application, priority ordering |
| `app/simulation/` | Scenario runner, elasticity calculator, revenue forecasts |
| `app/routes/` | REST API routers (CRUD + simulation + governance) |
| `app/services/` | Engine service: startup wiring, orchestration |
| `app/governance/` | Audit logger with immutable audit trail |
| `app/utils/` | Structured logging, input validators |

### Core — Go / Go 1.22

| Path | Responsibility |
|---|---|
| `core/engine/engine.go` | High-performance rule evaluation: O(n · m · k) where n = rules, m = products, k = conditions |
| `core/engine/scenario.go` | Scenario execution, elasticity-adjusted demand, comparison |
| `core/types/types.go` | Go structs mirroring Python Pydantic schemas |
| `core/main.go` | CLI simulator for offline testing |

### Frontend — React 18 + TypeScript + Vite + Tailwind

| Path | Responsibility |
|---|---|
| `src/pages/Dashboard.tsx` | Command-center KPIs, revenue chart, activity feed |
| `src/pages/RulesManager.tsx` | Full rule CRUD with optimistic-update store |
| `src/pages/ScenarioSimulator.tsx` | Interactive scenario builder + result card |
| `src/pages/ScenarioComparison.tsx` | Side-by-side chart + best/worst highlight |
| `src/pages/ElasticityLab.tsx` | Training form + scatter-fit chart + model cards |
| `src/pages/Governance.tsx` | Audit timeline + actor/action filter |
| `src/components/` | Reusable UI (Sidebar, StatsCard, RevenueChart, etc.) |
| `src/hooks/` | SWR-style hooks for rules, scenarios, magnetic effect |
| `src/store/` | Zustand stores: optimistic rule toggles, theme |

---

## Key Features

### 1 · Pricing Rules Engine

Every rule carries:
```
conditions  →  when to fire
actions     →  what to do (SET_PRICE, MULTIPLY, ADD, APPLY_DISCOUNT, SET_MARGIN)
priority    →  higher = applied last (overrides lower-priority rules)
scope       →  global | category | product
enabled     →  toggle without deleting
```

Rules are evaluated in **priority-descending order** so high-priority rules overwrite
low-priority ones. All decisions are captured in an **explainable audit trail**.

### 2 · Scenario & Simulation Engine

Build a scenario by:
1. Selecting which rules to apply
2. Overriding base prices per product
3. Choosing an elasticity model

Run it and receive a `SimulationResult` with:
- `generated_revenue`, `base_revenue`, `revenue_lift_pct`
- `simulated_units`, `price_per_unit_avg`
- `elasticity_applied`, `confidence_score`, `latency_ms`
- Full `explanation` list tracing every decision

### 3 · Elasticity Lab

Train linear elasticity models from historical `{price, demand}` data points:
```
log(demand) = intercept + slope × price
elasticity  = slope
```

Metrics:
- Price elasticity coefficient
- R² score (model fit)
- Prediction confidence: `min(1, √(n/1000)) × R²`

### 4 · Comparison & Recommendation

Compare unlimited scenarios side-by-side. The system:
- Picks the winner by highest `revenue_lift_pct`
- Generates a natural-language recommendation
- Exports full JSON for external reporting

### 5 · Governance & Audit Trail

Every rule mutation is logged as an immutable `RequestAuditLog` entry:
- `created`, `updated`, `deleted`, `enabled`, `disabled`
- Actor identity, previous version, full change diff
- Filterable by rule_id, action, actor

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11+, FastAPI, Pydantic v2, NumPy, SciKit-Learn |
| Core | Go 1.22 (standard library) |
| Frontend | React 18, TypeScript 5, Vite 5, Tailwind CSS 3, Framer Motion, Recharts, Zustand |
| Cache / Queue | Redis, Celery (optional) |
| Auth | python-jose / passlib (scaffolded) |
| Container | Docker Compose (multi-service) |

---

## Quick Start

### Prerequisites

| Tool | Version | Purpose |
|---|---|---|
| Docker + Docker Compose | latest | One-command dev environment |
| Node.js | 18+ | Frontend dev server |
| Python | 3.11+ | Backend dev |
| Go | 1.22+ | Core engine (optional for dev) |

### Launch with Docker Compose (recommended)

```bash
# Clone the repository
git clone https://github.com/<your-username>/price-labyrinth.git
cd price-labyrinth

# Start all services
docker-compose up --build

# Services start at:
#   Frontend → http://localhost:3000
#   Backend  → http://localhost:8000
#   API docs → http://localhost:8000/docs
```

### Manual — backend only

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Manual — frontend only

```bash
cd frontend
npm install
npm run dev    # → http://localhost:3000
```

### Manual — Go core

```bash
cd core
go mod tidy
go run ./cmd/simulator/ -rules sample_rules.json
```

---

## Configuration

### Environment variables

| Variable | Default | Description |
|---|---|---|
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection string |
| `API_DEBUG` | `false` | Enable verbose logging |
| `CORS_ORIGINS` | `*` | Allowed CORS origins |

### Pricing Rule JSON Schema

```json
{
  "id": "rule-001",
  "name": "Volume Discount",
  "description": "5% off above $50",
  "conditions": [{"field": "base_price", "operator": "gt", "value": 50.0}],
  "actions": [{"action_type": "apply_discount", "value": 5.0}],
  "priority": 1,
  "enabled": true,
  "scope": "global"
}
```

---

## API Reference

Full interactive docs at **http://localhost:8000/docs** (Swagger UI).

### Base URL

```
http://localhost:8000/api
```

### Rules

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/rules` | Create rule (idempotent if id exists) |
| `GET` | `/rules` | List rules |
| `GET` | `/rules/{id}` | Get rule by id |
| `PUT` | `/rules/{id}` | Update rule |
| `DELETE` | `/rules/{id}` | Soft-delete rule |
| `POST` | `/rules/{id}/enable` | Enable rule |
| `POST` | `/rules/{id}/disable` | Disable rule |

### Scenarios

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/scenarios/run` | Run a single scenario |
| `POST` | `/scenarios/compare` | Compare multiple scenarios |

### Elasticity

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/elasticity/train` | Train model from price/demand history |
| `GET` | `/elasticity/models` | List all models |
| `GET` | `/elasticity/models/{id}` | Get one model |
| `DELETE` | `/elasticity/models/{id}` | Archive a model |

### Governance

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/audit/log` | Log an audit entry |
| `GET` | `/audit/logs` | List audit entries (filterable) |
| `GET` | `/audit/logs/rule/{id}` | Get trail for one rule |

### Health

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `GET` | `/health/ready` | Readiness probe |
| `GET` | `/health/live` | Liveness probe |

---

## Development

### Project conventions

- **Python**: Black format, isort imports, Ruff linter
- **Go**: `gofmt`, `go test ./...`
- **TypeScript**: ESLint + Prettier, `npm run lint`
- **Git commits**: Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`)

### Adding a new rule action type

1. Add the enum value in `app/models/enums.py` (`ActionType.NEW_ACTION`)
2. Handle it in `app/rules/rule_engine.py` `_apply_actions()` branch
3. Add Go equivalent in `core/types/types.go` + `core/engine/engine.go`
4. Add a bulkhead test in `core/engine/scenario_test.go` and `backend/tests/`

### Branching policy

```
main  ─── production tag v1.x.x
dev   ─── integration branch
feature/<name>  ───  short-lived, rebase onto dev
hotfix/<name>   ───  directly off main, PR back to main
```

---

## Testing

### Backend — Python

```bash
cd backend
pip install pytest pytest-asyncio httpx
pytest -v            # run all tests
pytest tests/test_rules.py -v
```

**Coverage target**: ≥ 80%.

### Core — Go

```bash
cd core
go test ./...         # all packages
go test -v ./engine/  # verbose
go test -cover ./...
```

**Coverage target**: ≥ 80%.

### Frontend — TypeScript

```bash
cd frontend
npm run lint          # ESLint
npm run build         # type-check via tsc --noEmit + Vite build
```

---

## Deployment

### Docker Compose (production)

```bash
docker-compose -f docker-compose.yml up -d --build
```

The production image builds are multi-stage:
- **Backend**: `python:3.11-slim` with non-root user
- **Frontend**: multi-stage (builder + Nginx runtime)
- **Go core**: `golang:1.22-alpine` + Distroless runtime

### Kubernetes

See `docs/k8s/` for Helm chart specifications.

### Environment-driven Secrets

Use your vault / Doppler / 1Password Connect to inject `REDIS_URL`,
application signing keys, and API credentials. **Never commit secrets.**

---

## CI/CD

GitHub Actions pipeline:

```
lint → unit-test → coverage → docker-build → deploy
```

| Job | Tool |
|---|---|
| Lint | ruff / go vet / ESLint |
| Test | pytest / go test |
| Build | docker buildx |
| Deploy | Render / Fly.io |

---

## Glossary

| Term | Definition |
|---|---|
| **Price elasticity** | % change in demand for a 1% price change |
| **Revenue lift** | `(new_revenue − base_revenue) / base_revenue` |
| **Scenario** | A named bundle of rules + price overrides + elasticity model |
| **Rule scope** | `global` (all products) / `category` / `product` |
| **Decision explanation** | Structured JSON tracing every price change to the originating rule |

---

## Roadmap

### Shipped (v1.0)

- [x] Pricing rule CRUD (conditions + actions)
- [x] Scenario simulation engine
- [x] Scenario comparison table
- [x] Decision explanations
- [x] Elasticity training (linear regression)
- [x] Governance audit log
- [x] Docker Compose deployment

### v1.1 (next)

- [ ] Multi-currency support with live FX rates
- [ ] A/B test framework built into simulation engine
- [ ] Celery-based async scenario processing
- [ ] Prometheus metrics endpoint
- [ ] PostgreSQL persistence layer
- [ ] Scheduled rule activation (cron expressions)
- [ ] Segment-specific overrides

### v2.0 (future)

- [ ] ML-based anomaly detection on pricing decisions
- [ ] Grafana dashboard for operations team
- [ ] Webhook notifications on rule violations
- [ ] Advanced ML ensemble models for elasticity
- [ ] RBAC / SSO for enterprise governance
- [ ] GraphQL API layer on top of FastAPI

---

## Changelog

### v1.0.0 — 2026-05-19

- Initial release
- Rule engine with 5 action types
- Scenario simulation & comparison
- Elasticity lab (linear model)
- Governance audit trail
- Docker Compose dev environment
- Full frontend with dashboards

---

## License

MIT — see [LICENSE](LICENSE).

---

## Contributing

1. Fork and clone
2. Create a branch: `git switch -c feature/my-feature`
3. Make changes, add tests
4. Run the full test suite
5. Open a PR against `dev` (not `main`)

---

*Price Labyrinth — Make every pricing decision explainable.*
