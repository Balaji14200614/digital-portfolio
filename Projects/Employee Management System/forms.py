"""
Flask-WTF forms: authentication, employee CRUD and department CRUD.

All server-side validation (required fields, email format, phone format,
salary bounds, duplicate checks) lives here so it is enforced no matter
how the request was made.
"""

import re

from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    DecimalField,
    DateField,
    SelectField,
    SubmitField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    Length,
    NumberRange,
    ValidationError,
    Optional,
)

from models import Employee, Department

PHONE_REGEX = re.compile(r"^[0-9+\-\s()]{7,20}$")


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(max=80)])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Log In")


class EmployeeForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField("Email Address", validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField("Phone Number", validators=[DataRequired(), Length(max=20)])
    department_id = SelectField("Department", coerce=int, validators=[DataRequired()])
    salary = DecimalField(
        "Salary",
        places=2,
        validators=[DataRequired(), NumberRange(min=0, max=100000000, message="Enter a realistic salary amount.")],
    )
    joining_date = DateField("Joining Date", validators=[DataRequired()])
    submit = SubmitField("Save Employee")

    def __init__(self, *args, original_email=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_email = original_email
        self.department_id.choices = [
            (d.id, d.department_name) for d in Department.query.order_by(Department.department_name).all()
        ]

    def validate_phone(self, field):
        if not PHONE_REGEX.match(field.data.strip()):
            raise ValidationError("Enter a valid phone number (digits, spaces, +, -, () only).")

    def validate_email(self, field):
        email_value = field.data.strip().lower()
        if self.original_email and email_value == self.original_email.lower():
            return
        existing = Employee.query.filter(db_func_lower(Employee.email) == email_value).first()
        if existing:
            raise ValidationError("An employee with this email already exists.")


class DepartmentForm(FlaskForm):
    department_name = StringField(
        "Department Name", validators=[DataRequired(), Length(min=2, max=120)]
    )
    submit = SubmitField("Save Department")

    def __init__(self, *args, original_name=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_name = original_name

    def validate_department_name(self, field):
        name_value = field.data.strip()
        if self.original_name and name_value.lower() == self.original_name.lower():
            return
        existing = Department.query.filter(
            db_func_lower(Department.department_name) == name_value.lower()
        ).first()
        if existing:
            raise ValidationError("This department already exists.")


class SearchForm(FlaskForm):
    """Simple GET-based search form (CSRF not required for GET)."""

    class Meta:
        csrf = False

    query = StringField("Search", validators=[Optional(), Length(max=120)])
    department = SelectField("Department", coerce=str, validators=[Optional()])
    submit = SubmitField("Search")


def db_func_lower(column):
    """Small helper so we can do case-insensitive lookups portably."""
    from extensions import db

    return db.func.lower(column)
