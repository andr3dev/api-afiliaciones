import json
from datetime import date, datetime
from typing import List, Optional, Union

from pydantic import BaseModel, EmailStr, Field, field_validator
from src.models import ContratoEstadoEnum, LineaNegocioEnum, RolEnum


class LoginRequest(BaseModel):
    email: EmailStr = Field(...,
        examples=["asesor@example.com"]
    )
    password: str = Field(...,
        examples=["123"]
    )

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UsuarioBase(BaseModel):
    email: EmailStr
    nombre: str
    rol: RolEnum

    model_config = {
        "from_attributes": True
    }

class UsuarioCreate(UsuarioBase):
    password: str

class UsuarioResponse(UsuarioBase):
    id: int
    activo: bool

class UsuarioPayload(BaseModel):
    id: int
    email: EmailStr
    nombre: str
    rol: RolEnum

# ----------- CLIENTES -----------
class ClienteBase(BaseModel):
    nombre: str = Field(..., max_length=150, examples=["Juan Perez"])
    documento: str = Field(..., max_length=20, examples=["444"])
    email: Optional[EmailStr] = None
    telefono: Optional[str] = Field(default=None, max_length=30, examples=["3001234567"])
    direccion: Optional[str] = Field(default=None, max_length=255, examples=["CALLE FALSA 123"])

class ClienteCreate(ClienteBase):
    pass

class ClienteResponse(ClienteBase):
    id: int
    activo: bool
    created_at: datetime
    model_config = {
        "from_attributes": True
    }


# ----------- PLANES -----------
class PlanResponse(BaseModel):
    id: int
    nombre: str
    linea_negocio: LineaNegocioEnum
    tipo_plan: str
    precio_base: float
    descripcion: Optional[str]
    caracteristicas: Optional[dict]
    max_beneficiarios: int
    parentescos_permitidos: Optional[dict]
    max_grado_consanguinidad: int | None = 0
    edad_maxima_beneficiario: Optional[int] = None
    max_cuotas: Optional[int] = None
    activo: bool

    @field_validator('caracteristicas', mode='before')
    @classmethod
    def parse_caracteristicas(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return {}
        return v
    
    model_config = {
        "from_attributes": True
    }

# ----------- CONTRATOS -----------
class BeneficiarioCreate(BaseModel):
    nombre: str
    documento: Optional[str] = None
    parentesco: Optional[str] = None
    edad: int
    adicional: bool = False


class BeneficiarioResponse(BeneficiarioCreate):
    id: int
    model_config = {
        "from_attributes": True
    }

class ContratoCreate(BaseModel):
    cliente_id: int = Field(...,
        examples=[1]
    )
    plan_id: int = Field(...,
        examples=[1]
    )
    precio_final: Optional[float] = Field(...,
        examples=[18000]
    )
    fecha_firma: Optional[date] = None
    observaciones: Optional[str] = Field(...,
        examples=["Afiliacion Plan Basico"]
    )
    beneficiarios: List[BeneficiarioCreate] = Field(default=[], examples=[[]])

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "cliente_id": 1,
                    "plan_id": 1,
                    "precio_final": 18000,
                    "fecha_firma": "2025-10-02",
                    "observaciones": "Afiliacion Plan Basico",
                    "beneficiarios": [
                        {
                            "nombre": "María García",
                            "documento": "12345678",
                            "parentesco": "Conyuge",
                            "edad": 30
                        },
                        {
                            "nombre": "Juan García",
                            "documento": "87654321",
                            "parentesco": "Hijo",
                            "edad": 5
                        },
                        {
                            "nombre": "Ana García",
                            "documento": "11223344",
                            "parentesco": "Hija",
                            "edad": 22,
                            "adicional": True
                        }
                    ]
                }
            ]
        }
    }
    
class ContratoResponse(BaseModel):
    id: int
    cliente_id: int
    plan_id: int
    vendedor_id: int
    supervisor_id: Optional[int]
    estado: ContratoEstadoEnum
    precio_final: float
    fecha_firma: Optional[date]
    observaciones: Optional[str]
    beneficiarios: List[BeneficiarioResponse] = []
    created_at: datetime
    updated_at: datetime
    
    model_config = {
        "from_attributes": True
    }

class ContratoEstadoUpdate(BaseModel):
    estado: ContratoEstadoEnum
    observaciones: Optional[str] = None


# ----------- REPORTES -----------
class HealthResponse(BaseModel):
    status: str
    database: str
