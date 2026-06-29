from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional


class NeedType(str, Enum):
    VISIT = "visit"
    LAB = "lab"


class TaskType(str, Enum):
    SCHEDULING = "scheduling"
    REFERRAL = "referral"
    LAB_ORDER = "lab_order"


class Role(str, Enum):
    SCHEDULER = "scheduler"
    CLINICAL = "clinical"


@dataclass(frozen=True)
class Patient:
    patient_id: str
    first_name: str
    last_name: str
    date_of_birth: date
    gender: str
    phone: str
    language: str
    pcp_provider_name: Optional[str] = None

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def age_on(self, as_of: date) -> int:
        years = as_of.year - self.date_of_birth.year
        birthday_passed = (as_of.month, as_of.day) >= (self.date_of_birth.month, self.date_of_birth.day)
        return years if birthday_passed else years - 1


@dataclass(frozen=True)
class Diagnosis:
    patient_id: str
    icd_code: str
    description: str
    diagnosed_date: date


@dataclass(frozen=True)
class LabResult:
    patient_id: str
    test_name: str
    result_value: float
    result_date: date


@dataclass(frozen=True)
class Encounter:
    patient_id: str
    specialty: str
    encounter_date: date
    provider_name: str


@dataclass(frozen=True)
class ClinicalNeed:
    patient_id: str
    program_id: str
    program_name: str
    risk_tier: str
    need_type: NeedType
    specialty: str
    cadence_days: int
    priority: str
    reason: str


@dataclass(frozen=True)
class ProgramEnrollment:
    patient_id: str
    program_id: str
    program_name: str
    risk_tier: str
    needs: tuple[ClinicalNeed, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class Task:
    id: str
    patient_id: str
    patient_name: str
    task_type: TaskType
    assigned_role: Role
    program_id: str
    program_name: str
    risk_tier: str
    need_type: NeedType
    specialty: str
    priority: str
    due_date: Optional[date]
    reason: str
