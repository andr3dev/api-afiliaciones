from typing import Iterable, List, Union, Optional

from .email_provider import EmailProvider, ResendAdapter, SMTPAdapter

_default_provider: Optional[EmailProvider] = None


def set_email_provider(provider: EmailProvider) -> None:
    global _default_provider
    _default_provider = provider


def send_email(to_email: Union[str, Iterable[str]], subject: str, html: str) -> bool:
    """Envía un email usando el proveedor configurado. Retorna True si fue exitoso."""
    if _default_provider is None:
        try:
            provider = ResendAdapter(None, None)
        except Exception:
            raise RuntimeError("No hay proveedor de email configurado. Llama a set_email_provider() en el arranque.")
        set_email_provider(provider)

    recipients = [to_email] if isinstance(to_email, str) else list(to_email)
    return _default_provider.send(recipients, subject, html)