from __future__ import annotations

from datetime import timedelta
from hashlib import sha1

from app.domain.models import ClinicalNeed, NeedType, Role, Task, TaskType
from app.repositories.patient_context import PatientContext


class TaskGenerator:
    """Converts clinical needs into operational tasks.

    Programs intentionally do not know about scheduling/referral rules. This lets us add new programs
    without duplicating task-generation behavior.
    """

    def generate_for_need(self, ctx: PatientContext, need: ClinicalNeed) -> Task | None:
        if need.need_type != NeedType.VISIT:
            return None

        upcoming = ctx.upcoming_encounter(need.specialty)
        if upcoming:
            return None

        last = ctx.last_encounter(need.specialty)
        if last:
            due_date = last.encounter_date + timedelta(days=need.cadence_days)
            if due_date > ctx.as_of:
                return None
            task_type = TaskType.SCHEDULING
            role = Role.SCHEDULER
            reason = f"Last {need.specialty} visit was {last.encounter_date.isoformat()}; cadence is {need.cadence_days} days"
        else:
            if need.specialty.lower() == "pcp":
                return None
            due_date = ctx.as_of
            task_type = TaskType.REFERRAL
            role = Role.CLINICAL
            reason = f"No prior {need.specialty} encounter found; clinical referral review required"

        raw_id = f"{ctx.patient.patient_id}:{need.program_id}:{need.specialty}:{task_type.value}"
        return Task(
            id=sha1(raw_id.encode()).hexdigest()[:12],
            patient_id=ctx.patient.patient_id,
            patient_name=ctx.patient.full_name,
            task_type=task_type,
            assigned_role=role,
            program_id=need.program_id,
            program_name=need.program_name,
            risk_tier=need.risk_tier,
            need_type=need.need_type,
            specialty=need.specialty,
            priority=need.priority,
            due_date=due_date,
            reason=reason,
        )
