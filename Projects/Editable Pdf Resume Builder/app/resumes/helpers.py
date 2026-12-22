from flask import abort
from flask_login import current_user

from ..models import Resume


def get_owned_resume_or_404(resume_id):
    """Ownership check: a resume that belongs to someone else looks like it does not exist."""
    resume = Resume.query.filter_by(id=resume_id, user_id=current_user.id).first()
    if resume is None:
        abort(404)
    return resume
