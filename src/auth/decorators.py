from typing import Iterable, Optional

from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from src.auth.jwt_config import jwt_manager, parse_user_id
from src.database import get_db
from src.models import Usuario
security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Usuario:
    """Dependencia para obtener el usuario actual autenticado."""
    token = credentials.credentials
    try:
        payload = jwt_manager.validate_token(token)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas",
        ) from exc

    usuario = db.get(Usuario, parse_user_id(payload))
    if not usuario or not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado o inactivo",
        )
    
    return usuario


def require_roles(roles: Iterable[str]):
    allowed_roles = set(roles)
    
    def role_checker(current_user: Usuario = Depends(get_current_user)) -> Usuario:
        if current_user.rol not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permisos para esta acción",
            )
        return current_user
    
    return role_checker


require_vendedor = require_roles({"vendedor"})
require_supervisor = require_roles({"supervisor"})
require_admin = require_roles({"admin"})
require_vendedor_or_supervisor = require_roles({"vendedor", "supervisor"})
