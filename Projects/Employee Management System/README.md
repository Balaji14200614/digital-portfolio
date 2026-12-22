# Employee Management System (EMS)

A production-ready Employee Management System built with Flask, Flask-SQLAlchemy,
Flask-Login and Bootstrap 5. Manage employees and departments, track headcount
trends on a live dashboard, search/sort/paginate records, and export data to CSV.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?logo=bootstrap&logoColor=white)

---

## Features

**Authentication**
- Admin login/logout with hashed passwords (Werkzeug `scrypt`)
- Session-based auth via Flask-Login, protected routes, flash messages

**Dashboard**
- Total employees / total departments stat cards
- Recently added employees list
- Employee count by department (bar chart + doughnut chart, Chart.js)
- Monthly joining report line chart for the current year

**Employees**
- Add / view / update / delete
- Search by name or email, filter by department
- Sortable, paginated table
- Duplicate-email validation, phone/salary validation
- Individual employee profile page
- CSV export (respects current search/filter)

**Departments**
- Add / view / edit / delete
- Duplicate department name prevention
- Employee-count-aware delete guard (won't delete a department with employees)

**UI/UX**
- Responsive Bootstrap 5 layout with a collapsible sidebar on mobile
- Modal delete confirmations, breadcrumb navigation, loading spinner
- Custom 404 / 500 error pages
- Consistent per-department color coding across charts, badges and avatars

**Security**
- Password hashing (Werkzeug)
- CSRF protection (Flask-WTF) on every state-changing form
- Server-side input validation on all forms
- SQLAlchemy ORM (parameterized queries — no raw SQL string building)
- `HttpOnly` / `SameSite` session cookies

---

## Tech Stack

| Layer      | Technology                                  |
|------------|----------------------------------------------|
| Backend    | Python 3, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF |
| Frontend   | HTML5, CSS3, Bootstrap 5, Bootstrap Icons, Chart.js, vanilla JS |
| Database   | SQLite (dev) — swappable to MySQL via `DATABASE_URL` |

---

## Screenshots

> Add your own screenshots to the `screenshots/` folder and reference them here,
> e.g. `screenshots/dashboard.png`, `screenshots/employees.png`.

---

## Folder Structure

```
employee-management-system/
├── app.py                     # Application factory + entry point
├── config.py                  # Environment-based configuration
├── extensions.py              # db / login_manager / csrf instances
├── models.py                  # Admin, Department, Employee models
├── forms.py                   # WTForms forms + validators
├── utils.py                   # First-run database seeding
├── requirements.txt
├── Procfile                   # Render/Heroku start command
├── runtime.txt                # Pinned Python version
├── .gitignore
├── README.md
├── blueprints/
│   ├── auth.py                 # Login / logout
│   ├── dashboard.py             # Dashboard stats + charts
│   ├── employees.py             # Employee CRUD, search, CSV export
│   └── departments.py           # Department CRUD
├── database/
│   ├── employee.db              # SQLite file (created on first run)
│   └── schema.sql                # Reference SQL schema + sample data
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   └── images/
├── templates/
│   ├── base.html, login.html, dashboard.html
│   ├── employees.html, add_employee.html, edit_employee.html
│   ├── employee_profile.html
│   ├── departments.html, add_department.html, edit_department.html
│   ├── _employee_form_fields.html
│   └── 404.html, 500.html
└── screenshots/
```

---

## Installation

```bash
git clone <your-repo-url>
cd employee-management-system

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

## Run

```bash
python app.py
```

The app runs at **http://127.0.0.1:5000**.

On first run, the app automatically creates `database/employee.db`, the
default admin account, and sample departments/employees — no manual
migration step required.

## Database Setup

The default configuration uses SQLite and needs no setup. To move to MySQL:

1. Create a database, e.g. `ems_db`.
2. Set the `DATABASE_URL` environment variable:
   ```bash
   export DATABASE_URL="mysql+pymysql://user:password@host:3306/ems_db"
   ```
3. Run the app once — `db.create_all()` builds the tables automatically.

A reference `database/schema.sql` is also included if you'd rather provision
the schema and sample rows by hand.

## Default Login

```
Username: admin
Password: admin123
```

Change these via the `DEFAULT_ADMIN_USERNAME` / `DEFAULT_ADMIN_PASSWORD`
environment variables before the first run, or update the admin's password
directly in the database afterward.

---

## Deployment (Render)

1. Push this repository to GitHub.
2. On Render, create a new **Web Service** pointing at the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: (already provided by `Procfile`) `gunicorn app:app`
5. Add environment variables in the Render dashboard:
   - `SECRET_KEY` — a long random string
   - `DATABASE_URL` — your MySQL connection string (recommended for production;
     Render's free tier disks are ephemeral, so SQLite data won't persist
     across deploys)
   - `FLASK_ENV=production`
   - `DEFAULT_ADMIN_USERNAME`, `DEFAULT_ADMIN_PASSWORD` (optional overrides)
6. Deploy. Render will run `runtime.txt`'s Python version automatically.

### Environment Variables Reference

| Variable                 | Purpose                                  | Default            |
|---------------------------|-------------------------------------------|---------------------|
| `SECRET_KEY`               | Flask session signing key                  | dev key (change me) |
| `DATABASE_URL`              | SQLAlchemy database URI                     | local SQLite file    |
| `FLASK_ENV`                  | `development` or `production`                | `development`        |
| `DEFAULT_ADMIN_USERNAME`      | Seeded admin username                          | `admin`               |
| `DEFAULT_ADMIN_PASSWORD`      | Seeded admin password                          | `admin123`            |

---

## Future Improvements

- Role-based access control (multiple admins with different permission levels)
- Employee document/attachment uploads
- Email notifications for new hires
- Audit log of who changed what and when
- Dark mode toggle
- API endpoints (JSON) for a future mobile client

---

## License

This project is provided as-is for educational and portfolio purposes under
the MIT License. Feel free to adapt it for your own use.
