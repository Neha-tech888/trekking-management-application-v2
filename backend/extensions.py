from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy


# Shared Flask extension objects. They are attached to the app in app.py.
db = SQLAlchemy()
jwt = JWTManager()
