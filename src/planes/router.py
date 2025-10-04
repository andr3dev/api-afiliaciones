from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.auth.decorators import require_vendedor_or_supervisor
from src.database import get_db
from src.models import LineaNegocioEnum, Plan
from src.schemas import PlanResponse

from .repository import PlanesRepository

router = APIRouter(prefix="/planes", tags=["Planes"])


@router.get("", response_model=List[PlanResponse])
async def listar_planes(
    activos: bool = Query(True, description="Filtra solo planes activos"),
    db: Session = Depends(get_db),
    current_user = Depends(require_vendedor_or_supervisor),
) -> List[PlanResponse]:
    repo = PlanesRepository(db)
    return repo.list(activo_only=activos)


@router.get("/{linea_negocio}", response_model=List[PlanResponse])
async def listar_por_linea(
    linea_negocio: LineaNegocioEnum,
    activos: bool = Query(True),
    db: Session = Depends(get_db),
    current_user = Depends(require_vendedor_or_supervisor),
) -> List[PlanResponse]:
    repo = PlanesRepository(db)
    planes = repo.list_by_linea(linea_negocio=linea_negocio, activo_only=activos)
    return planes


@router.get("/detalle/{plan_id}", response_model=PlanResponse)
async def obtener_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_vendedor_or_supervisor),
) -> PlanResponse:
    repo = PlanesRepository(db)
    plan = repo.get(plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="Plan no encontrado")
    return plan
