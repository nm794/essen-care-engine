from datetime import date

from app.domain.models import Diagnosis, Encounter, LabResult, Patient, TaskType
from app.repositories.patient_context import PatientContext, PatientContextRepository
from app.rules.diabetes import DiabetesManagementProgram
from app.rules.primary_care import PrimaryCareWellnessProgram
from app.task_engine.generator import TaskGenerator

AS_OF = date(2026, 4, 15)


def patient(pid="P1", dob="1960-01-01"):
    return Patient(pid, "Test", "Patient", date.fromisoformat(dob), "F", "555", "English", "Dr PCP")


def ctx(p=None, diagnoses=(), labs=(), encounters=()):
    p = p or patient()
    return PatientContext(p, tuple(diagnoses), tuple(labs), tuple(encounters), AS_OF)


def test_primary_care_high_priority_for_chronic_condition():
    c = ctx(diagnoses=[Diagnosis("P1", "I10", "Hypertension", AS_OF)])
    enrollment = PrimaryCareWellnessProgram().evaluate(c)
    assert enrollment is not None
    assert enrollment.risk_tier == "High Priority"
    assert enrollment.needs[0].cadence_days == 180


def test_diabetes_high_risk_uses_recent_a1c():
    c = ctx(
        diagnoses=[Diagnosis("P1", "E11.65", "T2DM", AS_OF)],
        labs=[LabResult("P1", "HbA1c", 9.4, date(2026, 3, 1))],
    )
    enrollment = DiabetesManagementProgram().evaluate(c)
    assert enrollment is not None
    assert enrollment.risk_tier == "High Risk"
    assert {n.specialty for n in enrollment.needs} == {"Endocrinology", "Cardiology", "Podiatry", "Ophthalmology", "Nephrology"}


def test_diabetes_unmonitored_without_recent_a1c():
    c = ctx(
        diagnoses=[Diagnosis("P1", "E10.9", "T1DM", AS_OF)],
        labs=[LabResult("P1", "HbA1c", 6.3, date(2025, 1, 1))],
    )
    assert DiabetesManagementProgram().stratify(c) == "Unmonitored"


def test_future_a1c_does_not_affect_current_risk_tier():
    c = ctx(
        diagnoses=[Diagnosis("P1", "E11.9", "T2DM", AS_OF)],
        labs=[LabResult("P1", "HbA1c", 10.2, date(2026, 4, 16))],
    )
    enrollment = DiabetesManagementProgram().evaluate(c)
    assert enrollment is not None
    assert enrollment.risk_tier == "Unmonitored"
    assert "No A1C result" in enrollment.needs[0].reason


def test_future_diagnosis_does_not_create_eligibility_or_high_priority():
    future_diabetes = Diagnosis("P1", "E11.9", "T2DM", date(2026, 4, 16))
    c = ctx(p=patient(dob="1980-01-01"), diagnoses=[future_diabetes])

    assert DiabetesManagementProgram().evaluate(c) is None
    assert PrimaryCareWellnessProgram().stratify(c) == "Standard"


def test_primary_care_age_boundary():
    adult = ctx(p=patient(dob="2008-04-15"))
    minor = ctx(p=patient(dob="2008-04-16"))

    assert PrimaryCareWellnessProgram().evaluate(adult) is not None
    assert PrimaryCareWellnessProgram().evaluate(minor) is None


def test_prior_specialist_visit_generates_scheduling_task_when_overdue():
    c = ctx(
        diagnoses=[Diagnosis("P1", "E11.9", "T2DM", AS_OF)],
        labs=[LabResult("P1", "HbA1c", 9.1, date(2026, 3, 1))],
        encounters=[Encounter("P1", "Endocrinology", date(2025, 12, 1), "Dr Endo")],
    )
    need = [n for n in DiabetesManagementProgram().evaluate(c).needs if n.specialty == "Endocrinology"][0]
    task = TaskGenerator().generate_for_need(c, need)
    assert task is not None
    assert task.task_type == TaskType.SCHEDULING


def test_no_prior_specialist_visit_generates_referral_task():
    c = ctx(
        diagnoses=[Diagnosis("P1", "E11.9", "T2DM", AS_OF)],
        labs=[LabResult("P1", "HbA1c", 9.1, date(2026, 3, 1))],
    )
    need = [n for n in DiabetesManagementProgram().evaluate(c).needs if n.specialty == "Cardiology"][0]
    task = TaskGenerator().generate_for_need(c, need)
    assert task is not None
    assert task.task_type == TaskType.REFERRAL


def test_future_encounter_suppresses_task():
    c = ctx(
        diagnoses=[Diagnosis("P1", "E11.9", "T2DM", AS_OF)],
        labs=[LabResult("P1", "HbA1c", 9.1, date(2026, 3, 1))],
        encounters=[Encounter("P1", "Endocrinology", date(2026, 5, 1), "Dr Endo")],
    )
    need = [n for n in DiabetesManagementProgram().evaluate(c).needs if n.specialty == "Endocrinology"][0]
    assert TaskGenerator().generate_for_need(c, need) is None


def test_no_prior_pcp_encounter_does_not_generate_referral():
    c = ctx(p=patient(dob="1980-01-01"))
    need = PrimaryCareWellnessProgram().evaluate(c).needs[0]
    assert TaskGenerator().generate_for_need(c, need) is None


def test_task_is_generated_on_cadence_due_date():
    c = ctx(
        p=patient(dob="1980-01-01"),
        encounters=[Encounter("P1", "PCP", date(2025, 4, 15), "Dr PCP")],
    )
    need = PrimaryCareWellnessProgram().evaluate(c).needs[0]
    task = TaskGenerator().generate_for_need(c, need)
    assert task is not None
    assert task.task_type == TaskType.SCHEDULING
    assert task.due_date == AS_OF
