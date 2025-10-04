from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.auth.decorators import get_current_user
from src.auth.jwt_config import jwt_manager
from src.database import get_db
from src.models import Usuario
from src.schemas import LoginRequest, TokenResponse, UsuarioPayload, UsuarioResponse
from src.utils.logger import audit_logger

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/login", response_model=TokenResponse)
async def login(credentials: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    usuario = db.query(Usuario).filter(Usuario.email == credentials.email).first()

    if not usuario or not jwt_manager.verify_password(credentials.password, usuario.password_hash):
        audit_logger.log_login(credentials.email, False)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas")

    if not usuario.activo:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Usuario inactivo")

    audit_logger.log_login(usuario.email, True)
    payload = jwt_manager.build_user_payload(usuario)
    token = jwt_manager.create_access_token(payload)
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UsuarioResponse)
async def me(
    current_user = Depends(get_current_user),
) -> UsuarioResponse:
    return UsuarioResponse(
        id=current_user.id,
        email=current_user.email,
        nombre=current_user.nombre,
        rol=current_user.rol,
        activo=current_user.activo
    )
