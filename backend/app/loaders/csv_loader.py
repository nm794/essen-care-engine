from __future__ import annotations

import csv
from datetime import date
from pathlib import Path
from typing import Iterable

from app.domain.models import Diagnosis, Encounter, LabResult, Patient


def _parse_date(value: str) -> date:
    return date.fromisoformat(value.strip())


def _none_if_blank(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.strip()
    return value or None


class CsvDataLoader:
    """Small ingestion boundary. CSVs are external input; the rest of the app uses domain objects."""

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir

    def load_patients(self) -> list[Patient]:
        with (self.data_dir / "patients.csv").open(newline="", encoding="utf-8") as f:
            return [
                Patient(
                    patient_id=row["patient_id"],
                    first_name=row["first_name"],
                    last_name=row["last_name"],
                    date_of_birth=_parse_date(row["date_of_birth"]),
                    gender=row["gender"],
                    phone=row["phone"],
                    language=row["language"],
                    pcp_provider_name=_none_if_blank(row.get("pcp_provider_name")),
                )
                for row in csv.DictReader(f)
            ]

    def load_diagnoses(self) -> list[Diagnosis]:
        with (self.data_dir / "diagnoses.csv").open(newline="", encoding="utf-8") as f:
            return [
                Diagnosis(
                    patient_id=row["patient_id"],
                    icd_code=row["icd_code"].upper(),
                    description=row["description"],
                    diagnosed_date=_parse_date(row["diagnosed_date"]),
                )
                for row in csv.DictReader(f)
            ]

    def load_labs(self) -> list[LabResult]:
        with (self.data_dir / "labs.csv").open(newline="", encoding="utf-8") as f:
            return [
                LabResult(
                    patient_id=row["patient_id"],
                    test_name=row["test_name"],
                    result_value=float(row["result_value"]),
                    result_date=_parse_date(row["result_date"]),
                )
                for row in csv.DictReader(f)
            ]

    def load_encounters(self) -> list[Encounter]:
        with (self.data_dir / "encounters.csv").open(newline="", encoding="utf-8") as f:
            return [
                Encounter(
                    patient_id=row["patient_id"],
                    specialty=row["specialty"],
                    encounter_date=_parse_date(row["encounter_date"]),
                    provider_name=row["provider_name"],
                )
                for row in csv.DictReader(f)
            ]
