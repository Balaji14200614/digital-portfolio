"""HTML routes for creating, editing, previewing and exporting resumes."""
from flask import (
    Response, abort, current_app, flash, redirect, render_template, request, url_for,
)
from flask_login import current_user, login_required
from sqlalchemy import func

from ..extensions import db
from ..forms import EmptyForm, NewResumeForm, RenameForm
from ..models import Resume
from ..services.catalog import (
    DEFAULT_TEMPLATE, PROFICIENCY_LEVELS, SKILL_CATEGORIES, TEMPLATES,
)
from ..services.pdf_service import (
    PDFUnavailableError, generate_pdf, pdf_filename, render_resume_html,
)
from ..services.resume_service import (
    blank_data, create_resume, duplicate_resume, resume_to_dict,
)
from ..services.sample_data import sample_content
from ..services.validation import clean_resume_data
from . import bp
from .helpers import get_owned_resume_or_404


def _resume_limit_reached():
    count = Resume.query.filter_by(user_id=current_user.id).count()
    return count >= current_app.config["MAX_RESUMES_PER_USER"]


@bp.route("/resumes")
@login_required
def manage():
    q = (request.args.get("q") or "").strip()
    sort = request.args.get("sort", "updated")
    tpl = request.args.get("template", "")
    query = Resume.query.filter_by(user_id=current_user.id)
    if q:
        like = "%" + q.replace("%", r"\%").replace("_", r"\_") + "%"
        query = query.filter(Resume.title.ilike(like, escape="\\"))
    if tpl in TEMPLATES:
        query = query.filter_by(template=tpl)
    order = {
        "updated": Resume.updated_at.desc(),
        "created": Resume.created_at.desc(),
        "title": func.lower(Resume.title).asc(),
    }.get(sort, Resume.updated_at.desc())
    resumes = query.order_by(order).all()
    return render_template(
        "resumes/manage.html", resumes=resumes, q=q, sort=sort, tpl=tpl, templates=TEMPLATES,
        form=EmptyForm(), rename_form=RenameForm(),
    )


@bp.route("/resumes/new", methods=["GET", "POST"])
@login_required
def new():
    form = NewResumeForm()
    if request.method == "GET":
        form.template.data = request.args.get("template", DEFAULT_TEMPLATE)
    if form.validate_on_submit():
        if _resume_limit_reached():
            flash("You have reached the maximum number of resumes. Delete one to create another.",
                  "warning")
            return redirect(url_for("resumes.manage"))
        if form.use_sample.data:
            data = sample_content()
            data.update(title=form.title.data.strip(), template=form.template.data)
        else:
            data = blank_data(form.title.data.strip(), form.template.data,
                              current_user.name, current_user.email)
        clean, _errors = clean_resume_data(data)
        resume = create_resume(current_user, clean)
        flash("Resume created. Start filling in your details.", "success")
        return redirect(url_for("resumes.edit", resume_id=resume.id))
    return render_template("resumes/new.html", form=form, templates=TEMPLATES)


@bp.route("/resumes/<int:resume_id>/edit")
@login_required
def edit(resume_id):
    resume = get_owned_resume_or_404(resume_id)
    return render_template(
        "resumes/editor.html", resume=resume, data=resume_to_dict(resume), templates=TEMPLATES,
        skill_categories=SKILL_CATEGORIES, proficiency_levels=PROFICIENCY_LEVELS,
    )


@bp.route("/resumes/<int:resume_id>/preview")
@login_required
def preview(resume_id):
    resume = get_owned_resume_or_404(resume_id)
    tpl = request.args.get("template", resume.template)
    if tpl not in TEMPLATES:
        abort(404)
    return render_template("resumes/preview.html", resume=resume, tpl=tpl, templates=TEMPLATES,
                           form=EmptyForm())


@bp.route("/resumes/<int:resume_id>/render")
@login_required
def render_html(resume_id):
    """Raw resume HTML for the saved data (used inside preview iframes)."""
    resume = get_owned_resume_or_404(resume_id)
    tpl = request.args.get("template", resume.template)
    if tpl not in TEMPLATES:
        abort(404)
    return render_resume_html(resume_to_dict(resume), tpl, preview=True)


@bp.route("/resumes/<int:resume_id>/templates", methods=["GET", "POST"])
@login_required
def choose_template(resume_id):
    resume = get_owned_resume_or_404(resume_id)
    if request.method == "POST":
        form = EmptyForm()
        if form.validate_on_submit():
            tpl = request.form.get("template")
            if tpl not in TEMPLATES:
                flash("Please choose a valid template.", "danger")
            else:
                resume.template = tpl
                resume.touch()
                db.session.commit()
                flash(f"Template changed to {TEMPLATES[tpl]['name']}.", "success")
                return redirect(request.form.get("next_page") == "edit"
                                and url_for("resumes.edit", resume_id=resume.id)
                                or url_for("resumes.preview", resume_id=resume.id))
    return render_template("resumes/templates.html", resume=resume, templates=TEMPLATES,
                           form=EmptyForm())


@bp.route("/resumes/<int:resume_id>/pdf")
@login_required
def download_pdf(resume_id):
    resume = get_owned_resume_or_404(resume_id)
    tpl = request.args.get("template", resume.template)
    if tpl not in TEMPLATES:
        abort(404)
    data = resume_to_dict(resume)
    try:
        pdf = generate_pdf(data, tpl)
    except PDFUnavailableError as exc:
        current_app.logger.error("PDF generation unavailable: %s", exc)
        return render_template("errors/pdf_unavailable.html", detail=str(exc)), 503
    disposition = "inline" if request.args.get("inline") else "attachment"
    return Response(
        pdf,
        mimetype="application/pdf",
        headers={
            "Content-Disposition": f'{disposition}; filename="{pdf_filename(data)}"',
            "Cache-Control": "no-store",
        },
    )


@bp.route("/resumes/<int:resume_id>/duplicate", methods=["POST"])
@login_required
def duplicate(resume_id):
    resume = get_owned_resume_or_404(resume_id)
    if not EmptyForm().validate_on_submit():
        abort(400)
    if _resume_limit_reached():
        flash("You have reached the maximum number of resumes.", "warning")
        return redirect(url_for("resumes.manage"))
    clone = duplicate_resume(resume)
    flash(f'Created "{clone.title}".', "success")
    return redirect(request.form.get("next") if request.form.get("next") in ("/dashboard", "/resumes")
                    else url_for("resumes.manage"))


@bp.route("/resumes/<int:resume_id>/rename", methods=["POST"])
@login_required
def rename(resume_id):
    resume = get_owned_resume_or_404(resume_id)
    form = RenameForm()
    if form.validate_on_submit():
        resume.title = form.title.data.strip()
        resume.touch()
        db.session.commit()
        flash("Resume renamed.", "success")
    else:
        flash("Enter a title of up to 150 characters.", "danger")
    return redirect(url_for("resumes.manage"))


@bp.route("/resumes/<int:resume_id>/delete", methods=["POST"])
@login_required
def delete(resume_id):
    resume = get_owned_resume_or_404(resume_id)
    if not EmptyForm().validate_on_submit():
        abort(400)
    title = resume.title
    db.session.delete(resume)
    db.session.commit()
    flash(f'Deleted "{title}".', "info")
    return redirect(request.form.get("next") if request.form.get("next") in ("/dashboard", "/resumes")
                    else url_for("resumes.manage"))
