"""Application factory for the Saffron & Sage restaurant management system."""
import os
from datetime import datetime

import click
from flask import Flask, render_template, request

from config import Config

from .extensions import csrf, db, login_manager


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object(config_class)

    if app.config.get("SECRET_KEY") == "dev-only-change-me" and os.environ.get("FLASK_ENV") == "production":
        raise RuntimeError("Set a strong SECRET_KEY environment variable in production.")

    os.makedirs(os.path.join(app.root_path, "..", "instance"), exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from .auth import bp as auth_bp
    from .main import bp as main_bp
    from .admin import bp as admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    _register_template_helpers(app)
    _register_error_handlers(app)
    _register_security_headers(app)
    _register_cli(app)

    with app.app_context():
        db.create_all()
    return app


def _register_template_helpers(app):
    from .services import cart_count

    @app.template_filter("gbp")
    def gbp(pence):
        return f"{app.config['CURRENCY_SYMBOL']}{(pence or 0) / 100:,.2f}"

    @app.template_filter("dt")
    def dt(value, fmt="%a %d %b %Y, %H:%M"):
        return value.strftime(fmt) if value else ""

    @app.context_processor
    def inject_globals():
        return {"restaurant_name": app.config["RESTAURANT_NAME"], "cart_count": cart_count(),
                "restaurant_address": app.config["RESTAURANT_ADDRESS"],
                "restaurant_phone": app.config["RESTAURANT_PHONE"],
                "now_year": datetime.now().year}


def _register_error_handlers(app):
    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/error.html", code=403, title="Access denied",
                               message="You do not have permission to view this page."), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/error.html", code=404, title="Page not found",
                               message="We couldn't find the page you were looking for."), 404

    @app.errorhandler(400)
    def bad_request(e):
        return render_template("errors/error.html", code=400, title="Request problem",
                               message="Your request couldn't be processed. If you were filling in a form, "
                                       "refresh the page and try again."), 400

    @app.errorhandler(500)
    def server_error(e):
        db.session.rollback()
        return render_template("errors/error.html", code=500, title="Something went wrong",
                               message="An unexpected error occurred. Please try again shortly."), 500


def _register_security_headers(app):
    @app.after_request
    def set_headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "DENY")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        resp.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
            "frame-ancestors 'none'; form-action 'self'; base-uri 'self'",
        )
        if request.path.startswith(("/auth", "/admin", "/account", "/cart", "/checkout")):
            resp.headers["Cache-Control"] = "no-store"
        return resp


def _register_cli(app):
    @app.cli.command("seed-extras")
    def seed_extras():
        """Add any new menu categories and dishes to an existing database."""
        from .seed import add_missing_menu

        click.echo(f"Added {add_missing_menu()} dishes.")

    @app.cli.command("seed")
    @click.option("--reset", is_flag=True, help="Drop all tables first.")
    def seed(reset):
        """Load demo menu, tables and user accounts."""
        from .seed import seed_database

        seed_database(reset=reset)
        click.echo("Database seeded.")
