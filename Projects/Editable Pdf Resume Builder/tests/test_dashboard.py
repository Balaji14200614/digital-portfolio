from tests.conftest import create_resume_via_form, register


def test_dashboard_empty_state(auth):
    r = auth.get("/dashboard")
    assert r.status_code == 200
    assert b"don't have any resumes" in r.data
    assert b'id="statTotal">0<' in r.data


def test_dashboard_counts_and_lists_resumes(auth):
    create_resume_via_form(auth, "Alpha")
    create_resume_via_form(auth, "Beta", "modern")
    r = auth.get("/dashboard")
    assert b'id="statTotal">2<' in r.data
    assert b"Alpha" in r.data and b"Beta" in r.data
    assert b"Created" in r.data and b"Modified" in r.data


def test_dashboard_only_shows_own_resumes(auth, other_client):
    create_resume_via_form(auth, "Private Title XYZ")
    register(other_client, name="Other", email="other@example.com")
    r = other_client.get("/dashboard")
    assert b"Private Title XYZ" not in r.data
    assert b'id="statTotal">0<' in r.data


def test_manage_page_search_sort_filter(auth):
    create_resume_via_form(auth, "Backend CV", "classic")
    create_resume_via_form(auth, "Design CV", "modern")
    r = auth.get("/resumes?q=backend")
    assert b"Backend CV" in r.data and b"Design CV" not in r.data
    r = auth.get("/resumes?template=modern")
    assert b"Design CV" in r.data and b"Backend CV" not in r.data
    r = auth.get("/resumes?sort=title")
    assert r.status_code == 200
    assert r.data.index(b"Backend CV") < r.data.index(b"Design CV")
    r = auth.get("/resumes?q=%25")  # literal percent sign must not act as a wildcard
    assert b"No resumes found" in r.data


def test_pages_render(auth, resume_id):
    for url in ("/resumes/new", "/resumes", f"/resumes/{resume_id}/edit",
                f"/resumes/{resume_id}/preview", f"/resumes/{resume_id}/templates",
                f"/resumes/{resume_id}/render"):
        assert auth.get(url).status_code == 200, url


def test_404_page(auth):
    r = auth.get("/nope")
    assert r.status_code == 404
