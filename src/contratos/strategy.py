from abc import ABC, abstractmethod
from typing import Dict, Optional
from datetime import date

from fastapi import HTTPException, status
from src.models import GRADOS_CONSANGUINIDAD, Plan, LineaNegocioEnum, EDAD_MAXIMA_SUGERIDA


class ContratoErrorMessages:
    CLIENTE_REQUERIDO = "El cliente_id es obligatorio"
    BENEFICIARIO_REQUERIDO = "Los contratos de previsión exequial requieren al menos un beneficiario"
    BENEFICIARIOS_NO_PERMITIDOS = "Los planes de bienes y servicios no aceptan beneficiarios"
    PRECIO_INFERIOR = "El precio final no puede ser inferior al precio base del plan"
    FECHA_FIRMA_REQUERIDA = "La fecha de firma es obligatoria para bienes y servicios"
    NOMBRE_BENEFICIARIO_REQUERIDO = "El nombre del beneficiario es obligatorio"
    
    @staticmethod
    def max_beneficiarios_excedido(plan_nombre: str, max_ben: int) -> str:
        return f"El plan '{plan_nombre}' permite máximo {max_ben} beneficiarios"
    
    @staticmethod
    def parentesco_no_permitido(nombre: str, parentesco: str, plan_nombre: str) -> str:
        return f"Beneficiario '{nombre}': parentesco '{parentesco}' no permitido en plan '{plan_nombre}'"
    
    @staticmethod
    def edad_excedida(nombre: str, edad_maxima: int) -> str:
        return f"Beneficiario '{nombre}': supera la edad máxima permitida"
    
    @staticmethod
    def cuotas_excedidas(plan_nombre: str, max_cuotas: int) -> str:
        return f"El plan '{plan_nombre}' permite máximo {max_cuotas} cuotas"


# ============================================
# Estrategias de validación
# ============================================

class ValidationStrategy(ABC):
    @abstractmethod
    def validate(self, payload: Dict, plan: Plan) -> None:
        raise NotImplementedError
    
    def _validar_cliente(self, payload: Dict) -> None:
        if not payload.get("cliente_id"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ContratoErrorMessages.CLIENTE_REQUERIDO
            )
    
    def _validar_precio(self, payload: Dict, plan: Plan) -> None:
        precio_final = payload.get("precio_final") or plan.precio_base
        
        if precio_final < plan.precio_base:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{ContratoErrorMessages.PRECIO_INFERIOR} "
                       f"(Base: ${plan.precio_base:,.2f}, Final: ${precio_final:,.2f})"
            )


class PrevisionExequialValidation(ValidationStrategy):
    def validate(self, payload: Dict, plan: Plan) -> None:
        self._validar_cliente(payload)
        
        beneficiarios = payload.get("beneficiarios", [])
        
        if plan.max_beneficiarios and len(beneficiarios) > plan.max_beneficiarios:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ContratoErrorMessages.max_beneficiarios_excedido(
                    plan.nombre, plan.max_beneficiarios
                )
            )
        
        for idx, beneficiario in enumerate(beneficiarios, 1):
            self._validar_beneficiario(beneficiario, idx, plan)
        
        self._validar_precio(payload, plan)
    
    def _validar_beneficiario(self, beneficiario: Dict, idx: int, plan: Plan) -> None:
        # Nombre obligatorio
        nombre = beneficiario.get("nombre", "").strip()
        if not nombre:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Beneficiario #{idx}: {ContratoErrorMessages.NOMBRE_BENEFICIARIO_REQUERIDO}"
            )
        
        # Validar parentesco
        parentesco = beneficiario.get("parentesco")
        if hasattr(plan, "parentescos_permitidos") and plan.parentescos_permitidos:
            if parentesco and parentesco not in plan.parentescos_permitidos:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=ContratoErrorMessages.parentesco_no_permitido(
                        nombre, parentesco, plan.nombre
                    )
                )
        parentesco = beneficiario.get("parentesco")
        edad = beneficiario.get("edad")
    
        # Validar grado de consanguinidad
        if hasattr(plan, "max_grado_consanguinidad") and plan.max_grado_consanguinidad:
            if parentesco:
                grados_map = {k.lower(): v for k, v in GRADOS_CONSANGUINIDAD.items()}
                grado = grados_map.get(parentesco.lower())
                
                if grado is None:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Beneficiario '{nombre}': parentesco '{parentesco}' no reconocido"
                    )
                
                if grado > 0 and grado > plan.max_grado_consanguinidad:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=ContratoErrorMessages.grado_consanguinidad_excedido(
                            nombre, parentesco, grado, plan.max_grado_consanguinidad, plan.nombre
                        )
                    )
        
        # Validar edad máxima del plan
        if hasattr(plan, "edad_maxima_beneficiario") and plan.edad_maxima_beneficiario:
            edad = beneficiario.get("edad")
            if edad and edad > plan.edad_maxima_beneficiario:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=ContratoErrorMessages.edad_excedida(
                        nombre, plan.edad_maxima_beneficiario
                    )
                )
            
        if parentesco and edad:
            edad_maxima_sugerida = EDAD_MAXIMA_SUGERIDA.get(parentesco.lower())
            if edad_maxima_sugerida and edad > edad_maxima_sugerida:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=ContratoErrorMessages.edad_excedida(
                        nombre, plan.edad_maxima_beneficiario
                    )
                )


class BienesServiciosValidation(ValidationStrategy):
    def validate(self, payload: Dict, plan: Plan) -> None:
        """Valida el payload para contratos de bienes y servicios."""
        self._validar_cliente(payload)
        
        # No debe tener beneficiarios
        if payload.get("beneficiarios"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ContratoErrorMessages.BENEFICIARIOS_NO_PERMITIDOS
            )
        
        # Fecha de firma obligatoria
        if not payload.get("fecha_firma"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ContratoErrorMessages.FECHA_FIRMA_REQUERIDA
            )
        
        # Validar precio
        self._validar_precio(payload, plan)
        
        self._validar_cuotas(payload, plan)
    
    def _validar_cuotas(self, payload: Dict, plan: Plan) -> None:
        num_cuotas = payload.get("num_cuotas")
        
        if num_cuotas:
            if num_cuotas < 1:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="El número de cuotas debe ser al menos 1"
                )
            
            if hasattr(plan, "max_cuotas") and plan.max_cuotas:
                if num_cuotas > plan.max_cuotas:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=ContratoErrorMessages.cuotas_excedidas(
                            plan.nombre, plan.max_cuotas
                        )
                    )


# ============================================

class StrategySelector:
    _strategies: Dict[LineaNegocioEnum, ValidationStrategy] = {
        LineaNegocioEnum.prevision_exequial: PrevisionExequialValidation(),
        LineaNegocioEnum.bienes_servicios: BienesServiciosValidation(),
    }
    
    @classmethod
    def for_plan(cls, plan: Plan) -> ValidationStrategy:
        strategy = cls._strategies.get(plan.linea_negocio)
        
        if not strategy:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe estrategia de validación para la línea de negocio '{plan.linea_negocio}'"
            )
        
        return strategy
    
    @classmethod
    def register_strategy(cls, linea_negocio: LineaNegocioEnum, strategy: ValidationStrategy) -> None:
        cls._strategies[linea_negocio] = strategy