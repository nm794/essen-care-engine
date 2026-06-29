from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.domain.models import Role, TaskType
from app.schemas.api import PatientResponse, SummaryResponse, TaskResponse
from app.services.projection_store import store
from app.services.rules_engine import PatientProjection

router = APIRouter(prefix="/api")


def _task_to_response(task) -> TaskResponse:
    return TaskResponse(
        id=task.id,
        patient_id=task.patient_id,
        patient_name=task.patient_name,
        task_type=task.task_type.value,
        assigned_role=task.assigned_role.value,
        program_id=task.program_id,
        program_name=task.program_name,
        risk_tier=task.risk_tier,
        need_type=task.need_type.value,
        specialty=task.specialty,
        priority=task.priority,
        due_date=task.due_date,
        reason=task.reason,
    )


def _patient_to_response(p: PatientProjection) -> PatientResponse:
    return PatientResponse(
        patient_id=p.patient_id,
        name=p.name,
        age=p.age,
        gender=p.gender,
        phone=p.phone,
        language=p.language,
        enrollments=[
            {
                "program_id": e.program_id,
                "program_name": e.program_name,
                "risk_tier": e.risk_tier,
                "needs": [
                    {
                        "program_id": n.program_id,
                        "program_name": n.program_name,
                        "risk_tier": n.risk_tier,
                        "need_type": n.need_type.value,
                        "specialty": n.specialty,
                        "cadence_days": n.cadence_days,
                        "priority": n.priority,
                        "reason": n.reason,
                    }
                    for n in e.needs
                ],
            }
            for e in p.enrollments
        ],
        tasks=[_task_to_response(t) for t in p.tasks],
    )


def _visible_for_role(task, role: Role | None) -> bool:
    if role is None or role == Role.CLINICAL:
        return True
    return task.task_type == TaskType.SCHEDULING


def _all_specialties(snapshot) -> list[str]:
    return sorted(
        {
            need.specialty
            for enrollment in snapshot.enrollments
            for need in enrollment.needs
        }
    )


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/reload", response_model=SummaryResponse)
def reload_data() -> SummaryResponse:
    store.reload()
    return summary()


@router.get("/summary", response_model=SummaryResponse)
def summary() -> SummaryResponse:
    snapshot = store.get()
    return SummaryResponse(
        patients=len(snapshot.patients),
        enrollments=len(snapshot.enrollments),
        tasks=len(snapshot.tasks),
        scheduling_tasks=sum(1 for t in snapshot.tasks if t.task_type == TaskType.SCHEDULING),
        referral_tasks=sum(1 for t in snapshot.tasks if t.task_type == TaskType.REFERRAL),
        specialties=_all_specialties(snapshot),
        programs=sorted({e.program_name for e in snapshot.enrollments}),
    )


@router.get("/specialties", response_model=list[str])
def specialties() -> list[str]:
    return _all_specialties(store.get())



@router.get("/tasks", response_model=list[TaskResponse])
def list_tasks(
    role: Role | None = Query(default=None),
    specialty: str | None = None,
    task_type: TaskType | None = Query(default=None),
    program: str | None = None,
    risk_tier: str | None = None,
    search: str | None = None,
):
    tasks = store.get().tasks
    filtered = []
    for task in tasks:
        if not _visible_for_role(task, role):
            continue
        if specialty and task.specialty.lower() != specialty.lower():
            continue
        if task_type and task.task_type != task_type:
            continue
        if program and task.program_id != program:
            continue
        if risk_tier and task.risk_tier.lower() != risk_tier.lower():
            continue
        if search and search.lower() not in f"{task.patient_name} {task.patient_id}".lower():
            continue
        filtered.append(_task_to_response(task))
    return filtered


@router.get("/patients", response_model=list[PatientResponse])
def list_patients(
    role: Role | None = Query(default=None),
    specialty: str | None = None,
    task_type: TaskType | None = Query(default=None),
    search: str | None = None,
):
    patients = store.get().patients
    output: list[PatientResponse] = []
    for patient in patients:
        if search and search.lower() not in f"{patient.name} {patient.patient_id}".lower():
            continue
        has_matching_need = not specialty or any(
            need.specialty.casefold() == specialty.casefold()
            for enrollment in patient.enrollments
            for need in enrollment.needs
        )
        if not has_matching_need:
            continue

        tasks = [t for t in patient.tasks if _visible_for_role(t, role)]
        if specialty:
            tasks = [t for t in tasks if t.specialty.lower() == specialty.lower()]
        if task_type:
            tasks = [t for t in tasks if t.task_type == task_type]
        if task_type:
            if not tasks:
                continue
        if specialty or task_type:
            patient = PatientProjection(patient.patient_id, patient.name, patient.age, patient.gender, patient.phone, patient.language, patient.enrollments, tuple(tasks))
        elif role:
            patient = PatientProjection(patient.patient_id, patient.name, patient.age, patient.gender, patient.phone, patient.language, patient.enrollments, tuple(tasks))
        output.append(_patient_to_response(patient))
    return output


@router.get("/patients/{patient_id}", response_model=PatientResponse)
def get_patient(patient_id: str, role: Role | None = Query(default=None)):
    for patient in store.get().patients:
        if patient.patient_id == patient_id:
            visible_tasks = tuple(t for t in patient.tasks if _visible_for_role(t, role))
            visible_patient = PatientProjection(
                patient.patient_id,
                patient.name,
                patient.age,
                patient.gender,
                patient.phone,
                patient.language,
                patient.enrollments,
                visible_tasks,
            )
            return _patient_to_response(visible_patient)
    raise HTTPException(status_code=404, detail="Patient not found")
