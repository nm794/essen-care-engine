from __future__ import annotations

from app.core.config import settings
from app.loaders.csv_loader import CsvDataLoader
from app.repositories.patient_context import PatientContextRepository
from app.rules.registry import default_registry
from app.services.rules_engine import EngineSnapshot, RulesEngine
from app.task_engine.generator import TaskGenerator


class ProjectionStore:
    def __init__(self) -> None:
        self.snapshot: EngineSnapshot | None = None

    def reload(self) -> EngineSnapshot:
        loader = CsvDataLoader(settings.data_dir)
        repo = PatientContextRepository(
            patients=loader.load_patients(),
            diagnoses=loader.load_diagnoses(),
            labs=loader.load_labs(),
            encounters=loader.load_encounters(),
            as_of=settings.as_of_date,
        )
        engine = RulesEngine(repo, default_registry(), TaskGenerator())
        self.snapshot = engine.run()
        return self.snapshot

    def get(self) -> EngineSnapshot:
        if self.snapshot is None:
            return self.reload()
        return self.snapshot


store = ProjectionStore()
