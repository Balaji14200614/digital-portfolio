from app.extensions import db
from app.models import User
from tests.conftest import db_count, login, register


def test_landing_page_loads(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"Create my resume" in r.data


def test_register_success_logs_in_and_hashes_password(client, app):
    r = register(client)
    assert r.status_code == 200
    assert b"Your resumes" in r.data or b"don't have any resumes" in r.data
    with app.app_context():
        user = User.query.filter_by(email="test@example.com").first()
        assert user is not None
        assert user.password_hash != "Passw0rd!x"
        assert user.password_hash.startswith("pbkdf2:sha256")
        assert user.check_password("Passw0rd!x")
        assert not user.check_password("wrong")


def test_register_duplicate_email_rejected(client, app):
    register(client)
    client.post("/logout")
    r = register(client, name="Other")
    assert b"already exists" in r.data
    assert db_count(app, User) == 1


def test_register_email_is_case_insensitive(client, app):
    register(client, email="Case@Example.com")
    assert db_count(app, User, email="case@example.com") == 1


def test_register_validation(client, app):
    r = client.post("/register", data={"name": "A", "email": "bad", "password": "short", "confirm": "nope"})
    assert r.status_code == 200
    assert db_count(app, User) == 0
    assert b"Passwords must match" in r.data


def test_register_password_needs_letter_and_digit(client, app):
    r = client.post("/register", data={"name": "Abc", "email": "a@b.co", "password": "onlyletters",
                                       "confirm": "onlyletters"})
    assert b"letter and one number" in r.data
    assert db_count(app, User) == 0


def test_login_success_and_failure(client):
    register(client)
    client.post("/logout")
    bad = login(client, password="Wrong1234")
    assert b"Invalid email or password" in bad.data
    good = login(client)
    assert b"Hello, Test" in good.data


def test_login_unknown_user_generic_error(client):
    r = login(client, email="nobody@example.com")
    assert b"Invalid email or password" in r.data


def test_logout_requires_post_and_clears_session(client):
    register(client)
    assert client.get("/logout").status_code == 405
    r = client.post("/logout", follow_redirects=True)
    assert b"signed out" in r.data
    assert client.get("/dashboard").status_code == 302


def test_protected_routes_redirect_to_login(client):
    for url in ("/dashboard", "/resumes", "/resumes/new", "/resumes/1/edit", "/resumes/1/pdf"):
        r = client.get(url)
        assert r.status_code == 302
        assert "/login" in r.headers["Location"]


def test_api_requires_authentication_json_401(client):
    r = client.get("/api/resumes")
    assert r.status_code == 401
    assert r.get_json()["ok"] is False


def test_login_next_param_only_allows_local_redirects(client):
    register(client)
    client.post("/logout")
    r = client.post("/login?next=https://evil.example.com/",
                    data={"email": "test@example.com", "password": "Passw0rd!x"})
    assert r.status_code == 302 and "evil.example.com" not in r.headers["Location"]
    client.post("/logout")
    r = client.post("/login?next=//evil.example.com",
                    data={"email": "test@example.com", "password": "Passw0rd!x"})
    assert "evil.example.com" not in r.headers["Location"]
    client.post("/logout")
    r = client.post("/login?next=/resumes",
                    data={"email": "test@example.com", "password": "Passw0rd!x"})
    assert r.headers["Location"].endswith("/resumes")


def test_authenticated_user_redirected_from_login_page(auth):
    assert auth.get("/login").status_code == 302
    assert auth.get("/register").status_code == 302
