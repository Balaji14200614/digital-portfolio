from flask import redirect, render_template, url_for
from flask_login import current_user, login_required

from ..forms import EmptyForm
from ..models import Resume
from ..services.catalog import TEMPLATES
from . import bp


@bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return render_template("landing.html", templates=TEMPLATES)


@bp.route("/dashboard")
@login_required
def dashboard():
    resumes = current_user.resumes.all()
    return render_template(
        "dashboard.html",
        resumes=resumes,
        total=len(resumes),
        last_updated=resumes[0].updated_at if resumes else None,
        templates=TEMPLATES,
        form=EmptyForm(),
    )
