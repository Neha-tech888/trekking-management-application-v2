from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager


# These extension objects are created here.
# They will be connected to the Flask application inside app.py.
db = SQLAlchemy()
jwt = JWTManager()