import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.reports.router import ReportSubmission


@pytest.fixture
def valid_report_submission():
    path = Path(__file__).parent / "fixtures" / "valid_report_submission.json"
    return json.loads(path.read_text(encoding="utf-8"))

@pytest.fixture
def client():
    return TestClient(app)

def test_submission_with_valid_location_reaches_handler(
        client, valid_report_submission
):
    response = client.post("/api/v1/reports", json=valid_report_submission)

    assert response.status_code == 501, response.text

def test_submission_rejects_malformed_grid_reference(
        client, valid_report_submission
):
    valid_report_submission["site"]["location"] = "TQ 300 80"

    response = client.post("/api/v1/reports", json=valid_report_submission)

    assert response.status_code == 400, response.text
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert [field["field"] for field in error["fields"]] == ["site.location"]

def test_submission_rejects_missing_before_image_file_id(
        client, valid_report_submission
):
    del valid_report_submission["satelliteImages"]["before"]["fileId"]

    response = client.post("/api/v1/reports", json=valid_report_submission)

    assert response.status_code == 400, response.text
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert [field["field"] for field in error["fields"]] == [
        "satelliteImages.before.fileId"
    ]

def test_submission_preserves_all_fixture_fields(valid_report_submission):
    submission = ReportSubmission.model_validate(valid_report_submission)

    assert submission.model_dump(mode="json", by_alias=True) == (
        valid_report_submission
        )

def test_submission_rejects_unexpected_fixture_top_level_field(
        client, valid_report_submission
):
    valid_report_submission["hostileSite"] = []

    response = client.post("/api/v1/reports", json=valid_report_submission)

    assert response.status_code == 400, response.text
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert [field["field"] for field in error["fields"]] == ["hostileSite"]
