import os
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from src.auth.decorators import get_current_user, require_roles, require_vendedor, require_supervisor, require_vendedor_or_supervisor
from src.contratos.factory import ContratoFactory
from src.contratos.observer import build_notification_center
from src.contratos.repository import ContratosRepository
from src.database import get_db
from src.models import ContratoEstadoEnum, RolEnum
from src.schemas import ContratoCreate, ContratoEstadoUpdate, ContratoResponse
from src.unit_of_work import UnitOfWork
from src.utils.logger import audit_logger

from src.clientes.repository import ClientesRepository
from src.planes.repository import PlanesRepository

router = APIRouter(prefix="/contratos", tags=["Contratos"])
notification_center = build_notification_center()


def _payload_to_dict(payload):
    return payload.model_dump() if hasattr(payload, "model_dump") else payload.dict()


@router.get("", response_model=List[ContratoResponse])
async def listar_contratos(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user = Depends(require_vendedor_or_supervisor),
) -> List[ContratoResponse]:
    repo = ContratosRepository(db)
    if current_user and current_user.rol == RolEnum.vendedor:
        return repo.list_por_vendedor(current_user.id, skip=skip, limit=limit)
    return repo.list(skip=skip, limit=limit)


@router.post("", response_model=ContratoResponse, status_code=status.HTTP_201_CREATED)
async def crear_contrato(
    payload: ContratoCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_vendedor),
) -> ContratoResponse:
    data = _payload_to_dict(payload)

    clientes_repo = ClientesRepository(db)
    planes_repo = PlanesRepository(db)
    contratos_repo = ContratosRepository(db)

    cliente = clientes_repo.get(data["cliente_id"])
    if not cliente:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado")

    plan = planes_repo.get(data["plan_id"])
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan no encontrado")

    contrato = ContratoFactory.build(data, plan, current_user)
    
    with UnitOfWork(db):
        contratos_repo.add(contrato)

    audit_logger.log_contrato_creado(
        contrato.id,
        current_user.email if current_user else "",
        cliente.documento,
        plan.nombre,
    )

    notification_center.notify(
        "contrato_creado",
        {
            "contrato_id": contrato.id,
            "destinatario": os.getenv("ADMIN_EMAIL", "admin@example.com"),
            "mensaje": f"Contrato #{contrato.id} creado y pendiente de aprobación",
            "telefono": None,
            "cuerpo": f"Se creó el contrato #{contrato.id} para el cliente {cliente.nombre}",
            "asunto": f"Nuevo Contrato #{contrato.id} - {cliente.nombre}",
        },
    )

    return contrato


@router.put("/{contrato_id}/estado", response_model=ContratoResponse)
async def actualizar_estado(
    contrato_id: int,
    payload: ContratoEstadoUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_supervisor),
) -> ContratoResponse:
    repo = ContratosRepository(db)
    contrato = repo.get(contrato_id)
    if not contrato:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contrato no encontrado")

    estado_anterior = contrato.estado
    
    with UnitOfWork(db):
        contrato = repo.actualizar_estado(
            contrato,
            estado=payload.estado,
            supervisor_id=current_user.id if current_user else contrato.supervisor_id,
            observaciones=payload.observaciones,
        )

    audit_logger.log_contrato_cambio_estado(
        contrato_id=contrato.id,
        estado_anterior=estado_anterior.value,
        estado_nuevo=contrato.estado.value,
        usuario_email=current_user.email if current_user else "sistema",
    )

    destinatario = contrato.cliente.email if contrato.cliente and contrato.cliente.email else os.getenv("ADMIN_EMAIL", "admin@example.com")
    notification_center.notify(
        "contrato_actualizado",
        {
            "contrato_id": contrato.id,
            "destinatario": destinatario,
            "mensaje": f"El contrato #{contrato.id} cambió a estado {contrato.estado.value}",
            "telefono": contrato.cliente.telefono if contrato.cliente else None,
            "cuerpo": payload.observaciones or "",
            "asunto": f"Contrato #{contrato.id} - Estado: {contrato.estado.value}",
        },
    )

    return contrato


@router.get("/{contrato_id}", response_model=ContratoResponse)
async def obtener_contrato(
    contrato_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_vendedor_or_supervisor),
) -> ContratoResponse:
    repo = ContratosRepository(db)
    contrato = repo.get(contrato_id)
    if not contrato:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contrato no encontrado")
    if current_user and current_user.rol == RolEnum.vendedor and contrato.vendedor_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No puedes ver contratos de otros vendedores")
    return contrato
