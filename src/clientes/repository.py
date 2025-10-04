from abc import ABC, abstractmethod
from typing import List, Optional
from sqlalchemy.orm import Session
from src.models import Cliente


class IClientesRepository(ABC):
    @abstractmethod
    def get(self, cliente_id: int) -> Optional[Cliente]:
        pass
    
    @abstractmethod
    def get_by_documento(self, documento: str) -> Optional[Cliente]:
        pass
    
    @abstractmethod
    def add(self, cliente: Cliente) -> None:
        pass
    
    @abstractmethod
    def list(self, skip: int = 0, limit: int = 100) -> List[Cliente]:
        pass
    
    @abstractmethod
    def delete(self, cliente: Cliente) -> None:
        pass


class ClientesRepository(IClientesRepository):
    def __init__(self, db: Session) -> None:
        self._db = db

    def get(self, cliente_id: int) -> Optional[Cliente]:
        return self._db.get(Cliente, cliente_id)

    def get_by_documento(self, documento: str) -> Optional[Cliente]:
        return (
            self._db.query(Cliente)
            .filter(Cliente.documento == documento)
            .first()
        )

    def add(self, cliente: Cliente) -> None:
        self._db.add(cliente)

    def list(self, skip: int = 0, limit: int = 100) -> List[Cliente]:
        return (
            self._db.query(Cliente)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def delete(self, cliente: Cliente) -> None:
        self._db.delete(cliente)
