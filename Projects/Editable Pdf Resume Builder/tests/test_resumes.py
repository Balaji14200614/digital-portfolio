import time

from app.extensions import db
from app.models import (
    Achievement, Certification, Education, Experience, Language, PersonalInformation,
    Project, Resume, Skill,
)
from app.services.catalog import TEMPLATES
from tests.conftest import create_resume_via_form, db_attr, db_count, full_payload, register


# ---------- creation ----------
def test_create_blank_resume_prefills_account_details(auth):
    rid = create_resume_via_form(auth, "Blank One")
    data = auth.get(f"/api/resumes/{rid}").get_json()
    assert data["title"] == "Blank One"
    assert data["personal"]["full_name"] == "Test User"
    assert data["personal"]["email"] == "test@example.com"
    assert data["experience"] == []


def test_create_resume_with_sample_content_persists_all_sections(auth):
    rid = create_resume_via_form(auth, "With Sample", "developer", sample=True)
    data = auth.get(f"/api/resumes/{rid}").get_json()
    assert data["template"] == "developer"
    assert data["personal"]["full_name"] == "Alex Morgan"
    assert len(data["experience"]) == 2 and len(data["education"]) == 2
    assert len(data["projects"]) == 3 and len(data["certifications"]) == 2
    assert len(data["languages"]) == 2 and len(data["achievements"]) == 3
    assert data["skills"]["programming"] == ["Python", "SQL", "JavaScript"]
    assert data["interests"]


def test_create_resume_requires_title_and_valid_template(auth, app):
    r = auth.post("/resumes/new", data={"title": "", "template": "classic"})
    assert r.status_code == 200 and db_count(app, Resume) == 0
    r = auth.post("/resumes/new", data={"title": "X", "template": "nonexistent"})
    assert r.status_code == 200 and db_count(app, Resume) == 0


def test_resume_limit_enforced(auth, app):
    app.config["MAX_RESUMES_PER_USER"] = 2
    create_resume_via_form(auth, "1")
    create_resume_via_form(auth, "2")
    r = auth.post("/resumes/new", data={"title": "3", "template": "classic"}, follow_redirects=True)
    assert b"maximum number of resumes" in r.data
    assert db_count(app, Resume) == 2


# ---------- editing & persistence ----------
def test_edit_resume_via_api_persists_every_section(auth, resume_id):
    payload = full_payload(title="Edited", template="modern")
    payload["personal"]["full_name"] = "Jordan Lee"
    payload["summary"] = "New **summary**"
    payload["experience"] = [{"company": "Acme", "role": "Dev", "location": "NYC", "start_date": "2021-01",
                              "end_date": "2022-02", "is_current": False, "responsibilities": "Did A\nDid B"}]
    r = auth.put(f"/api/resumes/{resume_id}", json=payload)
    assert r.status_code == 200 and r.get_json()["ok"] is True

    data = auth.get(f"/api/resumes/{resume_id}").get_json()
    assert data["title"] == "Edited" and data["template"] == "modern"
    assert data["personal"]["full_name"] == "Jordan Lee"
    assert data["summary"] == "New **summary**"
    assert [e["company"] for e in data["experience"]] == ["Acme"]
    assert data["experience"][0]["responsibilities"] == "Did A\nDid B"


def test_edit_persists_in_database_rows(auth, resume_id, app):
    auth.put(f"/api/resumes/{resume_id}", json=full_payload())
    with app.app_context():
        resume = db.session.get(Resume, resume_id)
        assert resume.personal.full_name == "Alex Morgan"
    assert db_count(app, Experience, resume_id=resume_id) == 2
    assert db_count(app, Education, resume_id=resume_id) == 2
    assert db_count(app, Skill, resume_id=resume_id) == 19
    assert db_count(app, Project, resume_id=resume_id) == 3
    assert db_count(app, Certification, resume_id=resume_id) == 2
    assert db_count(app, Language, resume_id=resume_id) == 2
    assert db_count(app, Achievement, resume_id=resume_id) == 3


def test_edit_replaces_rather_than_duplicates_children(auth, resume_id, app):
    for _ in range(3):
        assert auth.put(f"/api/resumes/{resume_id}", json=full_payload()).status_code == 200
    assert db_count(app, Experience, resume_id=resume_id) == 2
    assert db_count(app, PersonalInformation, resume_id=resume_id) == 1


def test_removing_entries_deletes_rows(auth, resume_id):
    payload = full_payload()
    payload["experience"] = payload["experience"][:1]
    payload["projects"] = []
    auth.put(f"/api/resumes/{resume_id}", json=payload)
    data = auth.get(f"/api/resumes/{resume_id}").get_json()
    assert len(data["experience"]) == 1 and data["projects"] == []


def test_entry_order_is_preserved(auth, resume_id):
    payload = full_payload()
    payload["education"] = list(reversed(payload["education"]))
    auth.put(f"/api/resumes/{resume_id}", json=payload)
    data = auth.get(f"/api/resumes/{resume_id}").get_json()
    assert data["education"][0]["institution"] == "Westlake High School"


def test_blank_entries_are_dropped(auth, resume_id):
    payload = full_payload()
    payload["experience"].append({"company": "", "role": "", "responsibilities": ""})
    payload["achievements"].append({"text": "   "})
    auth.put(f"/api/resumes/{resume_id}", json=payload)
    data = auth.get(f"/api/resumes/{resume_id}").get_json()
    assert len(data["experience"]) == 2 and len(data["achievements"]) == 3


def test_modification_timestamp_updates_on_edit(auth, resume_id):
    before = auth.get(f"/api/resumes/{resume_id}").get_json()
    time.sleep(0.05)
    auth.put(f"/api/resumes/{resume_id}", json=full_payload(title="Changed"))
    after = auth.get(f"/api/resumes/{resume_id}").get_json()
    assert after["updated_at"] > before["updated_at"]
    assert after["created_at"] == before["created_at"]


# ---------- validation ----------
def test_validation_errors_return_422_and_do_not_save(auth, resume_id):
    payload = full_payload()
    payload["personal"]["email"] = "not-an-email"
    payload["personal"]["full_name"] = ""
    payload["summary"] = "x" * 1001
    payload["experience"][0]["start_date"] = "2022-05"
    payload["experience"][0]["end_date"] = "2021-01"
    payload["experience"][0]["is_current"] = False
    payload["education"][0]["graduation_year"] = "20x4"
    payload["personal"]["github"] = "javascript:alert(1)"
    r = auth.put(f"/api/resumes/{resume_id}", json=payload)
    assert r.status_code == 422
    errors = " ".join(r.get_json()["errors"])
    for expected in ("Email address is not valid", "Full name is required", "at most 1000",
                     "end date is before", "4-digit year", "GitHub"):
        assert expected in errors, expected
    assert auth.get(f"/api/resumes/{resume_id}").get_json()["personal"]["full_name"] == "Alex Morgan"


def test_url_normalisation_and_rejection(auth, resume_id):
    payload = full_payload()
    payload["personal"]["linkedin"] = "linkedin.com/in/someone"
    assert auth.put(f"/api/resumes/{resume_id}", json=payload).status_code == 200
    assert auth.get(f"/api/resumes/{resume_id}").get_json()["personal"]["linkedin"] == "https://linkedin.com/in/someone"
    payload["personal"]["portfolio"] = "ftp://example.com"
    assert auth.put(f"/api/resumes/{resume_id}", json=payload).status_code == 422


def test_current_job_clears_end_date(auth, resume_id):
    payload = full_payload()
    payload["experience"][0].update(is_current=True, end_date="2023-01")
    auth.put(f"/api/resumes/{resume_id}", json=payload)
    exp = auth.get(f"/api/resumes/{resume_id}").get_json()["experience"][0]
    assert exp["is_current"] is True and exp["end_date"] == ""


def test_unknown_template_rejected(auth, resume_id):
    r = auth.put(f"/api/resumes/{resume_id}", json=full_payload(template="hax"))
    assert r.status_code == 422


def test_api_rejects_non_json_body(auth, resume_id):
    r = auth.put(f"/api/resumes/{resume_id}", data="plain", content_type="text/plain")
    assert r.status_code == 400


def test_skills_string_input_is_split_and_deduplicated(auth, resume_id):
    payload = full_payload()
    payload["skills"] = {"technical": "A, B, a, , C"}
    auth.put(f"/api/resumes/{resume_id}", json=payload)
    assert auth.get(f"/api/resumes/{resume_id}").get_json()["skills"]["technical"] == ["A", "B", "C"]


# ---------- rename / duplicate / delete ----------
def test_rename_resume(auth, resume_id):
    r = auth.post(f"/resumes/{resume_id}/rename", data={"title": "Renamed"}, follow_redirects=True)
    assert b"Resume renamed" in r.data
    assert auth.get(f"/api/resumes/{resume_id}").get_json()["title"] == "Renamed"


def test_duplicate_resume_copies_everything(auth, resume_id, app):
    r = auth.post(f"/resumes/{resume_id}/duplicate", follow_redirects=True)
    assert b"Primary (Copy)" in r.data
    from app.services.resume_service import resume_to_dict
    with app.app_context():
        resumes = Resume.query.order_by(Resume.id).all()
        assert len(resumes) == 2
        original, clone = resumes
        assert clone.id != original.id
        a, b = resume_to_dict(original), resume_to_dict(clone)
        clone_id, clone_title, original_id = clone.id, clone.title, original.id
    for key in ("personal", "summary", "experience", "education", "skills", "projects",
                "certifications", "languages", "achievements", "interests", "template"):
        assert a[key] == b[key], key
    assert clone_title == "Primary (Copy)"
    # editing the copy must not touch the original
    auth.put(f"/api/resumes/{clone_id}", json=full_payload(title="Clone edited"))
    assert db_attr(app, Resume, original_id, "title") == "Primary"


def test_delete_resume_removes_all_child_rows(auth, resume_id, app):
    r = auth.post(f"/resumes/{resume_id}/delete", follow_redirects=True)
    assert b"Deleted" in r.data
    assert db_count(app, Resume) == 0
    for model in (PersonalInformation, Experience, Education, Skill, Project, Certification,
                  Language, Achievement):
        assert db_count(app, model) == 0, model.__name__


def test_delete_via_api(auth, resume_id):
    assert auth.delete(f"/api/resumes/{resume_id}").get_json()["ok"] is True
    assert auth.get(f"/api/resumes/{resume_id}").status_code == 404


def test_api_create_and_list(auth):
    r = auth.post("/api/resumes", json=full_payload(title="Via API"))
    assert r.status_code == 201
    listing = auth.get("/api/resumes").get_json()
    assert [x["title"] for x in listing] == ["Via API"]


def test_api_template_catalog(auth):
    keys = [t["key"] for t in auth.get("/api/templates").get_json()]
    assert sorted(keys) == sorted(TEMPLATES) and len(keys) == 5


# ---------- templates & live preview ----------
def test_template_switching_persists(auth, resume_id):
    for key in TEMPLATES:
        r = auth.post(f"/resumes/{resume_id}/templates", data={"template": key}, follow_redirects=True)
        assert r.status_code == 200
        assert auth.get(f"/api/resumes/{resume_id}").get_json()["template"] == key


def test_template_switch_rejects_unknown(auth, resume_id):
    r = auth.post(f"/resumes/{resume_id}/templates", data={"template": "bogus"})
    assert r.status_code == 200 and b"valid template" in r.data
    assert auth.get(f"/api/resumes/{resume_id}").get_json()["template"] == "classic"


def test_template_switch_does_not_change_data(auth, resume_id):
    before = auth.get(f"/api/resumes/{resume_id}").get_json()
    auth.post(f"/resumes/{resume_id}/templates", data={"template": "two_column"})
    after = auth.get(f"/api/resumes/{resume_id}").get_json()
    for key in ("personal", "experience", "education", "skills", "projects"):
        assert before[key] == after[key]


def test_preview_page_with_template_override_does_not_persist(auth, resume_id):
    r = auth.get(f"/resumes/{resume_id}/preview?template=developer")
    assert r.status_code == 200 and b"Use Software Developer" in r.data
    assert auth.get(f"/api/resumes/{resume_id}").get_json()["template"] == "classic"
    assert auth.get(f"/resumes/{resume_id}/preview?template=bogus").status_code == 404


def test_every_template_renders_same_saved_data(auth, resume_id):
    for key in TEMPLATES:
        r = auth.get(f"/resumes/{resume_id}/render?template={key}")
        assert r.status_code == 200, key
        html = r.get_data(as_text=True)
        assert "Alex Morgan" in html and "BrightPath Software" in html, key
        assert "Python" in html and "University of Texas" in html, key
    layouts = {auth.get(f"/resumes/{resume_id}/render?template={k}").get_data(as_text=True) for k in TEMPLATES}
    assert len(layouts) == 5  # five genuinely different layouts


def test_live_preview_renders_unsaved_data_without_saving(auth, resume_id):
    payload = full_payload()
    payload["personal"]["full_name"] = "Unsaved Name"
    payload["template"] = "modern"
    r = auth.post(f"/api/resumes/{resume_id}/preview", json=payload)
    assert r.status_code == 200 and "text/html" in r.content_type
    assert b"Unsaved Name" in r.data
    assert auth.get(f"/api/resumes/{resume_id}").get_json()["personal"]["full_name"] == "Alex Morgan"


def test_live_preview_is_lenient_with_invalid_input(auth, resume_id):
    r = auth.post(f"/api/resumes/{resume_id}/preview", json={"personal": {"email": "bad"}, "template": "ats"})
    assert r.status_code == 200


def test_live_preview_escapes_html(auth, resume_id):
    payload = full_payload()
    payload["personal"]["full_name"] = "<script>alert(1)</script>"
    payload["summary"] = "<img src=x onerror=alert(1)> **bold**"
    for key in TEMPLATES:
        payload["template"] = key
        html = auth.post(f"/api/resumes/{resume_id}/preview", json=payload).get_data(as_text=True)
        assert "<script>alert(1)</script>" not in html, key
        assert "<img src=x" not in html, key
        assert "&lt;script&gt;" in html, key


def test_rich_text_formatting_rendered(auth, resume_id):
    payload = full_payload()
    payload["summary"] = "Hello **bold** and *italic*"
    html = auth.post(f"/api/resumes/{resume_id}/preview", json=payload).get_data(as_text=True)
    assert "<strong>bold</strong>" in html and "<em>italic</em>" in html


def test_editor_page_embeds_resume_data(auth, resume_id):
    html = auth.get(f"/resumes/{resume_id}/edit").get_data(as_text=True)
    assert 'id="resume-data"' in html and "Alex Morgan" in html
    assert 'id="saveBtn"' in html and "tpl-experience" in html
