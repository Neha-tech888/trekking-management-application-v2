import smtplib
from email.message import EmailMessage

from flask import current_app


def send_html_email(recipient, subject, html_body, plain_body=None):
    """Send email through SMTP when credentials are configured.

    Returns (sent: bool, message: str). The scheduled jobs always create an
    in-app notification even when email sending is intentionally suppressed.
    """
    if current_app.config["MAIL_SUPPRESS_SEND"]:
        return False, "Email sending is suppressed by configuration."

    username = current_app.config["MAIL_USERNAME"]
    password = current_app.config["MAIL_PASSWORD"]
    sender = current_app.config["MAIL_DEFAULT_SENDER"] or username

    if not recipient or not username or not password or not sender:
        return False, "Email credentials are not configured."

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = recipient
    message.set_content(plain_body or "Please view the HTML version of this message.")
    message.add_alternative(html_body, subtype="html")

    try:
        with smtplib.SMTP(
            current_app.config["MAIL_SERVER"],
            current_app.config["MAIL_PORT"],
            timeout=20,
        ) as server:
            if current_app.config["MAIL_USE_TLS"]:
                server.starttls()
            server.login(username, password)
            server.send_message(message)
        return True, "Email sent successfully."
    except Exception as exc:  # pragma: no cover - network/provider dependent
        return False, f"Email could not be sent: {exc}"
