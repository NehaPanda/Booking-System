from fastapi.testclient import TestClient

from backend.main import app


def test_auth_me_requires_token_when_not_overridden():
    # Uses the real dependency (no override) to confirm unauthenticated requests fail.
    client = TestClient(app)
    res = client.get("/api/v1/auth/me")
    assert res.status_code in {401, 403}


def test_current_user_override_works_for_me(test_env):
    client = test_env["client"]
    res = client.get("/api/v1/auth/me")
    assert res.status_code == 200
    assert res.json()["email"] == "attendee@example.com"