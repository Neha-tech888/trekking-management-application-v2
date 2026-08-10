# Backend Jobs - Reminders, Monthly Reports and Async CSV Export

Implemented Celery with Redis broker/result backend. Celery Beat schedules daily upcoming-trek reminders and a monthly Admin activity report. The monthly HTML report includes treks conducted, unique participants, booking count and popular treks. Trekker booking-history CSV export is queued asynchronously and creates an in-app completion notification. SMTP email delivery is supported through environment variables.
