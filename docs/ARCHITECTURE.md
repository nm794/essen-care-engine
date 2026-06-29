# Architecture Document

## 1. Overview

This system is a simplified clinical rules engine for a population health platform. It processes patient demographic, diagnosis, lab, and encounter data to determine:

1. Program eligibility
2. Risk tier
3. Clinical needs
4. Operational tasks
5. Role-aware worklists

The design optimizes for correctness, extensibility, and an interview walkthrough. The most important design decision is that **program rules generate clinical needs, not tasks**. A separate task engine converts needs into scheduling/referral tasks by comparing the need against historical and future encounters.

## 2. Component model

```text
CSV Loader
   ↓
PatientContextRepository
   ↓
ProgramRegistry
   ↓
ClinicalProgram plugins
   ↓
ProgramEnrollment + ClinicalNeed
   ↓
TaskGenerator
   ↓
EngineSnapshot
   ↓
FastAPI
   ↓
React frontend
```

### CSV Loader

The CSV loader is the boundary between external input and internal domain objects. Once loaded, the rest of the system works with strongly typed domain objects instead of raw CSV rows.

### PatientContextRepository

Aggregates each patient with diagnoses, labs, and encounters. This lets programs evaluate a patient without knowing where data came from.

### ProgramRegistry

Maintains registered clinical programs. The engine loops over registered programs and asks each one to evaluate a patient.

### ClinicalProgram interface

Each program implements:

- `is_eligible(ctx)`
- `stratify(ctx)`
- `evaluate(ctx)`

Current implementations:

- Primary Care Wellness
- Diabetes Management

### TaskGenerator

The task engine applies operational rules uniformly:

- If an upcoming encounter exists for the specialty, no task is generated.
- If a prior encounter exists and the cadence is overdue, generate a scheduling task.
- If no prior specialist encounter exists, generate a referral task.
- PCP needs do not generate referral tasks.

## 3. Data model

### Patient

Represents demographics and PCP assignment.

### Diagnosis

Represents ICD-10 diagnoses. Diagnosis code prefixes drive chronic-condition and diabetes eligibility.

### LabResult

Used by Diabetes Management to locate the most recent A1C within the last six months.

### Encounter

Represents both historical visits and future scheduled appointments.

### ProgramEnrollment

Represents a patient's membership in a clinical program and the computed risk tier.

### ClinicalNeed

Represents care that the patient should receive. It includes:

- Program
- Need type
- Specialty
- Cadence
- Priority
- Reason

### Task

Represents staff action surfaced in the worklist. It includes:

- Task type
- Assigned role
- Due date
- Specialty
- Reason

## 4. Extensibility

### Adding a new program

Create a new class implementing `ClinicalProgram`, then register it in `default_registry()`.

Example:

```python
class ChronicKidneyDiseaseProgram(ClinicalProgram):
    program_id = "ckd-management"
    name = "CKD Management"

    def is_eligible(self, ctx): ...
    def stratify(self, ctx): ...
    def evaluate(self, ctx): ...
```

No API, frontend, or task engine changes are required if the program emits existing need types.

### Adding a new need type

The domain already supports `NeedType.VISIT` and `NeedType.LAB`. A lab-order need would be added by extending `TaskGenerator` with a handler for lab needs.

The model can evolve toward a strategy map:

```text
NeedType.VISIT → VisitTaskStrategy
NeedType.LAB   → LabOrderTaskStrategy
```

That keeps new operational behavior out of individual programs.

### Adding new roles

Role visibility is centralized in the API layer and task model. A future version could move this to policy classes:

```text
TaskVisibilityPolicy.can_view(role, task)
```

## 5. Scaling strategy

The assessment data is small, so the current implementation builds an in-memory snapshot at startup. For production scale:

### Millions of patients

- Store patient/clinical data in Postgres or an analytics warehouse.
- Build indexes on patient ID, ICD code prefix, lab test/date, and encounter specialty/date.
- Persist computed enrollments, needs, and tasks.
- Use pagination for API endpoints.

### Thousands of programs

- Move program configuration into versioned definitions.
- Evaluate incrementally rather than reprocessing all patients.
- Maintain program execution metadata and rule versioning.

### Event-driven reevaluation

Instead of nightly full recomputation:

```text
New lab result → patient ID event → evaluate affected programs → update tasks
New encounter → patient ID event → suppress or close relevant tasks
New diagnosis → patient ID event → check program eligibility
```

This avoids reprocessing millions of unaffected patients.

## 6. EHR integration design

A real EHR integration would likely use FHIR APIs and/or HL7 feeds.

### Scheduling integration

When a scheduler books an appointment:

1. Frontend calls backend action endpoint.
2. Backend writes an internal command record.
3. Worker calls EHR scheduling API.
4. On success, task is closed or marked scheduled.
5. On failure, retry with exponential backoff.
6. After max retries, move to a dead-letter queue for manual review.

### Consistency

EHRs are often eventually consistent. The system should use:

- Idempotency keys
- Retry-safe commands
- Reconciliation jobs
- Audit logs
- Task status transitions

## 7. Tradeoffs

### Chosen tradeoffs

- In-memory snapshot instead of database persistence for faster local setup.
- Fixed `AS_OF_DATE` for deterministic assessment results.
- Plain CSS instead of a component library to reduce setup complexity.
- Representative unit tests rather than exhaustive test coverage.

### What I would improve with more time

- Persist tasks and task lifecycle state.
- Add pagination and sorting to API endpoints.
- Add database migrations.
- Add audit logging for clinical decisions.
- Add rule versioning.
- Add a declarative program DSL for non-engineer-managed rules.
- Add EHR scheduling/referral action endpoints.
