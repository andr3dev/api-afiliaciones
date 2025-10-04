import os
from datetime import datetime, timedelta
from typing import Any, Dict, Optional, Union

import hashlib
import hmac
from jose import JWTError, jwt

from src.models import RolEnum, Usuario
from src.schemas import UsuarioPayload


class JWTManager:
    _instance: Optional["JWTManager"] = None

    def __new__(cls) -> "JWTManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self) -> None:
        self.secret_key = os.getenv("JWT_SECRET_KEY", "change_me")
        self.algorithm = os.getenv("JWT_ALGORITHM", "HS256")
        self.access_token_expire_minutes = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
        self.password_salt = os.getenv("JWT_PASSWORD_SALT", "fastapi-patterns")

    # ----- Password helpers -----

    def hash_password(self, password: str) -> str:
        salt = self.password_salt.encode("utf-8")
        hashed = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310000)
        return hashed.hex()

    def verify_password(self, password: str, password_hash: str) -> bool:
        return hmac.compare_digest(self.hash_password(password), password_hash)

    # ----- JWT helpers -----

    def create_access_token(
        self,
        payload: Dict[str, Any],
        expires_delta: Optional[timedelta] = None,
    ) -> str:
        to_encode = payload.copy()
        expire = datetime.utcnow() + (expires_delta or timedelta(minutes=self.access_token_expire_minutes))
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)

    def decode_token(self, token: str) -> Dict[str, Any]:
        return jwt.decode(token, self.secret_key, algorithms=[self.algorithm])

    def build_user_payload(self, usuario: Usuario) -> Dict[str, Any]:
        user_payload = UsuarioPayload(
            id=usuario.id,
            email=usuario.email,
            nombre=usuario.nombre,
            rol=usuario.rol
        )
        return {
            "sub": str(usuario.id),
            "email": usuario.email,
            "nombre": usuario.nombre,
            "rol": usuario.rol,
        }

    def validate_token(self, token: str) -> Dict[str, Any]:
        try:
            return self.decode_token(token)
        except JWTError as exc:
            raise ValueError("Token inválido o expirado") from exc


def parse_user_id(payload: Dict[str, Any]) -> int:
    return int(payload.get("sub"))


jwt_manager = JWTManager()
