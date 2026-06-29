from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_and_summary_use_supplied_dataset():
    assert client.get("/api/health").json() == {"status": "ok"}

    response = client.get("/api/summary")
    assert response.status_code == 200
    summary = response.json()
    assert summary["patients"] == 300
    assert summary["enrollments"] >= summary["patients"]
    assert summary["tasks"] == summary["scheduling_tasks"] + summary["referral_tasks"]
    assert summary["programs"] == ["Diabetes Management", "Primary Care Wellness"]


def test_scheduler_cannot_see_referral_tasks():
    tasks = client.get("/api/tasks", params={"role": "scheduler"}).json()
    assert tasks
    assert {task["task_type"] for task in tasks} == {"scheduling"}


def test_clinical_role_can_see_both_task_types():
    tasks = client.get("/api/tasks", params={"role": "clinical"}).json()
    assert {task["task_type"] for task in tasks} == {"scheduling", "referral"}


def test_role_changes_task_visibility_without_hiding_patients():
    scheduler_patients = client.get("/api/patients", params={"role": "scheduler"}).json()
    clinical_patients = client.get("/api/patients", params={"role": "clinical"}).json()

    assert len(scheduler_patients) == 300
    assert len(clinical_patients) == 300
    assert all(
        task["task_type"] == "scheduling"
        for patient in scheduler_patients
        for task in patient["tasks"]
    )
    assert any(
        task["task_type"] == "referral"
        for patient in clinical_patients
        for task in patient["tasks"]
    )


def test_task_filters_compose():
    tasks = client.get(
        "/api/tasks",
        params={"role": "clinical", "specialty": "endocrinology", "task_type": "referral"},
    ).json()
    assert tasks
    assert all(task["specialty"] == "Endocrinology" for task in tasks)
    assert all(task["task_type"] == "referral" for task in tasks)


def test_specialty_filters_patients_by_need_not_only_active_task():
    patients = client.get(
        "/api/patients",
        params={"role": "clinical", "specialty": "Endocrinology"},
    ).json()
    active_tasks = client.get(
        "/api/tasks",
        params={"role": "clinical", "specialty": "Endocrinology"},
    ).json()

    assert len(patients) > len({task["patient_id"] for task in active_tasks})
    assert all(
        any(
            need["specialty"] == "Endocrinology"
            for enrollment in patient["enrollments"]
            for need in enrollment["needs"]
        )
        for patient in patients
    )


def test_single_patient_endpoint_applies_role_visibility():
    clinical_tasks = client.get("/api/tasks", params={"role": "clinical", "task_type": "referral"}).json()
    patient_id = clinical_tasks[0]["patient_id"]

    scheduler_patient = client.get(f"/api/patients/{patient_id}", params={"role": "scheduler"}).json()
    clinical_patient = client.get(f"/api/patients/{patient_id}", params={"role": "clinical"}).json()

    assert all(task["task_type"] == "scheduling" for task in scheduler_patient["tasks"])
    assert any(task["task_type"] == "referral" for task in clinical_patient["tasks"])


def test_search_filters_tasks_and_patients_case_insensitively():
    all_tasks = client.get("/api/tasks", params={"role": "clinical"}).json()
    expected = all_tasks[0]
    query = expected["patient_name"].swapcase()

    tasks = client.get("/api/tasks", params={"role": "clinical", "search": query}).json()
    patients = client.get("/api/patients", params={"role": "clinical", "search": query}).json()

    assert tasks and all(task["patient_id"] == expected["patient_id"] for task in tasks)
    assert patients and all(patient["patient_id"] == expected["patient_id"] for patient in patients)


def test_unknown_patient_returns_404():
    response = client.get("/api/patients/does-not-exist")
    assert response.status_code == 404
    assert response.json() == {"detail": "Patient not found"}
