from __future__ import annotations

from app.rules.base import ClinicalProgram
from app.rules.diabetes import DiabetesManagementProgram
from app.rules.primary_care import PrimaryCareWellnessProgram


class ProgramRegistry:
    def __init__(self) -> None:
        self._programs: list[ClinicalProgram] = []

    def register(self, program: ClinicalProgram) -> None:
        self._programs.append(program)

    def all(self) -> list[ClinicalProgram]:
        return list(self._programs)


def default_registry() -> ProgramRegistry:
    registry = ProgramRegistry()
    registry.register(PrimaryCareWellnessProgram())
    registry.register(DiabetesManagementProgram())
    return registry
