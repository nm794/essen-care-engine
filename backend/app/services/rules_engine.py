from __future__ import annotations

from dataclasses import dataclass

from app.domain.models import ProgramEnrollment, Task
from app.repositories.patient_context import PatientContext, PatientContextRepository
from app.rules.registry import ProgramRegistry
from app.task_engine.generator import TaskGenerator


@dataclass(frozen=True)
class PatientProjection:
    patient_id: str
    name: str
    age: int
    gender: str
    phone: str
    language: str
    enrollments: tuple[ProgramEnrollment, ...]
    tasks: tuple[Task, ...]


@dataclass(frozen=True)
class EngineSnapshot:
    patients: tuple[PatientProjection, ...]
    enrollments: tuple[ProgramEnrollment, ...]
    tasks: tuple[Task, ...]


class RulesEngine:
    def __init__(self, repo: PatientContextRepository, registry: ProgramRegistry, task_generator: TaskGenerator):
        self.repo = repo
        self.registry = registry
        self.task_generator = task_generator

    def evaluate_patient(self, ctx: PatientContext) -> PatientProjection:
        enrollments = tuple(
            enrollment
            for program in self.registry.all()
            for enrollment in [program.evaluate(ctx)]
            if enrollment is not None
        )
        tasks = tuple(
            task
            for enrollment in enrollments
            for need in enrollment.needs
            for task in [self.task_generator.generate_for_need(ctx, need)]
            if task is not None
        )
        return PatientProjection(
            patient_id=ctx.patient.patient_id,
            name=ctx.patient.full_name,
            age=ctx.patient.age_on(ctx.as_of),
            gender=ctx.patient.gender,
            phone=ctx.patient.phone,
            language=ctx.patient.language,
            enrollments=enrollments,
            tasks=tasks,
        )

    def run(self) -> EngineSnapshot:
        projections = tuple(self.evaluate_patient(ctx) for ctx in self.repo.all())
        enrollments = tuple(e for p in projections for e in p.enrollments)
        tasks = tuple(sorted((t for p in projections for t in p.tasks), key=lambda x: (x.due_date or self.repo.as_of, x.priority, x.patient_name)))
        return EngineSnapshot(projections, enrollments, tasks)
