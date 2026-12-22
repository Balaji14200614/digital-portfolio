"""
SQLAlchemy models for the Employee Management System.

Three tables:
    - Admin       : authentication for the back office
    - Department  : list of departments an employee can belong to
    - Employee    : the core record the whole app revolves around

The models are written to be portable between SQLite (development) and
MySQL (production) -- no SQLite-only types are used.
"""

from datetime import datetime, date

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db


class Admin(UserMixin, db.Model):
    """Back-office user allowed to log in and manage the system."""

    __tablename__ = "admin"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    def __repr__(self):
        return f"<Admin {self.username}>"


class Department(db.Model):
    """A department that employees can be assigned to."""

    __tablename__ = "department"

    id = db.Column(db.Integer, primary_key=True)
    department_name = db.Column(db.String(120), unique=True, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    employees = db.relationship(
        "Employee",
        backref="department_ref",
        lazy="select",
        cascade="save-update, merge",
    )

    @property
    def employee_count(self) -> int:
        return len(self.employees)

    def __repr__(self):
        return f"<Department {self.department_name}>"


class Employee(db.Model):
    """A single employee record."""

    __tablename__ = "employee"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("department.id"), nullable=False)
    salary = db.Column(db.Numeric(12, 2), nullable=False)
    joining_date = db.Column(db.Date, nullable=False, default=date.today)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def department_name(self) -> str:
        return self.department_ref.department_name if self.department_ref else "-"

    def __repr__(self):
        return f"<Employee {self.name}>"
