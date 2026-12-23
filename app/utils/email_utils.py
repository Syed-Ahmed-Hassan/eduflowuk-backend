import logging
import smtplib
from email.message import EmailMessage

from app.settings import settings

logger = logging.getLogger(__name__)


def send_email(to_email: str, subject: str, body: str) -> None:
    frontend = settings.frontend_url or "http://localhost:5173"
    full_body = f"{body}\n\n{frontend}"

    if not settings.smtp_host:
        logger.info("Email to %s | %s | %s", to_email, subject, full_body)
        return

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = settings.smtp_from or "noreply@eduflowuk.local"
    message["To"] = to_email
    message.set_content(full_body)

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port or 587, timeout=20) as smtp:
        smtp.starttls()
        if settings.smtp_username and settings.smtp_password:
            smtp.login(settings.smtp_username, settings.smtp_password)
        smtp.send_message(message)
