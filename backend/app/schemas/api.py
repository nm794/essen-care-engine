from __future__ import annotations

from datetime import date
from pydantic import BaseModel


class NeedResponse(BaseModel):
    program_id: str
    program_name: str
    risk_tier: str
    need_type: str
    specialty: str
    cadence_days: int
    priority: str
    reason: str


class EnrollmentResponse(BaseModel):
    program_id: str
    program_name: str
    risk_tier: str
    needs: list[NeedResponse]


class TaskResponse(BaseModel):
    id: str
    patient_id: str
    patient_name: str
    task_type: str
    assigned_role: str
    program_id: str
    program_name: str
    risk_tier: str
    need_type: str
    specialty: str
    priority: str
    due_date: date | None
    reason: str


class PatientResponse(BaseModel):
    patient_id: str
    name: str
    age: int
    gender: str
    phone: str
    language: str
    enrollments: list[EnrollmentResponse]
    tasks: list[TaskResponse]


class SummaryResponse(BaseModel):
    patients: int
    enrollments: int
    tasks: int
    scheduling_tasks: int
    referral_tasks: int
    specialties: list[str]
    programs: list[str]
