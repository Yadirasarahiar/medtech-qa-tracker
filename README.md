# 🩺 MedTech QA Tracker API

Lightweight backend REST API for managing **medical devices**, **Engineering Change Notices (ECNs)**, and **validation protocols** (`IQ` / `OQ` / `PQ` / `TMV`).

Inspired by real-world MedTech quality and manufacturing workflows (ISO 13485 & FDA 21 CFR 820 traceability concepts), this project connects **device revisions**, **engineering change approvals**, and **validation test evidence** into a single auditable API.

---

## 🏗️ Project Architecture

```text
medtech-qa-tracker/
├── app/
│   ├── main.py              # FastAPI entry point & router registration
│   ├── core/
│   │   ├── config.py        # Environment settings (Pydantic Settings)
│   │   └── database.py      # SQLAlchemy engine & PostgreSQL session
│   ├── models/              # SQLAlchemy ORM models (Devices, ECNs, Validations)
│   ├── schemas/             # Pydantic v2 request/response schemas
│   ├── routers/             # REST API endpoint handlers
│   └── services/            # Business rules & state-machine guards
├── alembic/                 # Database schema migrations
├── tests/                   # Pytest integration, workflow & negative tests
├── docker-compose.yml       # PostgreSQL container setup
├── pyproject.toml           # Dependencies, Ruff & Pytest configuration
├── .env.example             # Sample environment variables
└── README.md                # Project documentation and roadmap
```

---

## ⚙️ Design Decisions

- **Framework:** [FastAPI](https://fastapi.tiangolo.com/) running on [Uvicorn](https://www.uvicorn.org/) on port `8000` for high performance, type safety, and automatic schema validation.
- **Persistence:** [PostgreSQL](https://www.postgresql.org/) in Docker with [SQLAlchemy 2.0](https://www.sqlalchemy.org/) and [Alembic](https://alembic.sqlalchemy.org/) migrations to model real relational integrity between devices, ECNs, and validations.
- **Interactive Docs:** Built-in Swagger UI generated automatically at `http://localhost:8000/docs`.
- **QA-First Testing:** [Pytest](https://docs.pytest.org/) + `httpx` covering end-to-end workflows and negative edge cases (`404`, `409`, `422`).

---

## 🧩 Core Domain Model

### 1. Medical Devices (`medical_devices`)

Controlled medical devices or subassemblies tracked by part number and revision.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `int` | Primary key |
| `part_number` | `string` | Unique identifier (e.g., `MD-CARD-001`) |
| `name` | `string` | Device name |
| `device_class` | `enum` | `Class I`, `Class II`, `Class III` |
| `current_revision` | `string` | Current released revision (e.g., `Rev A`) |
| `status` | `enum` | `Concept`, `Active`, `Obsolete` |
| `created_at` / `updated_at` | `datetime` | Audit timestamps |

### 2. Engineering Change Notices (`ecns`)

Tracks engineering modifications and revision bumps for a medical device.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `int` | Primary key |
| `ecn_number` | `string` | Unique code (e.g., `ECN-2026-001`) |
| `device_id` | `int` | Foreign key → `medical_devices.id` |
| `from_revision` / `to_revision` | `string` | Revision transition (e.g., `Rev A` → `Rev B`) |
| `title` / `description` | `string` | Change summary and technical details |
| `reason` | `string` | `Design Improvement`, `CAPA`, `Supplier Change`, `Regulatory` |
| `status` | `enum` | `Draft`, `In Review`, `Approved`, `Rejected`, `Implemented` |
| `requested_by` / `approved_by` | `string` | Change owner and approver (`approved_by` nullable) |
| `created_at` / `updated_at` | `datetime` | Audit timestamps |

### 3. Validation Protocols (`validation_protocols`)

Tracks qualification and validation activities linked to a device and optionally to an ECN.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `int` | Primary key |
| `protocol_code` | `string` | Unique code (e.g., `VAL-OQ-014`) |
| `device_id` | `int` | Foreign key → `medical_devices.id` |
| `ecn_id` | `int` | Nullable foreign key → `ecns.id` |
| `phase` | `enum` | `IQ`, `OQ`, `PQ`, `TMV` |
| `title` / `acceptance_criteria` | `string` | Validation scope and pass/fail criteria |
| `status` | `enum` | `Draft`, `In Progress`, `Passed`, `Failed`, `On Hold` |
| `executed_by` / `executed_at` | `string` / `datetime` | Execution owner and timestamp (nullable) |
| `created_at` / `updated_at` | `datetime` | Audit timestamps |

---

## 🔒 Business Rules & Workflow Guards

- **Unique Identifiers:** Duplicate `part_number`, `ecn_number`, or `protocol_code` values return `409 Conflict`.
- **ECN State Machine:** `Draft` → `In Review` → `Approved` / `Rejected` → `Implemented` (only from `Approved`).
- **Approval Requirement:** An ECN cannot transition to `Approved` without `approved_by`.
- **Validation Gate:** If an ECN has linked validation protocols, all linked protocols must be `Passed` before the ECN can become `Implemented`.
- **Automatic Revision Bump:** Implementing an ECN automatically updates the parent device's `current_revision` to `to_revision`.
- **Execution Requirement:** Transitioning a validation protocol to `Passed` or `Failed` requires `executed_by`.

---

## 🔌 Planned API Endpoints

| Resource | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| Health | `GET` | `/health` | Service and database health check |
| Devices | `POST` | `/api/v1/devices` | Register a new medical device |
| Devices | `GET` | `/api/v1/devices` | List devices (filter by `device_class`, `status`) |
| Devices | `GET` | `/api/v1/devices/{device_id}` | Get device details |
| Devices | `PATCH` | `/api/v1/devices/{device_id}` | Update device metadata or status |
| Devices | `GET` | `/api/v1/devices/{device_id}/traceability` | Get full device + ECNs + validation summary |
| ECNs | `POST` | `/api/v1/ecns` | Create an ECN for a device |
| ECNs | `GET` | `/api/v1/ecns` | List ECNs (filter by `device_id`, `status`) |
| ECNs | `GET` | `/api/v1/ecns/{ecn_id}` | Get ECN details |
| ECNs | `PATCH` | `/api/v1/ecns/{ecn_id}/status` | Transition ECN status (with workflow guards) |
| Validations | `POST` | `/api/v1/validations` | Create a validation protocol |
| Validations | `GET` | `/api/v1/validations` | List protocols (filter by `device_id`, `ecn_id`, `phase`, `status`) |
| Validations | `GET` | `/api/v1/validations/{protocol_id}` | Get validation protocol details |
| Validations | `PATCH` | `/api/v1/validations/{protocol_id}/status` | Update validation execution status |

---

## 🧪 QA & Testing Strategy

- **Happy-Path Integration:** Register device → create ECN → create & pass `OQ` protocol → approve & implement ECN → verify automatic device revision bump.
- **Negative & Boundary Cases:** Invalid enum payloads (`422`), duplicate identifiers (`409`), missing foreign keys (`404`), and illegal state transitions (`409`).
- **Database Isolation:** Tests execute against an isolated PostgreSQL test database/schema with clean teardown between runs.

---

## 🚀 Getting Started (Target Setup)

> Setup commands become active as each roadmap phase is implemented.

```bash
# 1. Start PostgreSQL
docker compose up -d db

# 2. Configure environment variables
cp .env.example .env

# 3. Install dependencies & run migrations
pip install -e ".[dev]"
alembic upgrade head

# 4. Run the API server
uvicorn app.main:app --reload

# 5. Run the test suite
pytest -v
```

---

## 🗺️ Roadmap

- [x] **Phase 0:** Domain model, business rules, API contract, and `README.md`
- [ ] **Phase 1:** Project scaffolding, Docker PostgreSQL, Alembic, and `/health`
- [ ] **Phase 2:** Medical Devices CRUD + integration tests
- [ ] **Phase 3:** ECNs + workflow state-machine tests
- [ ] **Phase 4:** Validation protocols + `/traceability` endpoint
- [ ] **Phase 5:** Ruff linting, GitHub Actions CI, and final polish
