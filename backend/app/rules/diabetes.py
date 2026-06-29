from __future__ import annotations

from dataclasses import dataclass

from app.domain.models import ClinicalNeed, NeedType, ProgramEnrollment
from app.repositories.patient_context import PatientContext
from app.rules.base import ClinicalProgram

DIABETES_PREFIXES = ("E10", "E11")


@dataclass(frozen=True)
class NeedSpec:
    specialty: str
    cadence_days: int
    priority: str


NEEDS_BY_TIER: dict[str, tuple[NeedSpec, ...]] = {
    "High Risk": (
        NeedSpec("Endocrinology", 90, "high"),
        NeedSpec("Cardiology", 90, "high"),
        NeedSpec("Podiatry", 180, "high"),
        NeedSpec("Ophthalmology", 365, "routine"),
        NeedSpec("Nephrology", 180, "high"),
    ),
    "Moderate Risk": (
        NeedSpec("Endocrinology", 180, "medium"),
        NeedSpec("Ophthalmology", 365, "routine"),
        NeedSpec("Podiatry", 365, "routine"),
    ),
    "Low Risk": (
        NeedSpec("Endocrinology", 365, "routine"),
        NeedSpec("Ophthalmology", 365, "routine"),
    ),
    "Unmonitored": (NeedSpec("Endocrinology", 90, "high"),),
}


class DiabetesManagementProgram(ClinicalProgram):
    program_id = "diabetes-management"
    name = "Diabetes Management"

    def is_eligible(self, ctx: PatientContext) -> bool:
        return ctx.has_icd_prefix(DIABETES_PREFIXES)

    def stratify(self, ctx: PatientContext) -> str:
        recent = ctx.recent_labs("HbA1c", within_days=183)
        if not recent:
            return "Unmonitored"
        a1c = recent[0].result_value
        if a1c >= 9.0:
            return "High Risk"
        if a1c >= 7.0:
            return "Moderate Risk"
        return "Low Risk"

    def evaluate(self, ctx: PatientContext) -> ProgramEnrollment | None:
        if not self.is_eligible(ctx):
            return None
        tier = self.stratify(ctx)
        needs = tuple(
            ClinicalNeed(
                patient_id=ctx.patient.patient_id,
                program_id=self.program_id,
                program_name=self.name,
                risk_tier=tier,
                need_type=NeedType.VISIT,
                specialty=spec.specialty,
                cadence_days=spec.cadence_days,
                priority=spec.priority,
                reason=(
                    f"No A1C result in the last 6 months; prioritize lab follow-up and "
                    f"{spec.specialty} care every {spec.cadence_days} days"
                    if tier == "Unmonitored"
                    else f"{tier} diabetes tier requires {spec.specialty} every {spec.cadence_days} days"
                ),
            )
            for spec in NEEDS_BY_TIER[tier]
        )
        return ProgramEnrollment(ctx.patient.patient_id, self.program_id, self.name, tier, needs)
