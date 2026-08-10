"""Celery command entry point.

Windows command:
    celery -A celery_worker.celery worker --loglevel=info --pool=solo

Beat command:
    celery -A celery_worker.celery beat --loglevel=info
"""

from app import app as flask_app


celery = flask_app.extensions["celery"]
