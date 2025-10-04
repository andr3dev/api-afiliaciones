# 🏢 Módulo de Afiliaciones WEB - FastAPI

## 🏗️ Estructura real del proyecto

Estructura dentro de `src/` (archivos y módulos relevantes):

```
src/
├── main.py
├── database.py            # Singleton: DatabaseManager, get_db()
├── models.py              # Modelos SQLAlchemy y Enums
├── schemas.py             # Schemas Pydantic
├── unit_of_work.py             # Schemas Pydantic
├── auth/
│   ├── router.py          # Endpoints de autenticación (login, token)
│   ├── jwt_config.py      # Singleton: JWTManager (hash/verify, create/validate tokens)
│   └── decorators.py      # Decoradores de autorización para endpoints
├── clientes/
│   ├── repository.py      # Repositorio para clientes
│   └── router.py          # Endpoints CRUD para clientes
├── planes/
│   ├── repository.py      # Repositorio para planes
│   └── router.py          # Endpoints para consultar planes
├── contratos/
│   ├── factory.py         # Factory: creación de contratos según línea
│   ├── strategy.py        # Strategy: validación por tipo de plan
│   ├── repository.py      # Repositorio de contratos
│   ├── observer.py        # Observer: notificaciones (email/sms/console)
│   └── router.py          # Endpoints para crear/gestionar contratos
└── utils/
		├── logger.py          # Singleton: AuditLogger (auditoría)
		└── email_provider.py  # Adapter envío de emails (Resend u otros)
        └── send_email.py      # Utilidad para envío
```

![alt text](img2.png)

## 🚀 Instalación y ejecución rápida

### 1. Crear entorno virtual

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Ejecutar la aplicación

```bash
# Desde la raíz del proyecto
python -m uvicorn src.main:app --reload

# O directamente
python src/main.py
```

La API quedará disponible en: http://localhost:8000
Documentación interactiva: http://localhost:8000/docs

## Modelos de datos

- Usuario: vendedores y supervisores (gestión de roles)
- Cliente: personas que adquieren planes
- Plan: planes disponibles (p. ej. Bienes y Servicios, Previsión Exequial)
- Contrato: contratos creados por vendedores
- Beneficiario: personas asociadas a un contrato

## Sistema de roles y flujo básico

- Roles principales:
  - `Vendedor`: crea clientes y contratos (estado inicial: `pendiente`)
  - `Supervisor`: revisa y cambia el estado de contratos

Flujo habitual:

![alt text](img.png)

1. Vendedor se autentica (`POST /auth/login`)
2. Consulta planes (`GET /planes/{tipo}`)
3. Crea cliente si no existe (`POST /clientes`)
4. Crea contrato (`POST /contratos`) → estado `pendiente`
5. Notificación a supervisor (observer)
6. Supervisor aprueba/rechaza (`PUT /contratos/{id}/estado`)
7. Si se aprueba, notificación al cliente

## Estados posibles del contrato

- `pendiente`: Recién creado, en espera
- `aprobado`: Aprobado por supervisor
- `rechazado`: Rechazado por supervisor
- `anulado`: Anulado por actor autorizado
