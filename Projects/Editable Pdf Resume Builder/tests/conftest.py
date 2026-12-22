import pytest

from app import create_app
from app.extensions import db
from app.services.sample_data import sample_content


@pytest.fixture()
def app():
    app = create_app("testing")
    # NOTE: no app context is kept open during the test. Each request then gets its own
    # context (like production), so flask.g / Flask-Login state cannot leak between clients.
    with app.app_context():
        db.drop_all()
        db.create_all()
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def other_client(app):
    """A second, independent browser session."""
    return app.test_client()


def db_count(app, model, **filters):
    with app.app_context():
        return model.query.filter_by(**filters).count()


def db_attr(app, model, pk, attr):
    with app.app_context():
        return getattr(db.session.get(model, pk), attr)


def register(client, name="Test User", email="test@example.com", password="Passw0rd!x"):
    return client.post(
        "/register",
        data={"name": name, "email": email, "password": password, "confirm": password},
        follow_redirects=True,
    )


def login(client, email="test@example.com", password="Passw0rd!x"):
    return client.post("/login", data={"email": email, "password": password}, follow_redirects=True)


@pytest.fixture()
def auth(client):
    register(client)
    return client


def create_resume_via_form(client, title="My Resume", template="classic", sample=False):
    data = {"title": title, "template": template}
    if sample:
        data["use_sample"] = "y"
    resp = client.post("/resumes/new", data=data, follow_redirects=False)
    assert resp.status_code == 302, resp.get_data(as_text=True)
    return int(resp.headers["Location"].split("/")[2])


def full_payload(**overrides):
    payload = sample_content()
    payload.update(title="Payload Resume", template="classic")
    payload.update(overrides)
    return payload


@pytest.fixture()
def resume_id(auth):
    return create_resume_via_form(auth, "Primary", "classic", sample=True)
