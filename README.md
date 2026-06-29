# Model of Care Clinical Rules Engine

A full-stack implementation of the Essen Health / ecares Health model-of-care case study. The system loads patient, diagnosis, lab, and encounter CSVs; enrolls patients into clinical programs; stratifies risk; derives clinical needs; and generates role-aware worklists for scheduling and referral follow-up.

## Why this design stands out

The implementation separates **clinical rules** from **task generation** and **API presentation**:

```text
CSV data → Domain objects → Program registry → Enrollments/needs → Task generator → API → React worklist
```

Programs only answer: **Who is eligible? What risk tier? What needs?**
The task engine separately answers: **Does this need require staff action? What type? Who can see it?**

That distinction makes the code easier to extend. Adding COPD, CHF, colon cancer screening, or a lab-order need does not require rewriting the existing programs.

## Tech stack

Backend:

- Python 3.12
- FastAPI
- Pydantic
- Pytest
- In-memory projection from CSV input

Frontend:

- React
- TypeScript
- Vite
- CSS modules-style plain CSS

## Run locally

### Backend

```bash
cd backend
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0
```

Backend URLs:

- API root: http://127.0.0.1:8000
- Swagger docs: http://127.0.0.1:8000/docs
- Summary: http://127.0.0.1:8000/api/summary

### Frontend

Open a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Frontend URL:

- http://127.0.0.1:5173

## API examples

```bash
GET /api/summary
GET /api/patients
GET /api/tasks
GET /api/tasks?role=scheduler
GET /api/tasks?role=clinical
GET /api/tasks?role=clinical&task_type=referral
GET /api/tasks?specialty=Endocrinology
GET /api/tasks?role=clinical&search=P0002
POST /api/reload
```

Role visibility:

- `scheduler`: only scheduling tasks
- `clinical`: scheduling + referral tasks

## Project structure

```text
backend/app
  api/                 FastAPI routes
  core/                settings/config
  domain/              domain entities and enums
  loaders/             CSV ingestion boundary
  repositories/        patient context aggregation
  rules/               clinical program plugins
  services/            orchestration/projections
  task_engine/         need-to-task conversion
  schemas/             API response models
frontend/src
  api/                 typed API client
  components/          shared UI components
  pages/               worklist and patient views
  types/               TypeScript models
docs/
  ARCHITECTURE.md      design notes and tradeoffs
```

## Testing

```bash
cd backend
pytest
```

The tests cover:

- Primary care wellness eligibility and tiering
- Diabetes eligibility and risk stratification
- Unmonitored A1C path
- Scheduling task generation
- Referral task generation
- Future encounter suppression
- Future-dated clinical record exclusion
- Adult eligibility and cadence boundaries
- API role visibility and composable worklist filters
- Need-based specialty filtering

## Key assumptions

- The assessment data is deterministic, so the app uses a fixed `AS_OF_DATE=2026-04-15` by default.
- A1C recency is treated as 183 days, approximately six months.
- Future encounters suppress task generation for the relevant specialty.
- PCP needs never create referral tasks when no prior PCP encounter exists.
- Referral tasks only apply to specialist visit needs.

## Production evolution

For millions of patients, this would evolve from in-memory CSV projections to an event-driven architecture:

- EHR events land through HL7/FHIR interfaces.
- Lab/diagnosis/encounter updates trigger single-patient reevaluation.
- Program definitions can move toward declarative configuration.
- Tasks persist in Postgres with status, ownership, audit history, and idempotency keys.
- Scheduling/referral actions integrate with EHR APIs using retries, dead-letter queues, and reconciliation jobs.

## Docker

```bash
docker compose up --build
```

Then open:

- Frontend: http://127.0.0.1:5173
- Backend: http://127.0.0.1:8000/docs
