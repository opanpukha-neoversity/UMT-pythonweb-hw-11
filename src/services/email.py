import logging
import smtplib
from email.message import EmailMessage

from src.conf.config import get_settings
from src.database.models import User
from src.services.auth import AuthService

logger = logging.getLogger(__name__)
settings = get_settings()


class EmailService:
    def send_verification_email(self, user: User) -> None:
        token = AuthService().create_email_token(user.email)
        verify_link = f"{settings.backend_host}/api/auth/verify-email/{token}"

        message = EmailMessage()
        message["Subject"] = "Verify your email"
        message["From"] = settings.mail_from
        message["To"] = user.email
        message.set_content(
            f"Hello, {user.username}!\n\n"
            f"Please verify your email by opening this link:\n{verify_link}\n\n"
            f"If you did not register, ignore this email."
        )

        try:
            if settings.mail_ssl_tls:
                with smtplib.SMTP_SSL(settings.mail_server, settings.mail_port) as server:
                    self._login_if_needed(server)
                    server.send_message(message)
            else:
                with smtplib.SMTP(settings.mail_server, settings.mail_port) as server:
                    if settings.mail_starttls:
                        server.starttls()
                    self._login_if_needed(server)
                    server.send_message(message)
        except Exception as exc:  # pragma: no cover
            logger.warning("Could not send verification email. Link: %s. Error: %s", verify_link, exc)

    def _login_if_needed(self, server: smtplib.SMTP) -> None:
        if settings.mail_use_credentials and settings.mail_username and settings.mail_password:
            server.login(settings.mail_username, settings.mail_password)
