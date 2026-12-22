"""SQLAlchemy models for the Resume Builder."""
import sqlite3
from datetime import datetime, timezone

from flask import current_app
from flask_login import UserMixin
from sqlalchemy import event
from sqlalchemy.engine import Engine
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db


@event.listens_for(Engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, _record):
    """SQLite ignores foreign keys unless this pragma is enabled per connection."""
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def utcnow():
    """Naive UTC timestamp (SQLite does not store tz info)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    resumes = db.relationship(
        "Resume", backref="user", cascade="all, delete-orphan",
        order_by="Resume.updated_at.desc()", lazy="dynamic",
    )

    def set_password(self, password):
        method = current_app.config.get("PASSWORD_HASH_METHOD", "pbkdf2:sha256")
        self.password_hash = generate_password_hash(password, method=method)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.id} {self.email}>"


class Resume(db.Model):
    __tablename__ = "resumes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title = db.Column(db.String(150), nullable=False)
    template = db.Column(db.String(30), nullable=False, default="classic")
    summary = db.Column(db.Text, nullable=False, default="")
    interests = db.Column(db.Text, nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    personal = db.relationship(
        "PersonalInformation", backref="resume", uselist=False, cascade="all, delete-orphan"
    )
    experiences = db.relationship(
        "Experience", backref="resume", cascade="all, delete-orphan", order_by="Experience.position"
    )
    educations = db.relationship(
        "Education", backref="resume", cascade="all, delete-orphan", order_by="Education.position"
    )
    skills = db.relationship(
        "Skill", backref="resume", cascade="all, delete-orphan", order_by="Skill.position"
    )
    projects = db.relationship(
        "Project", backref="resume", cascade="all, delete-orphan", order_by="Project.position"
    )
    certifications = db.relationship(
        "Certification", backref="resume", cascade="all, delete-orphan",
        order_by="Certification.position",
    )
    languages = db.relationship(
        "Language", backref="resume", cascade="all, delete-orphan", order_by="Language.position"
    )
    achievements = db.relationship(
        "Achievement", backref="resume", cascade="all, delete-orphan",
        order_by="Achievement.position",
    )

    def touch(self):
        self.updated_at = utcnow()


class _ChildMixin:
    """Shared columns for entities owned by a resume."""

    id = db.Column(db.Integer, primary_key=True)
    resume_id = db.Column(
        db.Integer, db.ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    position = db.Column(db.Integer, nullable=False, default=0)


class PersonalInformation(db.Model):
    __tablename__ = "personal_information"

    id = db.Column(db.Integer, primary_key=True)
    resume_id = db.Column(
        db.Integer, db.ForeignKey("resumes.id", ondelete="CASCADE"),
        nullable=False, unique=True,
    )
    full_name = db.Column(db.String(120), nullable=False, default="")
    job_title = db.Column(db.String(120), nullable=False, default="")
    email = db.Column(db.String(255), nullable=False, default="")
    phone = db.Column(db.String(40), nullable=False, default="")
    location = db.Column(db.String(120), nullable=False, default="")
    linkedin = db.Column(db.String(255), nullable=False, default="")
    github = db.Column(db.String(255), nullable=False, default="")
    portfolio = db.Column(db.String(255), nullable=False, default="")


class Experience(_ChildMixin, db.Model):
    __tablename__ = "experiences"

    company = db.Column(db.String(150), nullable=False, default="")
    role = db.Column(db.String(150), nullable=False, default="")
    location = db.Column(db.String(120), nullable=False, default="")
    start_date = db.Column(db.String(7), nullable=False, default="")  # YYYY-MM
    end_date = db.Column(db.String(7), nullable=False, default="")  # YYYY-MM
    is_current = db.Column(db.Boolean, nullable=False, default=False)
    responsibilities = db.Column(db.Text, nullable=False, default="")


class Education(_ChildMixin, db.Model):
    __tablename__ = "educations"

    institution = db.Column(db.String(150), nullable=False, default="")
    degree = db.Column(db.String(150), nullable=False, default="")
    department = db.Column(db.String(150), nullable=False, default="")
    graduation_year = db.Column(db.String(4), nullable=False, default="")
    grade = db.Column(db.String(40), nullable=False, default="")  # CGPA / percentage


class Skill(_ChildMixin, db.Model):
    __tablename__ = "skills"

    category = db.Column(db.String(30), nullable=False)
    name = db.Column(db.String(80), nullable=False)


class Project(_ChildMixin, db.Model):
    __tablename__ = "projects"

    title = db.Column(db.String(150), nullable=False, default="")
    description = db.Column(db.Text, nullable=False, default="")
    technologies = db.Column(db.String(300), nullable=False, default="")
    url = db.Column(db.String(255), nullable=False, default="")


class Certification(_ChildMixin, db.Model):
    __tablename__ = "certifications"

    name = db.Column(db.String(150), nullable=False, default="")
    issuer = db.Column(db.String(150), nullable=False, default="")
    year = db.Column(db.String(4), nullable=False, default="")


class Language(_ChildMixin, db.Model):
    __tablename__ = "languages"

    name = db.Column(db.String(60), nullable=False, default="")
    proficiency = db.Column(db.String(40), nullable=False, default="")


class Achievement(_ChildMixin, db.Model):
    __tablename__ = "achievements"

    text = db.Column(db.String(300), nullable=False, default="")
