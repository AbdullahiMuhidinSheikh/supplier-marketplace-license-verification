import os
from flask import Flask, render_template, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from flask_jwt_extended import JWTManager

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()


def create_app():
    app = Flask(__name__)

    # Config
    from .config import Config
    app.config.from_object(Config)

    # Ensure upload folder exists
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Extensions
    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app)
    jwt.init_app(app)

    # Register blueprints
    from .routes import api_bp
    app.register_blueprint(api_bp)

    # Health check
    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    # --- Page routes ---
    @app.route("/")
    def marketplace_page():
        return render_template("index.html")

    @app.route("/supplier")
    def supplier_page():
        return render_template("supplier.html")

    @app.route("/admin")
    def admin_page():
        return render_template("admin.html")

    @app.route("/uploads/licenses/<path:filename>")
    def serve_license(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    def send_mock_approval_email(recipient_email, supplier_name):
        print(f"--- MOCK EMAIL SENT ---")
        print(f"To: {recipient_email}")
        print(f"Subject: Supplier Approval - {supplier_name}")
        print(f"Body: Dear {supplier_name},\n\nYour supplier application has been approved. You can now log in and manage your products.\n\nBest regards,\nThe Admin Team")
        print(f"-----------------------")

    app.send_mock_approval_email = send_mock_approval_email

    return app