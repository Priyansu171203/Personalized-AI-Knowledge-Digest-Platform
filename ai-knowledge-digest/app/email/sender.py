import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional
from app.config.settings import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD
from app.config.logging import logger


class EmailSender:
    """Send emails via SMTP"""

    def __init__(self):
        self.host = SMTP_HOST
        self.port = SMTP_PORT
        self.user = SMTP_USER
        self.password = SMTP_PASSWORD

    def send_email(
        self, recipient: str, subject: str, body: str, html: bool = True
    ) -> bool:
        """Send an email"""

        if not self.user or not self.password:
            logger.error("Email credentials not configured")
            return False

        try:
            # Create message
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.user
            msg["To"] = recipient

            # Attach body
            mime_type = "html" if html else "plain"
            msg.attach(MIMEText(body, mime_type))

            # Send email
            with smtplib.SMTP(self.host, self.port) as server:
                server.starttls()
                server.login(self.user, self.password)
                server.sendmail(self.user, recipient, msg.as_string())

            logger.info(f"Email sent to {recipient}")
            return True

        except smtplib.SMTPException as e:
            logger.error(f"SMTP error sending email to {recipient}: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Error sending email to {recipient}: {str(e)}")
            return False

    def send_batch_emails(
        self, recipients: List[str], subject: str, body: str, html: bool = True
    ) -> int:
        """Send emails to multiple recipients"""

        sent_count = 0
        for recipient in recipients:
            if self.send_email(recipient, subject, body, html):
                sent_count += 1

        logger.info(f"Sent {sent_count}/{len(recipients)} emails")
        return sent_count
