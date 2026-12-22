import pytest

from app import create_app
from app.models import Resume
from tests.conftest import create_resume_via_form, db_attr, db_count, full_payload, register


@pytest.fixture()
def two_users(app):
    a, b = app.test_client(), app.test_client()
    register(a, "Alice", "alice@example.com")
    register(b, "Bob", "bob@example.com")
    rid = create_resume_via_form(a, "Alice Secret Resume", sample=True)
    return a, b, rid


@pytest.mark.parametrize("method,path", [
    ("get", "/resumes/{id}/edit"), ("get", "/resumes/{id}/preview"), ("get", "/resumes/{id}/render"),
    ("get", "/resumes/{id}/templates"), ("get", "/resumes/{id}/pdf"),
    ("post", "/resumes/{id}/templates"), ("post", "/resumes/{id}/duplicate"),
    ("post", "/resumes/{id}/delete"), ("post", "/resumes/{id}/rename"),
    ("get", "/api/resumes/{id}"), ("put", "/api/resumes/{id}"), ("delete", "/api/resumes/{id}"),
    ("post", "/api/resumes/{id}/preview"),
])
def test_other_users_cannot_access_resume(two_users, method, path):
    _a, b, rid = two_users
    kwargs = {"json": full_payload()} if method in ("put",) or path.endswith("preview") else {}
    resp = getattr(b, method)(path.format(id=rid), **kwargs)
    assert resp.status_code == 404
    assert b"Alice Secret Resume" not in resp.data and b"alice@example.com" not in resp.data


def test_unauthorised_attempts_leave_data_untouched(two_users, app):
    a, b, rid = two_users
    b.put(f"/api/resumes/{rid}", json=full_payload(title="Hacked"))
    b.delete(f"/api/resumes/{rid}")
    b.post(f"/resumes/{rid}/delete")
    assert db_attr(app, Resume, rid, "title") == "Alice Secret Resume"


def test_api_listing_only_contains_own_resumes(two_users):
    a, b, rid = two_users
    assert b.get("/api/resumes").get_json() == []
    assert len(a.get("/api/resumes").get_json()) == 1


def test_resume_ids_that_do_not_exist_return_404(auth):
    assert auth.get("/resumes/9999/edit").status_code == 404
    assert auth.get("/api/resumes/9999").status_code == 404


def test_security_headers_present(client):
    r = client.get("/")
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert r.headers["X-Frame-Options"] == "SAMEORIGIN"


def test_session_cookie_flags():
    app = create_app("testing")
    assert app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert app.config["SESSION_COOKIE_SAMESITE"] == "Lax"


def test_csrf_protection_enforced_when_enabled():
    import re

    import config
    from app.models import User

    class CsrfConfig(config.TestingConfig):
        WTF_CSRF_ENABLED = True

    config.CONFIGS["csrf_test"] = CsrfConfig
    app = create_app("csrf_test")
    c = app.test_client()
    # no token -> rejected, nothing created
    r = c.post("/register", data={"name": "X Y", "email": "x@y.com", "password": "Passw0rd1",
                                  "confirm": "Passw0rd1"})
    assert r.status_code == 400
    assert db_count(app, User) == 0
    # with token -> accepted
    page = c.get("/register").get_data(as_text=True)
    token = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', page).group(1)
    r = c.post("/register", data={"csrf_token": token, "name": "X Y", "email": "x@y.com",
                                  "password": "Passw0rd1", "confirm": "Passw0rd1"})
    assert r.status_code == 302
    # JSON API writes need the X-CSRFToken header too
    r = c.post("/api/resumes", json=full_payload())
    assert r.status_code == 400 and r.get_json()["ok"] is False
    r = c.post("/api/resumes", json=full_payload(), headers={"X-CSRFToken": token})
    assert r.status_code == 201
    # state-changing HTML routes reject missing tokens as well
    r = c.post("/logout")
    assert r.status_code == 400


def test_oversized_payload_rejected(auth, resume_id, app):
    app.config["MAX_CONTENT_LENGTH"] = 2000
    r = auth.put(f"/api/resumes/{resume_id}", json=full_payload())
    assert r.status_code == 413
