from ..extensions import db
from ..models import User
from .resume_service import create_resume
from .sample_data import sample_content
from .validation import clean_resume_data

DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "Demo@1234"


def seed_demo():
    """Create (idempotently) a demo account with one sample resume per template."""
    from .catalog import TEMPLATES
    user = User.query.filter_by(email=DEMO_EMAIL).first()
    if user:
        return f"Demo user already exists: {DEMO_EMAIL}"
    user = User(name="Demo User", email=DEMO_EMAIL)
    user.set_password(DEMO_PASSWORD)
    db.session.add(user)
    db.session.commit()
    for key, meta in TEMPLATES.items():
        data = sample_content()
        data.update(title=f"Sample - {meta['name']}", template=key)
        clean, _ = clean_resume_data(data)
        create_resume(user, clean)
    return f"Created demo user {DEMO_EMAIL} / {DEMO_PASSWORD} with {len(TEMPLATES)} sample resumes."
