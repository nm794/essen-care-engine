from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta

from app.domain.models import Diagnosis, Encounter, LabResult, Patient


@dataclass(frozen=True)
class PatientContext:
    patient: Patient
    diagnoses: tuple[Diagnosis, ...]
    labs: tuple[LabResult, ...]
    encounters: tuple[Encounter, ...]
    as_of: date

    def diagnosis_codes(self) -> list[str]:
        return [d.icd_code.upper() for d in self.diagnoses if d.diagnosed_date <= self.as_of]

    def has_icd_prefix(self, prefixes: tuple[str, ...]) -> bool:
        return any(code.startswith(prefix) for code in self.diagnosis_codes() for prefix in prefixes)

    def recent_labs(self, test_name: str, within_days: int) -> list[LabResult]:
        cutoff = self.as_of - timedelta(days=within_days)
        return sorted(
            [
                lab
                for lab in self.labs
                if lab.test_name.casefold() == test_name.casefold()
                and cutoff <= lab.result_date <= self.as_of
            ],
            key=lambda x: x.result_date,
            reverse=True,
        )

    def last_encounter(self, specialty: str) -> Encounter | None:
        past = [e for e in self.encounters if e.specialty.lower() == specialty.lower() and e.encounter_date <= self.as_of]
        return max(past, key=lambda e: e.encounter_date, default=None)

    def upcoming_encounter(self, specialty: str) -> Encounter | None:
        future = [e for e in self.encounters if e.specialty.lower() == specialty.lower() and e.encounter_date > self.as_of]
        return min(future, key=lambda e: e.encounter_date, default=None)


class PatientContextRepository:
    def __init__(self, patients: list[Patient], diagnoses: list[Diagnosis], labs: list[LabResult], encounters: list[Encounter], as_of: date):
        self.patients = {p.patient_id: p for p in patients}
        self._diagnoses = defaultdict(list)
        self._labs = defaultdict(list)
        self._encounters = defaultdict(list)
        self.as_of = as_of
        for item in diagnoses:
            self._diagnoses[item.patient_id].append(item)
        for item in labs:
            self._labs[item.patient_id].append(item)
        for item in encounters:
            self._encounters[item.patient_id].append(item)

    def all(self) -> list[PatientContext]:
        return [self.get(pid) for pid in sorted(self.patients)]

    def get(self, patient_id: str) -> PatientContext:
        patient = self.patients[patient_id]
        return PatientContext(
            patient=patient,
            diagnoses=tuple(self._diagnoses[patient_id]),
            labs=tuple(self._labs[patient_id]),
            encounters=tuple(self._encounters[patient_id]),
            as_of=self.as_of,
        )
