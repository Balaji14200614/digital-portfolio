"""
Employee Management System - application entry point.

Run locally with:
    python app.py

Or with the Flask CLI:
    flask --app app run --debug
"""

import os
from datetime import datetime

from flask import Flask, render_template

from config import config_by_name
from extensions import db, login_manager, csrf
from utils import seed_database


def create_app(config_name=None):
    app = Flask(__name__)

    config_name = config_name or os.environ.get("FLASK_ENV", "development")
    app.config.from_object(config_by_name.get(config_name, config_by_name["default"]))

    # Make sure the SQLite database folder exists before SQLAlchemy touches it.
    db_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database")
    os.makedirs(db_dir, exist_ok=True)

    # --- Extensions ------------------------------------------------------
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from models import Admin

    @login_manager.user_loader
    def load_user(user_id):
        return Admin.query.get(int(user_id))

    # --- Blueprints --------------------------------------------------------
    from blueprints.auth import auth_bp
    from blueprints.dashboard import dashboard_bp
    from blueprints.employees import employees_bp
    from blueprints.departments import departments_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(employees_bp)
    app.register_blueprint(departments_bp)

    # --- Template globals --------------------------------------------------
    @app.context_processor
    def inject_globals():
        return {"current_year": datetime.utcnow().year}

    DEPT_PALETTE = ["#3A4CA6", "#14B8A6", "#F59E0B", "#E11D48", "#6366F1", "#0EA5E9", "#8B5CF6"]

    @app.template_filter("dept_color")
    def dept_color(name):
        """Deterministically map a department name to a palette color so the
        same department always gets the same color across the whole app."""
        if not name:
            return DEPT_PALETTE[0]
        index = sum(ord(ch) for ch in name) % len(DEPT_PALETTE)
        return DEPT_PALETTE[index]

    # --- Error handlers ------------------------------------------------
    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(_error):
        db.session.rollback()
        return render_template("500.html"), 500

    # --- First-run seeding ----------------------------------------------
    with app.app_context():
        seed_database(app)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
