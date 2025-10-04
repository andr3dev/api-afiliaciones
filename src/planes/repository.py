from abc import ABC, abstractmethod
from typing import List, Optional
from sqlalchemy.orm import Session
from src.models import LineaNegocioEnum, Plan


class IPlanesRepository(ABC):
    @abstractmethod
    def list(self, activo_only: bool = True) -> List[Plan]:
        pass
    
    @abstractmethod
    def list_by_linea(self, linea_negocio: LineaNegocioEnum, activo_only: bool = True) -> List[Plan]:
        pass
    
    @abstractmethod
    def get(self, plan_id: int) -> Optional[Plan]:
        pass
    
    @abstractmethod
    def get_by_tipo(self, tipo_plan: str) -> Optional[Plan]:
        pass


class PlanesRepository(IPlanesRepository):
    def __init__(self, db: Session) -> None:
        self._db = db

    def list(self, activo_only: bool = True) -> List[Plan]:
        query = self._db.query(Plan)
        if activo_only:
            query = query.filter(Plan.activo.is_(True))
        return query.order_by(Plan.nombre.asc()).all()

    def list_by_linea(self, linea_negocio: LineaNegocioEnum, activo_only: bool = True) -> List[Plan]:
        query = self._db.query(Plan).filter(Plan.linea_negocio == linea_negocio)
        if activo_only:
            query = query.filter(Plan.activo.is_(True))
        return query.order_by(Plan.nombre.asc()).all()

    def get(self, plan_id: int) -> Optional[Plan]:
        return self._db.get(Plan, plan_id)

    def get_by_tipo(self, tipo_plan: str) -> Optional[Plan]:
        return (
            self._db.query(Plan)
            .filter(Plan.tipo_plan == tipo_plan)
            .first()
        )
