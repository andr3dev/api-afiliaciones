from abc import ABC, abstractmethod
from typing import Dict

from fastapi import HTTPException, status
from src.contratos.strategy import StrategySelector
from src.models import Beneficiario, Contrato, LineaNegocioEnum, Plan, Usuario


class BaseContratoCreator(ABC):
    @abstractmethod
    def build(self, payload: Dict, plan: Plan, vendedor: Usuario) -> Contrato:
        raise NotImplementedError


class PrevisionExequialCreator(BaseContratoCreator):
    def build(self, payload: Dict, plan: Plan, vendedor: Usuario) -> Contrato:
        contrato = Contrato(
            cliente_id=payload["cliente_id"],
            plan_id=plan.id,
            vendedor_id=vendedor.id,
            precio_final=payload.get("precio_final") or plan.precio_base,
            fecha_firma=payload.get("fecha_firma"),
            observaciones=payload.get("observaciones"),
        )
        for beneficiario_data in payload.get("beneficiarios", []):
            beneficiario = Beneficiario(
                nombre=beneficiario_data["nombre"],
                documento=beneficiario_data.get("documento"),
                parentesco=beneficiario_data.get("parentesco"),
                edad=beneficiario_data.get("edad"),
                adicional=bool(beneficiario_data.get("adicional", 0)),
            )
            contrato.beneficiarios.append(beneficiario)
        return contrato


class BienesServiciosCreator(BaseContratoCreator):
    def build(self, payload: Dict, plan: Plan, vendedor: Usuario) -> Contrato:
        return Contrato(
            cliente_id=payload["cliente_id"],
            plan_id=plan.id,
            vendedor_id=vendedor.id,
            precio_final=payload.get("precio_final") or plan.precio_base,
            fecha_firma=payload.get("fecha_firma"),
            observaciones=payload.get("observaciones"),
        )


class ContratoFactory:
    _creators = {
        LineaNegocioEnum.prevision_exequial: PrevisionExequialCreator(),
        LineaNegocioEnum.bienes_servicios: BienesServiciosCreator(),
    }

    @classmethod
    def build(cls, payload: Dict, plan: Plan, vendedor: Usuario) -> Contrato:
        StrategySelector.for_plan(plan).validate(payload, plan)

        creator = cls._creators.get(plan.linea_negocio)
        if not creator:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No hay un creador definido para la línea del plan"
            )

        return creator.build(payload, plan, vendedor)
