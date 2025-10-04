from abc import ABC, abstractmethod
from typing import Dict, List

from src.utils.logger import audit_logger
from src.utils.send_email import send_email


class Observer(ABC):
    @abstractmethod
    def update(self, event: str, data: Dict) -> None:
        raise NotImplementedError


class NotificationSubject:
    def __init__(self) -> None:
        self._observers: List[Observer] = []

    def attach(self, observer: Observer) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: Observer) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event: str, data: Dict) -> None:
        for observer in self._observers:
            observer.update(event, data)


class ConsoleObserver(Observer):
    def update(self, event: str, data: Dict) -> None:
        mensaje = f"[Observer-Console] Evento={event} Datos={data}"
        print(mensaje)
        audit_logger.log_notificacion_enviada("console", data.get("destinatario", "console"), data.get("contrato_id", 0), True)


class EmailObserver(Observer):
    def update(self, event: str, data: Dict) -> None:
        destinatario = data.get("destinatario")
        if not destinatario:
            return
        asunto = data.get("asunto", f"Actualización contrato #{data.get('contrato_id')}")
        cuerpo = data.get("cuerpo", "")
        enviado = send_email(destinatario, asunto, cuerpo)
        audit_logger.log_notificacion_enviada("email", destinatario, data.get("contrato_id", 0), enviado)


class SMSObserver(Observer):
    def update(self, event: str, data: Dict) -> None:
        destinatario = data.get("telefono")
        if not destinatario:
            return
        mensaje = data.get("mensaje", "")
        print(f"Enviando SMS a {destinatario}: {mensaje}")
        audit_logger.log_notificacion_enviada("sms", destinatario, data.get("contrato_id", 0), True)


def build_notification_center() -> NotificationSubject:
    subject = NotificationSubject()
    subject.attach(ConsoleObserver())
    subject.attach(EmailObserver())
    subject.attach(SMSObserver())
    return subject
