import logging
from datetime import datetime
from typing import Optional


class AuditLogger:
    _instance = None
    _logger = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AuditLogger, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        if self._logger is None:
            self._logger = logging.getLogger("AuditLogger")
            self._logger.setLevel(logging.INFO)
            
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            
            formatter = logging.Formatter(
                '%(asctime)s - [AUDIT] - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            console_handler.setFormatter(formatter)
            self._logger.addHandler(console_handler)

    def log_login(self, usuario_email: str, exitoso: bool):
        resultado = "EXITOSO" if exitoso else "FALLIDO"
        self._logger.info(f"LOGIN {resultado}: {usuario_email}")

    def log_contrato_creado(self, contrato_id: int, vendedor_email: str, cliente_documento: str, plan_nombre: str):
        self._logger.info(
            f"CONTRATO CREADO: ID={contrato_id} | "
            f"Vendedor={vendedor_email} | "
            f"Cliente={cliente_documento} | "
            f"Plan={plan_nombre}"
        )

    def log_contrato_cambio_estado(
        self, 
        contrato_id: int, 
        estado_anterior: str, 
        estado_nuevo: str, 
        usuario_email: str
    ):
        self._logger.info(
            f"CAMBIO ESTADO CONTRATO: ID={contrato_id} | "
            f"{estado_anterior} → {estado_nuevo} | "
            f"Por: {usuario_email}"
        )

    def log_cliente_creado(self, cliente_id: int, documento: str, vendedor_email: str):
        self._logger.info(
            f"CLIENTE CREADO: ID={cliente_id} | "
            f"Documento={documento} | "
            f"Por: {vendedor_email}"
        )

    def log_notificacion_enviada(
        self, 
        tipo: str, 
        destinatario: str, 
        contrato_id: int, 
        exitoso: bool
    ):
        resultado = "EXITOSO" if exitoso else "FALLIDO"
        self._logger.info(
            f"NOTIFICACIÓN {resultado}: Tipo={tipo} | "
            f"Destinatario={destinatario} | "
            f"Contrato={contrato_id}"
        )

    def log_error(self, mensaje: str, detalle: Optional[str] = None):
        if detalle:
            self._logger.error(f"ERROR: {mensaje} | Detalle: {detalle}")
        else:
            self._logger.error(f"ERROR: {mensaje}")

    def log_info(self, mensaje: str):
        self._logger.info(mensaje)


# Instancia única del AuditLogger (Singleton)
audit_logger = AuditLogger()