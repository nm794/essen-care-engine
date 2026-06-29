from __future__ import annotations

from abc import ABC, abstractmethod

from app.domain.models import ProgramEnrollment
from app.repositories.patient_context import PatientContext


class ClinicalProgram(ABC):
    program_id: str
    name: str

    @abstractmethod
    def is_eligible(self, ctx: PatientContext) -> bool:
        raise NotImplementedError

    @abstractmethod
    def stratify(self, ctx: PatientContext) -> str:
        raise NotImplementedError

    @abstractmethod
    def evaluate(self, ctx: PatientContext) -> ProgramEnrollment | None:
        raise NotImplementedError
