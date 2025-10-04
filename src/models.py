from datetime import datetime
from enum import Enum
from sqlalchemy import (
    Boolean, Column, Date, DateTime, Enum as SqlEnum, Float, ForeignKey, Integer, JSON, String, Text,
)
from sqlalchemy.orm import relationship
from typing import Dict, Optional
from src.database import Base

class RolEnum(str, Enum):
    vendedor = "vendedor"
    supervisor = "supervisor"

class LineaNegocioEnum(str, Enum):
    prevision_exequial = "prevision_exequial"
    bienes_servicios = "bienes_servicios"

class ContratoEstadoEnum(str, Enum):
    pendiente = "pendiente"
    aprobado = "aprobado"
    rechazado = "rechazado"
    anulado = "anulado"

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    email = Column(String(200), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    rol = Column(SqlEnum(RolEnum), nullable=False, index=True)
    activo = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    contratos_creados = relationship(
        "Contrato",
        back_populates="vendedor",
        foreign_keys="Contrato.vendedor_id",
    )
    contratos_supervisados = relationship(
        "Contrato",
        back_populates="supervisor",
        foreign_keys="Contrato.supervisor_id",
    )
    clientes_creados = relationship("Cliente", back_populates="creado_por")

    def __repr__(self) -> str:
        return f"Usuario(id={self.id}, email={self.email}, rol={self.rol})"


class Cliente(Base):
    __tablename__ = "clientes"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(150), nullable=False)
    documento = Column(String(20), nullable=False, unique=True, index=True)
    email = Column(String(200))
    telefono = Column(String(30))
    direccion = Column(String(255))
    activo = Column(Boolean, default=True)
    creado_por_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    creado_por = relationship("Usuario", back_populates="clientes_creados")
    contratos = relationship("Contrato", back_populates="cliente")

    def __repr__(self) -> str:
        return f"Cliente(id={self.id}, documento={self.documento})"


class Plan(Base):
    __tablename__ = "planes"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(150), nullable=False)
    linea_negocio = Column(SqlEnum(LineaNegocioEnum), nullable=False, index=True)
    tipo_plan = Column(String(100), nullable=False, index=True)
    precio_base = Column(Float, nullable=False)
    descripcion = Column(Text)
    caracteristicas = Column(JSON)
    max_beneficiarios = Column(Integer, default=0)
    parentescos_permitidos = Column(JSON, nullable=True)
    max_grado_consanguinidad = Column(Integer, default=0)
    edad_maxima_beneficiario = Column(Integer, nullable=True)
    max_cuotas = Column(Integer, nullable=True)
    activo = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    contratos = relationship("Contrato", back_populates="plan")

    def __repr__(self) -> str:
        return f"Plan(id={self.id}, linea={self.linea_negocio}, tipo={self.tipo_plan})"


class Contrato(Base):
    __tablename__ = "contratos"
    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    plan_id = Column(Integer, ForeignKey("planes.id"), nullable=False)
    vendedor_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    supervisor_id = Column(Integer, ForeignKey("usuarios.id"))
    estado = Column(SqlEnum(ContratoEstadoEnum), default=ContratoEstadoEnum.pendiente, nullable=False)
    precio_final = Column(Float, nullable=False)
    fecha_firma = Column(Date)
    observaciones = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    cliente = relationship("Cliente", back_populates="contratos")
    plan = relationship("Plan", back_populates="contratos")
    vendedor = relationship("Usuario", foreign_keys=[vendedor_id], back_populates="contratos_creados")
    supervisor = relationship("Usuario", foreign_keys=[supervisor_id], back_populates="contratos_supervisados")
    beneficiarios = relationship(
        "Beneficiario",
        back_populates="contrato",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"Contrato(id={self.id}, estado={self.estado})"


class Beneficiario(Base):
    __tablename__ = "beneficiarios"
    id = Column(Integer, primary_key=True, index=True)
    contrato_id = Column(Integer, ForeignKey("contratos.id"), nullable=False)
    nombre = Column(String(150), nullable=False)
    documento = Column(String(20))
    parentesco = Column(String(50))
    edad = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    adicional = Column(Boolean, default=False, nullable=False)
    contrato = relationship("Contrato", back_populates="beneficiarios")

    def __repr__(self) -> str:
        return f"Beneficiario(id={self.id}, nombre={self.nombre})"



GRADOS_CONSANGUINIDAD = {
    # Grado 1 (línea directa)
    "Padre": 1,
    "Madre": 1,
    "Hijo": 1,
    "Hija": 1,
    
    # Grado 2
    "Abuelo": 2,
    "Abuela": 2,
    "Nieto": 2,
    "Nieta": 2,
    "Hermano": 2,
    "Hermana": 2,
    
    # Grado 3
    "Bisabuelo": 3,
    "Bisabuela": 3,
    "Bisnieto": 3,
    "Bisnieta": 3,
    "Tio": 3,
    "Tia": 3,
    "Sobrino": 3,
    "Sobrina": 3,
    
    # Grado 4
    "Primo": 4,
    "Prima": 4,
    "Tio_abuelo": 4,
    "Tia_abuela": 4,
    "Sobrino_nieto": 4,
    "Sobrina_nieta": 4,
    
    # Afinidad (no consanguíneos, grado 0 = siempre permitido)
    "Conyuge": 0,
    "Esposo": 0,
    "Esposa": 0,
    "Pareja": 0,
}

EDAD_MAXIMA_SUGERIDA: Dict[str, Optional[int]] = {
    "padre": 65,
    "madre": 65,
    "abuelo": None,
    "abuela": None,
    "hijo": 25,
    "hija": 25,
    "nieto": 18,
    "nieta": 18,
    "hermano": None,
    "hermana": None,
    "tio": None,
    "tia": None,
    "sobrino": 25,
    "sobrina": 25,
    "primo": None,
    "prima": None,
    "conyuge": None,
    "esposo": None,
    "esposa": None,
    "pareja": None,
}