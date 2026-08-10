from celery import Celery, Task
from celery.schedules import crontab


def celery_init_app(app):
    """Create Celery and make every task run inside Flask app context."""

    class FlaskTask(Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery_app = Celery(app.import_name, task_cls=FlaskTask)
    celery_app.config_from_object(app.config["CELERY"])

    # Celery Beat schedules required by the project.
    celery_app.conf.beat_schedule = {
        "daily-upcoming-trek-reminders": {
            "task": "tasks.daily_trek_reminders",
            "schedule": crontab(hour=9, minute=0),
        },
        "monthly-admin-activity-report": {
            "task": "tasks.scheduled_monthly_report",
            "schedule": crontab(day_of_month=1, hour=8, minute=0),
        },
    }

    celery_app.set_default()
    app.extensions["celery"] = celery_app
    return celery_app
