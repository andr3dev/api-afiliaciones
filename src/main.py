from dotenv import load_dotenv
load_dotenv() 

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer

from src.auth.router import router as auth_router
from src.clientes.router import router as clientes_router
from src.contratos.router import router as contratos_router
from src.database import db_manager
from src.planes.router import router as planes_router
from src.utils.logger import audit_logger
from src.utils.email_provider import ResendAdapter
from src.utils.send_email import set_email_provider

app = FastAPI(
    title="Modulo de Afiliaciones WEB",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


security_scheme = HTTPBearer()
app.openapi_schema = None
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup() -> None:
    print("=" * 60)
    print("[Startup] Iniciando Modulo de Afiliaciones WEB")

    db_manager.create_tables()
    # Inicializar proveedor de email por defecto (Resend) si está configurado
    try:
        resend_api_key = None
        resend_api_key = None
        adapter = ResendAdapter(resend_api_key)
        set_email_provider(adapter)
        audit_logger.log_info("Proveedor de email (Resend) inicializado")
    except Exception:
        audit_logger.log_info("Proveedor de email no inicializado (Resend no disponible o no configurado)")

    audit_logger.log_info("Sistema iniciado correctamente")


@app.get("/", tags=["General"])
async def root():
    return {
        "mensaje": "Modulo de Afiliaciones WEB",
        "documentacion": "/docs",
    }

app.include_router(auth_router)
app.include_router(clientes_router)
app.include_router(planes_router)
app.include_router(contratos_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
