"""Helper utilities: first-run database seeding."""

from datetime import date

from extensions import db
from models import Admin, Department, Employee


SAMPLE_DEPARTMENTS = [
    "Engineering",
    "Human Resources",
    "Sales",
    "Marketing",
    "Finance",
]

SAMPLE_EMPLOYEES = [
    ("Ananya Sharma", "ananya.sharma@example.com", "9840011122", "Engineering", 95000, date(2022, 3, 14)),
    ("Rohan Mehta", "rohan.mehta@example.com", "9840011123", "Engineering", 88000, date(2021, 7, 1)),
    ("Priya Nair", "priya.nair@example.com", "9840011124", "Human Resources", 62000, date(2023, 1, 20)),
    ("Karthik Iyer", "karthik.iyer@example.com", "9840011125", "Sales", 71000, date(2020, 11, 5)),
    ("Divya Ramesh", "divya.ramesh@example.com", "9840011126", "Marketing", 68000, date(2022, 9, 18)),
    ("Vikram Singh", "vikram.singh@example.com", "9840011127", "Finance", 84000, date(2019, 5, 30)),
    ("Sneha Reddy", "sneha.reddy@example.com", "9840011128", "Sales", 73000, date(2023, 6, 2)),
    ("Arjun Das", "arjun.das@example.com", "9840011129", "Engineering", 99000, date(2021, 2, 11)),
]


def seed_database(app):
    """Create the default admin, sample departments and sample employees
    the very first time the app runs against an empty database."""

    with app.app_context():
        db.create_all()

        if Admin.query.count() == 0:
            admin = Admin(username=app.config["DEFAULT_ADMIN_USERNAME"])
            admin.set_password(app.config["DEFAULT_ADMIN_PASSWORD"])
            db.session.add(admin)
            print(
                f"[seed] Created default admin "
                f"'{app.config['DEFAULT_ADMIN_USERNAME']}' "
                f"/ '{app.config['DEFAULT_ADMIN_PASSWORD']}'"
            )

        if Department.query.count() == 0:
            dept_lookup = {}
            for name in SAMPLE_DEPARTMENTS:
                dept = Department(department_name=name)
                db.session.add(dept)
                dept_lookup[name] = dept
            db.session.flush()

            if Employee.query.count() == 0:
                for name, email, phone, dept_name, salary, joining in SAMPLE_EMPLOYEES:
                    db.session.add(
                        Employee(
                            name=name,
                            email=email,
                            phone=phone,
                            department_id=dept_lookup[dept_name].id,
                            salary=salary,
                            joining_date=joining,
                        )
                    )
            print("[seed] Inserted sample departments and employees.")

        db.session.commit()
