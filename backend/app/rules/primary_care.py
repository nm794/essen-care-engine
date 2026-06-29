from __future__ import annotations

from app.domain.models import ClinicalNeed, NeedType, ProgramEnrollment
from app.repositories.patient_context import PatientContext
from app.rules.base import ClinicalProgram

CHRONIC_PREFIXES = ("E10", "E11", "I10", "E78", "J45", "N18", "I25", "E03", "G47.3", "M81")


class PrimaryCareWellnessProgram(ClinicalProgram):
    program_id = "primary-care-wellness"
    name = "Primary Care Wellness"

    def is_eligible(self, ctx: PatientContext) -> bool:
        return ctx.patient.age_on(ctx.as_of) >= 18

    def stratify(self, ctx: PatientContext) -> str:
        if ctx.patient.age_on(ctx.as_of) >= 65 or ctx.has_icd_prefix(CHRONIC_PREFIXES):
            return "High Priority"
        return "Standard"

    def evaluate(self, ctx: PatientContext) -> ProgramEnrollment | None:
        if not self.is_eligible(ctx):
            return None
        tier = self.stratify(ctx)
        cadence = 180 if tier == "High Priority" else 365
        priority = "high" if tier == "High Priority" else "routine"
        need = ClinicalNeed(
            patient_id=ctx.patient.patient_id,
            program_id=self.program_id,
            program_name=self.name,
            risk_tier=tier,
            need_type=NeedType.VISIT,
            specialty="PCP",
            cadence_days=cadence,
            priority=priority,
            reason=f"{tier} wellness tier requires PCP visit every {cadence} days",
        )
        return ProgramEnrollment(ctx.patient.patient_id, self.program_id, self.name, tier, (need,))
