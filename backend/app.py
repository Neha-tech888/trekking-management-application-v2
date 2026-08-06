from flask import Flask, jsonify
from flask_cors import CORS

from auth_routes import auth_bp
from admin_routes import admin_bp
from config import Config
from extensions import db, jwt
from seed import create_default_admin
from staff_routes import staff_bp
from trekker_routes import trekker_bp


def create_app():
    """
    Create and configure the Flask application.
    """

    app = Flask(__name__)

    app.config.from_object(Config)

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": [
                    "http://localhost:5173",
                    "http://127.0.0.1:5173",
                ]
            }
        },
    )

    db.init_app(app)
    jwt.init_app(app)

    # Connect authentication routes with Flask.
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(staff_bp)
    app.register_blueprint(trekker_bp)

    @app.get("/api/health")
    def health_check():
        return jsonify(
            {
                "message": "Trekking Management API is running",
                "status": "success",
            }
        ), 200

    @jwt.unauthorized_loader
    def missing_token(reason):
        return jsonify(
            {
                "message": "Authentication token is required."
            }
        ), 401

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return jsonify(
            {
                "message": "The authentication token is invalid."
            }
        ), 422

    @jwt.expired_token_loader
    def expired_token(jwt_header, jwt_payload):
        return jsonify(
            {
                "message": "The authentication token has expired."
            }
        ), 401

    with app.app_context():
        db.create_all()
        create_default_admin()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
    )