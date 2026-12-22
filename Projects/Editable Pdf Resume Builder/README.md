# Editable PDF Resume Builder

A complete Flask web application for building, editing, previewing and exporting resumes as PDF.

**Stack:** Python · Flask (Blueprints + REST API) · SQLAlchemy/SQLite · Flask-Login · Flask-WTF (CSRF) · Jinja2 · WeasyPrint · Bootstrap 5 (bundled locally, works offline) · Pytest

## Features
- Register / login / logout, hashed passwords (PBKDF2-SHA256), CSRF protection, ownership-based authorization
- Dashboard (resume count, cards, created/modified dates) and a Resume Manager (search, sort, filter, rename, duplicate, delete)
- Full editor: personal info, summary (bold/italic, 1000-char counter), experience, education, skills (5 categories), projects, certifications, languages, achievements, interests - every section supports add / edit / remove / reorder
- Live A4 preview without page refresh, autosave, `Ctrl+S`
- Five templates sharing the same data: Classic Professional, Modern Minimalist, ATS-Friendly, Two-Column Professional, Software Developer
- Template chooser page with real thumbnails, full preview page with an "Exact PDF" view
- PDF export with WeasyPrint: A4, margins, multi-page, selectable text, filename from your name (e.g. `Alex_Morgan_Resume.pdf`)
- REST/JSON API under `/api`

## Project structure
```
resume_builder/
├── run.py                  # start the dev server
├── init_db.py              # create tables (--demo adds sample data)
├── check_pdf.py            # verify WeasyPrint works
├── config.py               # configuration (env based)
├── requirements.txt / requirements-dev.txt
├── .env.example  .gitignore  pytest.ini
├── app/
│   ├── __init__.py         # application factory, error handlers, CLI
│   ├── extensions.py  models.py  forms.py  utils.py
│   ├── auth/               # register, login, logout
│   ├── main/               # landing page, dashboard
│   ├── resumes/            # HTML routes (routes.py) + REST API (api.py)
│   ├── services/           # validation, resume_service, pdf_service, catalog, sample_data, seed
│   ├── templates/          # pages + resume_templates/ (the 5 resume layouts)
│   └── static/             # css, js (app.js, editor.js, thumbs.js), vendor (Bootstrap)
└── tests/                  # 90 automated tests
```

## Installation (Windows)

1. Install **Python 3.10 - 3.13** (64-bit) from python.org and tick "Add python.exe to PATH".
2. Open PowerShell in the project folder:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1          # in cmd.exe use:  .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env              # then edit .env and set SECRET_KEY
python init_db.py --demo            # creates the database + demo account (optional --demo)
python run.py
```
Open http://127.0.0.1:5000. Demo login (if you used `--demo`): `demo@example.com` / `Demo@1234`.

If PowerShell blocks activation: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.

Generate a secret key: `python -c "import secrets; print(secrets.token_hex(32))"`

### WeasyPrint on Windows (needed for PDF export)
WeasyPrint needs the Pango/GTK libraries. Everything except PDF export works without them.
1. Install MSYS2: `winget install MSYS2.MSYS2` (or from https://www.msys2.org).
2. In the **MSYS2 MINGW64** shell run: `pacman -S mingw-w64-x86_64-pango`
3. Add to `.env`: `WEASYPRINT_DLL_DIRECTORIES=C:\msys64\mingw64\bin`
4. Verify: `python check_pdf.py` -> should print `OK`.

See https://doc.courtbouillon.org/weasyprint/stable/first_steps.html for current instructions.

### macOS / Linux
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# Debian/Ubuntu: sudo apt install libpango-1.0-0 libpangoft2-1.0-0 ; macOS: brew install pango
cp .env.example .env && python init_db.py --demo && python run.py
```

## Running the tests
```powershell
pip install -r requirements-dev.txt
python -m pytest
```
Covers registration, login/logout, dashboard, create/edit/delete/duplicate, persistence, authorization, template switching, live preview, XSS escaping, CSRF, PDF generation and download (PDF tests are skipped automatically if WeasyPrint's native libraries are missing).

## Configuration (`.env`)
| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Signs sessions/CSRF tokens (required in production) |
| `FLASK_CONFIG` | `development` or `production` |
| `DATABASE_URL` | Defaults to `instance/resume_builder.db` |
| `SESSION_COOKIE_SECURE` | `1` when served over HTTPS |
| `MAX_RESUMES_PER_USER` | Default 50 |
| `WEASYPRINT_DLL_DIRECTORIES` | Windows GTK path |

## REST API (session cookie + `X-CSRFToken` header for writes)
| Method | Path | Description |
|---|---|---|
| GET | `/api/templates` | List templates |
| GET / POST | `/api/resumes` | List / create |
| GET / PUT / DELETE | `/api/resumes/<id>` | Read / replace / delete |
| POST | `/api/resumes/<id>/preview` | Render unsaved JSON as HTML (not saved) |

Other users' resumes return `404`. Validation failures return `422 {"ok": false, "errors": [...]}`.

## Security notes
Password hashing, CSRF on every POST/PUT/DELETE, Jinja auto-escaping (rich text is escaped first), URL scheme whitelisting (http/https only), per-user ownership checks on every route, HttpOnly + SameSite cookies, request-size limit, security headers, safe `next` redirects, sanitised PDF filenames. For public deployment use HTTPS, a real WSGI server (e.g. `waitress` on Windows, `gunicorn` on Linux), and consider rate-limiting login.

## Troubleshooting
| Problem | Fix |
|---|---|
| "PDF engine is not available" | Follow the WeasyPrint section above, run `python check_pdf.py` |
| `OSError: cannot load library 'gobject-2.0-0'` | Same - set `WEASYPRINT_DLL_DIRECTORIES` |
| Logged out after every restart | Set a fixed `SECRET_KEY` in `.env` |
| `sqlite3.OperationalError: unable to open database` | Ensure the `instance/` folder exists and is writable |
| Port in use | Set `PORT=5001` in `.env` |
| Reset the database | Stop the app, delete `instance/resume_builder.db`, run `python init_db.py` |

## Notes on dates and times
Months are stored as `YYYY-MM`. Timestamps are shown in UTC.
