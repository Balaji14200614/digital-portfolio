"""REST/JSON API (session-authenticated). All endpoints are scoped to the current user."""
from flask import current_app, jsonify, request
from flask_login import current_user, login_required

from ..extensions import db
from ..models import Resume
from ..services.catalog import TEMPLATES
from ..services.pdf_service import render_resume_html
from ..services.resume_service import apply_data, create_resume, resume_to_dict
from ..services.validation import clean_resume_data
from . import api_bp
from .helpers import get_owned_resume_or_404


def _summary(resume):
    return {
        "id": resume.id, "title": resume.title, "template": resume.template,
        "created_at": resume.created_at.isoformat() + "Z",
        "updated_at": resume.updated_at.isoformat() + "Z",
    }


def _payload():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else None


@api_bp.route("/templates", methods=["GET"])
@login_required
def list_templates():
    return jsonify([{"key": k, "name": v["name"], "description": v["description"]}
                    for k, v in TEMPLATES.items()])


@api_bp.route("/resumes", methods=["GET"])
@login_required
def list_resumes():
    return jsonify([_summary(r) for r in current_user.resumes.all()])


@api_bp.route("/resumes", methods=["POST"])
@login_required
def create():
    raw = _payload()
    if raw is None:
        return jsonify(ok=False, errors=["Request body must be a JSON object."]), 400
    if Resume.query.filter_by(user_id=current_user.id).count() >= current_app.config["MAX_RESUMES_PER_USER"]:
        return jsonify(ok=False, errors=["Resume limit reached."]), 409
    data, errors = clean_resume_data(raw)
    if errors:
        return jsonify(ok=False, errors=errors), 422
    resume = create_resume(current_user, data)
    return jsonify(ok=True, resume=resume_to_dict(resume)), 201


@api_bp.route("/resumes/<int:resume_id>", methods=["GET"])
@login_required
def get_resume(resume_id):
    return jsonify(resume_to_dict(get_owned_resume_or_404(resume_id)))


@api_bp.route("/resumes/<int:resume_id>", methods=["PUT"])
@login_required
def update(resume_id):
    resume = get_owned_resume_or_404(resume_id)
    raw = _payload()
    if raw is None:
        return jsonify(ok=False, errors=["Request body must be a JSON object."]), 400
    data, errors = clean_resume_data(raw)
    if errors:
        return jsonify(ok=False, errors=errors), 422
    apply_data(resume, data)
    db.session.commit()
    return jsonify(ok=True, updated_at=resume.updated_at.isoformat() + "Z", title=resume.title)


@api_bp.route("/resumes/<int:resume_id>", methods=["DELETE"])
@login_required
def delete(resume_id):
    resume = get_owned_resume_or_404(resume_id)
    db.session.delete(resume)
    db.session.commit()
    return jsonify(ok=True)


@api_bp.route("/resumes/<int:resume_id>/preview", methods=["POST"])
@login_required
def live_preview(resume_id):
    """Render unsaved editor data with the chosen template. Nothing is persisted."""
    get_owned_resume_or_404(resume_id)
    raw = _payload()
    if raw is None:
        return jsonify(ok=False, errors=["Request body must be a JSON object."]), 400
    data, _errors = clean_resume_data(raw)  # lenient: always renders what it can
    html = render_resume_html(data, data["template"], preview=True)
    return html, 200, {"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store"}
