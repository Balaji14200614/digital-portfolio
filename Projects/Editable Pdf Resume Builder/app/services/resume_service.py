"""Business logic: convert between ORM objects and plain dicts, create/duplicate resumes."""
from ..extensions import db
from ..models import (
    Achievement, Certification, Education, Experience, Language, PersonalInformation,
    Project, Resume, Skill, utcnow,
)
from .catalog import DEFAULT_TEMPLATE, SKILL_KEYS


def blank_data(title="Untitled Resume", template=DEFAULT_TEMPLATE, full_name="", email=""):
    return {
        "title": title,
        "template": template,
        "personal": {
            "full_name": full_name, "job_title": "", "email": email, "phone": "",
            "location": "", "linkedin": "", "github": "", "portfolio": "",
        },
        "summary": "",
        "experience": [],
        "education": [],
        "skills": {k: [] for k in SKILL_KEYS},
        "projects": [],
        "certifications": [],
        "languages": [],
        "achievements": [],
        "interests": "",
    }


def resume_to_dict(resume):
    """Serialise a Resume (with every section) into a plain dict used by the editor,
    the REST API and the Jinja resume templates."""
    p = resume.personal
    personal = {
        "full_name": p.full_name if p else "", "job_title": p.job_title if p else "",
        "email": p.email if p else "", "phone": p.phone if p else "",
        "location": p.location if p else "", "linkedin": p.linkedin if p else "",
        "github": p.github if p else "", "portfolio": p.portfolio if p else "",
    }
    skills = {k: [] for k in SKILL_KEYS}
    for s in resume.skills:
        if s.category in skills:
            skills[s.category].append(s.name)
    return {
        "id": resume.id,
        "title": resume.title,
        "template": resume.template,
        "created_at": resume.created_at.isoformat() + "Z",
        "updated_at": resume.updated_at.isoformat() + "Z",
        "personal": personal,
        "summary": resume.summary or "",
        "experience": [
            {"company": e.company, "role": e.role, "location": e.location,
             "start_date": e.start_date, "end_date": e.end_date, "is_current": e.is_current,
             "responsibilities": e.responsibilities}
            for e in resume.experiences
        ],
        "education": [
            {"institution": e.institution, "degree": e.degree, "department": e.department,
             "graduation_year": e.graduation_year, "grade": e.grade}
            for e in resume.educations
        ],
        "skills": skills,
        "projects": [
            {"title": p_.title, "description": p_.description, "technologies": p_.technologies,
             "url": p_.url} for p_ in resume.projects
        ],
        "certifications": [
            {"name": c.name, "issuer": c.issuer, "year": c.year} for c in resume.certifications
        ],
        "languages": [{"name": l.name, "proficiency": l.proficiency} for l in resume.languages],
        "achievements": [{"text": a.text} for a in resume.achievements],
        "interests": resume.interests or "",
    }


def apply_data(resume, data):
    """Write *validated* data (see validation.clean_resume_data) onto a Resume,
    replacing all child rows. Caller commits."""
    resume.title = data["title"]
    resume.template = data["template"]
    resume.summary = data["summary"]
    resume.interests = data["interests"]

    if resume.personal is None:
        resume.personal = PersonalInformation()
    for field, value in data["personal"].items():
        setattr(resume.personal, field, value)

    resume.experiences = [Experience(position=i, **e) for i, e in enumerate(data["experience"])]
    resume.educations = [Education(position=i, **e) for i, e in enumerate(data["education"])]
    resume.projects = [Project(position=i, **e) for i, e in enumerate(data["projects"])]
    resume.certifications = [Certification(position=i, **e) for i, e in enumerate(data["certifications"])]
    resume.languages = [Language(position=i, **e) for i, e in enumerate(data["languages"])]
    resume.achievements = [Achievement(position=i, **e) for i, e in enumerate(data["achievements"])]

    skills, position = [], 0
    for key in SKILL_KEYS:
        for name in data["skills"].get(key, []):
            skills.append(Skill(category=key, name=name, position=position))
            position += 1
    resume.skills = skills
    resume.updated_at = utcnow()


def create_resume(user, data):
    resume = Resume(user_id=user.id, title=data["title"], template=data["template"])
    apply_data(resume, data)
    db.session.add(resume)
    db.session.commit()
    return resume


def duplicate_resume(resume):
    data = resume_to_dict(resume)
    title = f"{resume.title} (Copy)"
    data["title"] = title[:150]
    clone = Resume(user_id=resume.user_id, title=data["title"], template=resume.template)
    apply_data(clone, data)
    db.session.add(clone)
    db.session.commit()
    return clone
