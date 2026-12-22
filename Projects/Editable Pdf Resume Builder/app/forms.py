import re

from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, RadioField, StringField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError

from .models import User
from .services.catalog import DEFAULT_TEMPLATE, template_choices


class RegisterForm(FlaskForm):
    name = StringField("Full name", validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=255)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8, max=128)])
    confirm = PasswordField(
        "Confirm password", validators=[DataRequired(), EqualTo("password", message="Passwords must match.")]
    )

    def validate_email(self, field):
        field.data = field.data.strip().lower()
        if User.query.filter_by(email=field.data).first():
            raise ValidationError("An account with this email already exists.")

    def validate_password(self, field):
        value = field.data or ""
        if not (re.search(r"[A-Za-z]", value) and re.search(r"\d", value)):
            raise ValidationError("Password must contain at least one letter and one number.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Length(max=255)])
    password = PasswordField("Password", validators=[DataRequired(), Length(max=128)])
    remember = BooleanField("Keep me signed in")


class NewResumeForm(FlaskForm):
    title = StringField("Resume title", validators=[DataRequired(), Length(max=150)])
    template = RadioField("Template", choices=template_choices(), default=DEFAULT_TEMPLATE,
                          validators=[DataRequired()])
    use_sample = BooleanField("Start with sample content")


class RenameForm(FlaskForm):
    title = StringField("Resume title", validators=[DataRequired(), Length(max=150)])


class EmptyForm(FlaskForm):
    """Used for CSRF-only POST forms (logout, delete, duplicate)."""
