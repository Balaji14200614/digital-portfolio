import io

import pytest

from app.services.catalog import TEMPLATES
from app.services.pdf_service import PDFUnavailableError, generate_pdf, pdf_filename
from tests.conftest import full_payload

pypdf = pytest.importorskip("pypdf")


def _extract(pdf_bytes):
    reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
    return reader, "\n".join(page.extract_text() or "" for page in reader.pages)


@pytest.fixture(autouse=True)
def _require_weasyprint(app):
    try:
        with app.test_request_context():
            generate_pdf({"title": "x", "template": "classic", "personal": {}, "skills": {},
                          "experience": [], "education": [], "projects": [], "certifications": [],
                          "languages": [], "achievements": [], "summary": "", "interests": ""})
    except PDFUnavailableError as exc:  # pragma: no cover
        pytest.skip(f"WeasyPrint native libraries unavailable: {exc}")


def test_pdf_download_response(auth, resume_id):
    r = auth.get(f"/resumes/{resume_id}/pdf")
    assert r.status_code == 200
    assert r.mimetype == "application/pdf"
    assert r.data.startswith(b"%PDF")
    assert 'attachment; filename="Alex_Morgan_Resume.pdf"' == r.headers["Content-Disposition"]


def test_pdf_inline_mode(auth, resume_id):
    r = auth.get(f"/resumes/{resume_id}/pdf?inline=1")
    assert r.headers["Content-Disposition"].startswith("inline;")


def test_pdf_is_a4_with_selectable_text(auth, resume_id):
    r = auth.get(f"/resumes/{resume_id}/pdf")
    reader, text = _extract(r.data)
    box = reader.pages[0].mediabox
    assert round(float(box.width) / 72 * 25.4) == 210
    assert round(float(box.height) / 72 * 25.4) == 297
    for expected in ("Alex Morgan", "BrightPath Software", "FastAPI", "University of Texas"):
        assert expected in text


@pytest.mark.parametrize("key", list(TEMPLATES))
def test_every_template_generates_pdf(auth, resume_id, key):
    r = auth.get(f"/resumes/{resume_id}/pdf?template={key}")
    assert r.status_code == 200 and r.data.startswith(b"%PDF")
    _reader, text = _extract(r.data)
    assert "Alex Morgan" in text and "Python" in text


def test_pdf_template_override_does_not_change_saved_template(auth, resume_id):
    auth.get(f"/resumes/{resume_id}/pdf?template=developer")
    assert auth.get(f"/api/resumes/{resume_id}").get_json()["template"] == "classic"


def test_pdf_unknown_template_404(auth, resume_id):
    assert auth.get(f"/resumes/{resume_id}/pdf?template=bogus").status_code == 404


def test_multi_page_pdf_for_long_resume(auth, resume_id):
    payload = full_payload()
    base = payload["experience"][0]
    payload["experience"] = [dict(base, company=f"Company {i}", responsibilities="\n".join(
        f"Accomplished meaningful task number {n} for company {i} with measurable impact" for n in range(8)))
        for i in range(12)]
    auth.put(f"/api/resumes/{resume_id}", json=payload)
    for key in TEMPLATES:
        r = auth.get(f"/resumes/{resume_id}/pdf?template={key}")
        reader, text = _extract(r.data)
        assert len(reader.pages) >= 3, key
        assert "Company 11" in text, key  # nothing clipped on the last page
        assert "Accomplished meaningful task number 7 for company 11" in text, key


def test_pdf_filename_sanitised():
    assert pdf_filename({"personal": {"full_name": "Zoë O'Brien / Jr."}}) == "Zoe_O_Brien_Jr_Resume.pdf"
    assert pdf_filename({"personal": {"full_name": ""}, "title": "My CV"}) == "My_CV_Resume.pdf"
    assert pdf_filename({"personal": {"full_name": "../../etc/passwd"}}) == "etc_passwd_Resume.pdf"


def test_pdf_unavailable_shows_helpful_page(auth, resume_id, monkeypatch):
    import app.resumes.routes as routes

    def boom(*_a, **_k):
        raise PDFUnavailableError("no pango")
    monkeypatch.setattr(routes, "generate_pdf", boom)
    r = auth.get(f"/resumes/{resume_id}/pdf")
    assert r.status_code == 503 and b"PDF engine is not available" in r.data


def test_pdf_of_empty_resume_still_works(auth):
    from tests.conftest import create_resume_via_form
    rid = create_resume_via_form(auth, "Empty")
    r = auth.get(f"/resumes/{rid}/pdf")
    assert r.status_code == 200 and r.data.startswith(b"%PDF")
