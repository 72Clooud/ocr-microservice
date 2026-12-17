import base64
import time
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import jwt
import pytest
from fastapi.testclient import TestClient

from config import settings
from dependencies import get_db_engine, get_runpod_service, get_s3_client, get_s3_presign_client
from main import app

client = TestClient(app)


def _token(sub="user@example.com", expires_in=3600, key=None):
    signing_key = key or base64.b64decode(settings.JWT_SECRET_KEY)
    return jwt.encode({"sub": sub, "exp": int(time.time()) + expires_in}, signing_key, algorithm="HS256")


def _bearer(token):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def user_role():
    """Mocks the database lookup of the user's role; set .value to the role (None = no user)."""
    role = MagicMock(value="ADMIN")
    engine = MagicMock()
    conn = engine.connect.return_value.__enter__.return_value
    conn.execute.side_effect = lambda *args, **kwargs: MagicMock(
        one_or_none=lambda: SimpleNamespace(user_id=7, name=role.value) if role.value else None
    )
    app.dependency_overrides[get_db_engine] = lambda: engine
    app.dependency_overrides[get_runpod_service] = lambda: MagicMock(
        get_status=lambda: {"configured": False, "health_ready": False}
    )
    yield role
    app.dependency_overrides.clear()


def test_pod_requires_token(user_role):
    response = client.get("/api/v1/pod/status")
    assert response.status_code == 401


def test_pod_accepts_admin(user_role):
    response = client.get("/api/v1/pod/status", headers=_bearer(_token()))
    assert response.status_code == 200


def test_pod_rejects_non_admin(user_role):
    user_role.value = "EMPLOYEE"
    response = client.post("/api/v1/pod/start", headers=_bearer(_token()))
    assert response.status_code == 403


@pytest.mark.parametrize("token", [
    _token(expires_in=-60),
    _token(key=b"another-secret-key-another-secret-key"),
    "not-a-jwt",
])
def test_pod_rejects_invalid_token(user_role, token):
    response = client.get("/api/v1/pod/status", headers=_bearer(token))
    assert response.status_code == 401


def test_rejects_unknown_or_inactive_user(user_role):
    user_role.value = None
    response = client.get("/api/v1/pod/status", headers=_bearer(_token()))
    assert response.status_code == 401


def test_reports_require_token(user_role):
    response = client.post("/api/v1/reports/invoices", json={})
    assert response.status_code == 401


@patch("routers.reports.generate_invoices_report", side_effect=ValueError("bad filters"))
def test_reports_accept_any_logged_in_user(mock_report, user_role):
    user_role.value = "EMPLOYEE"
    app.dependency_overrides[get_s3_client] = lambda: MagicMock()
    response = client.post("/api/v1/reports/invoices", json={}, headers=_bearer(_token()))
    # past authentication: the request reached the report logic
    assert response.status_code == 400
    mock_report.assert_called_once()


@pytest.mark.parametrize("headers", [{}, {"X-API-Key": "wrong-key"}])
def test_process_invoice_requires_api_key(headers):
    payload = {"task_id": "1", "file_path": "a.pdf", "webhook_url": "http://backend/webhook"}
    with patch("routers.invoices.process_invoice_task.delay") as mock_delay:
        response = client.post("/api/v1/process_invoice", json=payload, headers=headers)
    assert response.status_code == 401
    mock_delay.assert_not_called()


@pytest.mark.parametrize("role, sent, expected", [
    ("EMPLOYEE", None, 7),
    ("EMPLOYEE", 99, 7),
    ("ACCOUNTANT", None, None),
    ("MANAGER", 99, 99),
])
@patch("routers.reports.generate_invoices_report")
def test_report_scope_of_employee_comes_from_token(mock_report, user_role, role, sent, expected):
    user_role.value = role
    app.dependency_overrides[get_s3_client] = lambda: MagicMock()
    app.dependency_overrides[get_s3_presign_client] = lambda: None
    mock_report.return_value = {
        "file_path": "invoices/r.xlsx", "bucket": "reports", "filename": "r.xlsx",
        "download_url": None, "rows_count": 0, "generated_at": "2026-12-17T10:00:00",
    }
    response = client.post("/api/v1/reports/invoices", json={"uploaded_by": sent}, headers=_bearer(_token()))
    assert response.status_code == 200
    assert mock_report.call_args.kwargs["uploaded_by"] == expected


def test_get_report_endpoint_removed(user_role):
    response = client.get("/api/v1/reports/invoices", headers=_bearer(_token()))
    assert response.status_code == 405


def test_runpod_error_returns_502(user_role):
    from runpod import RunPodConfigError

    def missing_key():
        raise RunPodConfigError("RUNPOD_API_KEY is not configured in environment or settings.")

    app.dependency_overrides[get_runpod_service] = missing_key
    response = client.get("/api/v1/pod/status", headers=_bearer(_token()))
    assert response.status_code == 502
    assert "RUNPOD_API_KEY" in response.json()["detail"]
