"""Dashboard blueprint: overview cards, charts and monthly report."""

from collections import OrderedDict
from datetime import date

from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import func

from extensions import db
from models import Employee, Department

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@dashboard_bp.route("/dashboard")
@login_required
def index():
    total_employees = Employee.query.count()
    total_departments = Department.query.count()

    recent_employees = (
        Employee.query.order_by(Employee.created_at.desc()).limit(5).all()
    )

    # Employee count per department (feeds both the table and the pie/bar charts)
    dept_counts = (
        db.session.query(Department.department_name, func.count(Employee.id))
        .outerjoin(Employee, Employee.department_id == Department.id)
        .group_by(Department.id)
        .order_by(Department.department_name)
        .all()
    )
    chart_labels = [row[0] for row in dept_counts]
    chart_values = [row[1] for row in dept_counts]

    # Monthly joining report for the current year
    current_year = date.today().year
    monthly = OrderedDict((m, 0) for m in range(1, 13))
    joining_rows = (
        db.session.query(
            func.strftime("%m", Employee.joining_date), func.count(Employee.id)
        )
        .filter(func.strftime("%Y", Employee.joining_date) == str(current_year))
        .group_by(func.strftime("%m", Employee.joining_date))
        .all()
    )
    for month_str, count in joining_rows:
        if month_str:
            monthly[int(month_str)] = count

    month_labels = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]
    monthly_values = list(monthly.values())

    return render_template(
        "dashboard.html",
        total_employees=total_employees,
        total_departments=total_departments,
        recent_employees=recent_employees,
        chart_labels=chart_labels,
        chart_values=chart_values,
        month_labels=month_labels,
        monthly_values=monthly_values,
        current_year=current_year,
    )
