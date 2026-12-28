from flask import Flask, send_from_directory
from sqlalchemy.exc import SQLAlchemyError
from flask_migrate import Migrate
from .database import db
from dotenv import load_dotenv
import os

load_dotenv()


def create_app(test_config=None):
    app = Flask(__name__)

    #Secret Key initialization
    app.config["SECRET_KEY"] = (
        test_config.get("SECRET_KEY")
        if test_config and "SECRET_KEY" in test_config
        else os.getenv("SECRET_KEY")
    )

    app.config["ENABLE_DEV_ROUTES"] = (
        os.getenv("ENABLE_DEV_ROUTES", "False").lower() == "true"
    )

    if not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY is not configured")

    # Database configuration
    if test_config is not None:
        app.config.update(test_config)
        
    database_url = (
        test_config.get("SQLALCHEMY_DATABASE_URI")
        if test_config
        else None
    ) or os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured")

    app.config["SQLALCHEMY_DATABASE_URI"] = database_url    
    db.init_app(app)
    
    try:
        with app.app_context():
            with db.engine.connect():
                pass
    except SQLAlchemyError:
        raise RuntimeError(
            "Unable to connect to the configured database"
                           ) from None
    
    migrate = Migrate(app, db)

    from .models import Donor

    # Register API Blueprints
    from .routes import (
        auth_bp,
        donors_bp,
        donations_bp,
        requests_bp,
        messages_bp,
        dashboard_bp,
        health_bp
    )

    app.register_blueprint(auth_bp)
    app.register_blueprint(donors_bp)
    app.register_blueprint(donations_bp)
    app.register_blueprint(requests_bp)
    app.register_blueprint(messages_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(health_bp)

    # Frontend
    frontend_folder = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "frontend")
    )

    @app.route("/")
    def home_page():
        return send_from_directory(frontend_folder, "index.html")

    @app.route("/register")
    def register_page():
        return send_from_directory(frontend_folder, "register.html")

    @app.route("/login")
    def login_page():
        return send_from_directory(frontend_folder, "login.html")

    @app.route("/dashboard")
    def dashborad_page():
        return send_from_directory(frontend_folder, "dashboard.html")

    @app.route("/requests")
    def requests_page():
        return send_from_directory(frontend_folder, "requests.html")

    @app.route("/find_donor")
    def find_donor_page():
        return send_from_directory(frontend_folder, "find_donor.html")

    # CSS files
    @app.route("/css/<path:filename>")
    def css_files(filename):
        return send_from_directory(
            os.path.join(frontend_folder, "css"),
            filename
        )

    # JavaScript files
    @app.route("/js/<path:filename>")
    def js_files(filename):
        return send_from_directory(
            os.path.join(frontend_folder, "js"),
            filename
        )

    @app.route("/team")
    def team_page():
        return send_from_directory(frontend_folder, "team.html")

    @app.route("/images/<path:filename>")
    def image_files(filename):
        return send_from_directory(
            os.path.join(frontend_folder, "images"),
            filename
        )

    return app
