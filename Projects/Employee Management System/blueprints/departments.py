"""Departments blueprint: add / view / edit / delete, with employee counts."""

from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required

from extensions import db
from models import Department, Employee
from forms import DepartmentForm

departments_bp = Blueprint("departments", __name__, url_prefix="/departments")


@departments_bp.route("/")
@login_required
def list_departments():
    departments = Department.query.order_by(Department.department_name).all()
    return render_template("departments.html", departments=departments)


@departments_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_department():
    form = DepartmentForm()
    if form.validate_on_submit():
        department = Department(department_name=form.department_name.data.strip())
        db.session.add(department)
        db.session.commit()
        flash(f"Department '{department.department_name}' created.", "success")
        return redirect(url_for("departments.list_departments"))

    return render_template("add_department.html", form=form)


@departments_bp.route("/edit/<int:department_id>", methods=["GET", "POST"])
@login_required
def edit_department(department_id):
    department = Department.query.get_or_404(department_id)
    form = DepartmentForm(obj=department, original_name=department.department_name)

    if form.validate_on_submit():
        department.department_name = form.department_name.data.strip()
        db.session.commit()
        flash(f"Department updated to '{department.department_name}'.", "success")
        return redirect(url_for("departments.list_departments"))

    return render_template("edit_department.html", form=form, department=department)


@departments_bp.route("/delete/<int:department_id>", methods=["POST"])
@login_required
def delete_department(department_id):
    department = Department.query.get_or_404(department_id)

    linked_employees = Employee.query.filter_by(department_id=department.id).count()
    if linked_employees > 0:
        flash(
            f"Cannot delete '{department.department_name}': "
            f"{linked_employees} employee(s) are still assigned to it.",
            "danger",
        )
        return redirect(url_for("departments.list_departments"))

    name = department.department_name
    db.session.delete(department)
    db.session.commit()
    flash(f"Department '{name}' was deleted.", "info")
    return redirect(url_for("departments.list_departments"))
