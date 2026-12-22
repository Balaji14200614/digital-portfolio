"""Employees blueprint: list/search/sort/paginate, CRUD, profile, CSV export."""

import csv
import io
from datetime import datetime

from flask import (
    Blueprint, render_template, redirect, url_for, flash, request, Response
)
from flask_login import login_required

from extensions import db
from models import Employee, Department
from forms import EmployeeForm

employees_bp = Blueprint("employees", __name__, url_prefix="/employees")

SORTABLE_COLUMNS = {
    "name": Employee.name,
    "email": Employee.email,
    "department": Department.department_name,
    "salary": Employee.salary,
    "joining_date": Employee.joining_date,
}


def _build_query():
    """Apply search filters (name / email / department) from the query string."""
    query = Employee.query.join(Department, Employee.department_id == Department.id)

    search_term = request.args.get("q", "").strip()
    dept_filter = request.args.get("department", "").strip()

    if search_term:
        like = f"%{search_term}%"
        query = query.filter(
            db.or_(Employee.name.ilike(like), Employee.email.ilike(like))
        )

    if dept_filter:
        query = query.filter(Department.id == dept_filter)

    sort_by = request.args.get("sort", "name")
    direction = request.args.get("dir", "asc")
    column = SORTABLE_COLUMNS.get(sort_by, Employee.name)
    query = query.order_by(column.desc() if direction == "desc" else column.asc())

    return query


@employees_bp.route("/")
@login_required
def list_employees():
    page = request.args.get("page", 1, type=int)
    per_page = 10

    pagination = _build_query().paginate(page=page, per_page=per_page, error_out=False)
    departments = Department.query.order_by(Department.department_name).all()

    return render_template(
        "employees.html",
        employees=pagination.items,
        pagination=pagination,
        departments=departments,
        current_q=request.args.get("q", ""),
        current_dept=request.args.get("department", ""),
        current_sort=request.args.get("sort", "name"),
        current_dir=request.args.get("dir", "asc"),
    )


@employees_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_employee():
    if Department.query.count() == 0:
        flash("Create at least one department before adding employees.", "warning")
        return redirect(url_for("departments.list_departments"))

    form = EmployeeForm()
    if form.validate_on_submit():
        employee = Employee(
            name=form.name.data.strip(),
            email=form.email.data.strip().lower(),
            phone=form.phone.data.strip(),
            department_id=form.department_id.data,
            salary=form.salary.data,
            joining_date=form.joining_date.data,
        )
        db.session.add(employee)
        db.session.commit()
        flash(f"Employee '{employee.name}' added successfully.", "success")
        return redirect(url_for("employees.list_employees"))

    return render_template("add_employee.html", form=form)


@employees_bp.route("/edit/<int:employee_id>", methods=["GET", "POST"])
@login_required
def edit_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    form = EmployeeForm(obj=employee, original_email=employee.email)

    if request.method == "GET":
        form.department_id.data = employee.department_id

    if form.validate_on_submit():
        employee.name = form.name.data.strip()
        employee.email = form.email.data.strip().lower()
        employee.phone = form.phone.data.strip()
        employee.department_id = form.department_id.data
        employee.salary = form.salary.data
        employee.joining_date = form.joining_date.data
        db.session.commit()
        flash(f"Employee '{employee.name}' updated successfully.", "success")
        return redirect(url_for("employees.list_employees"))

    return render_template("edit_employee.html", form=form, employee=employee)


@employees_bp.route("/delete/<int:employee_id>", methods=["POST"])
@login_required
def delete_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    name = employee.name
    db.session.delete(employee)
    db.session.commit()
    flash(f"Employee '{name}' was deleted.", "info")
    return redirect(url_for("employees.list_employees"))


@employees_bp.route("/profile/<int:employee_id>")
@login_required
def profile(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    return render_template("employee_profile.html", employee=employee)


@employees_bp.route("/export/csv")
@login_required
def export_csv():
    employees = _build_query().all()

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["ID", "Name", "Email", "Phone", "Department", "Salary", "Joining Date"])
    for e in employees:
        writer.writerow([e.id, e.name, e.email, e.phone, e.department_name, e.salary, e.joining_date])

    filename = f"employees_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        buffer.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
