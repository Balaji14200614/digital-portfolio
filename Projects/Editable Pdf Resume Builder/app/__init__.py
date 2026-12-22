"""Editable PDF Resume Builder - application factory."""
from flask import Flask, jsonify, redirect, render_template, request, url_for
from flask_wtf.csrf import CSRFError

from config import ensure_secret_key, get_config

from .extensions import csrf, db, login_manager
from .services.catalog import PROFICIENCY_LEVELS, SKILL_CATEGORIES, SKILL_LABELS
from .utils import register_filters


def create_app(config_name=None):
    app = Flask(__name__)
    app.config.from_object(get_config(config_name))
    ensure_secret_key(app)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please sign in to continue."
    login_manager.login_message_category = "warning"
    login_manager.session_protection = "strong"

    from .models import User

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (TypeError, ValueError):
            return None

    @login_manager.unauthorized_handler
    def unauthorized():
        if request.path.startswith("/api/"):
            return jsonify(ok=False, errors=["Authentication required."]), 401
        from flask import flash
        flash(login_manager.login_message, login_manager.login_message_category)
        return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))

    from .auth import bp as auth_bp
    from .main import bp as main_bp
    from .resumes import api_bp, bp as resumes_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(resumes_bp)
    app.register_blueprint(api_bp)

    register_filters(app)
    app.jinja_env.globals.update(
        SKILL_CATEGORIES=SKILL_CATEGORIES, SKILL_LABELS=SKILL_LABELS,
        PROFICIENCY_LEVELS=PROFICIENCY_LEVELS,
    )

    register_error_handlers(app)

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        if request.path.startswith("/api/"):
            response.headers.setdefault("Cache-Control", "no-store")
        return response

    @app.cli.command("init-db")
    def init_db_command():
        """Create all database tables."""
        db.create_all()
        print("Database initialised.")

    @app.cli.command("seed-demo")
    def seed_demo_command():
        """Create a demo user (demo@example.com / Demo@1234) with a sample resume."""
        from .services.seed import seed_demo
        print(seed_demo())

    with app.app_context():
        db.create_all()

    return app


def register_error_handlers(app):
    def wants_json():
        return request.path.startswith("/api/")

    def handler(code, title, message):
        def _handle(error):
            if wants_json():
                return jsonify(ok=False, errors=[message]), code
            return render_template("errors/error.html", code=code, title=title, message=message), code
        return _handle

    app.register_error_handler(400, handler(400, "Bad request", "The request could not be understood."))
    app.register_error_handler(403, handler(403, "Forbidden", "You don't have access to this page."))
    app.register_error_handler(404, handler(404, "Page not found", "We couldn't find what you were looking for."))
    app.register_error_handler(405, handler(405, "Method not allowed", "That action is not allowed here."))
    app.register_error_handler(413, handler(413, "Too large", "The submitted data is too large."))

    @app.errorhandler(CSRFError)
    def csrf_error(error):
        msg = "Your session expired or the security token is invalid. Please reload the page and try again."
        if wants_json():
            return jsonify(ok=False, errors=[msg]), 400
        return render_template("errors/error.html", code=400, title="Security check failed",
                               message=msg), 400

    @app.errorhandler(500)
    def server_error(error):
        db.session.rollback()
        if wants_json():
            return jsonify(ok=False, errors=["Unexpected server error."]), 500
        return render_template("errors/error.html", code=500, title="Something went wrong",
                               message="An unexpected error occurred. Please try again."), 500
