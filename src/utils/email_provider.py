from __future__ import annotations

import os
import smtplib
from abc import ABC, abstractmethod
from email.message import EmailMessage
from typing import Iterable, List, Union

import resend


class EmailProvider(ABC):
    @abstractmethod
    def send(self, to: Union[str, Iterable[str]], subject: str, html: str) -> bool:
        raise NotImplementedError


class ResendAdapter(EmailProvider):
    def __init__(self, api_key: str | None = None, from_email: str | None = None) -> None:
        if resend is None:
            raise RuntimeError("resend SDK no disponible")
        self.api_key = api_key or os.getenv("EMAIL_RESEND_API_KEY") or os.getenv("RESEND_API_KEY")
        resend.api_key = self.api_key
        self.from_email = from_email or os.getenv("EMAIL_FROM") or os.getenv("FROM_EMAIL", "noreply@tu-dominio.com")

    def send(self, to: Union[str, Iterable[str]], subject: str, html: str) -> bool:
        recipients: List[str] = [to] if isinstance(to, str) else list(to)
        payload = {
            "from": self.from_email,
            "to": recipients,
            "subject": subject,
            "html": html,
        }
        try:
            resp = resend.Emails.send(payload)
            return bool(resp)
        except Exception:
            return False


class SMTPAdapter(EmailProvider):
    def __init__(self, host: str, port: int = 25, user: str | None = None, password: str | None = None, use_tls: bool = False, from_email: str | None = None) -> None:
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.use_tls = use_tls
        self.from_email = from_email or user or os.getenv("EMAIL_FROM") or "noreply@tu-dominio.com"

    def send(self, to: Union[str, Iterable[str]], subject: str, html: str) -> bool:
        recipients: List[str] = [to] if isinstance(to, str) else list(to)
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = self.from_email
        msg["To"] = ", ".join(recipients)
        msg.set_content(html, subtype="html")

        try:
            if self.use_tls:
                server = smtplib.SMTP(self.host, self.port)
                server.starttls()
            else:
                server = smtplib.SMTP(self.host, self.port)

            if self.user and self.password:
                server.login(self.user, self.password)

            server.send_message(msg)
            server.quit()
            return True
        except Exception:
            return False
