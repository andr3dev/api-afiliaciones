"""
    python init_data.py
"""

from dotenv import load_dotenv
load_dotenv()  # Cargar .env para DATABASE_URL / DB_*

from src.database import db_manager, get_db
from src.models import Usuario, RolEnum, Plan, LineaNegocioEnum
from src.auth.jwt_config import jwt_manager
import json


def init_users():
    """Crea usuarios de prueba"""
    db = next(get_db())
    
    # Verificar si ya existen usuarios
    existing_users = db.query(Usuario).count()
    if existing_users > 0:
        print("⚠️  Ya existen usuarios en la base de datos. Saltando creación...")
        return
    
    print("📝 Creando usuarios de prueba...")
    
    # Usuario Supervisor
    supervisor = Usuario(
        nombre="María Supervisor",
        email="super@example.com",
        password_hash=jwt_manager.hash_password("123"),
        rol=RolEnum.supervisor,
        activo=1
    )
    
    # Usuario Vendedor
    vendedor = Usuario(
        nombre="Juan Vendedor",
        email="asesor@example.com",
        password_hash=jwt_manager.hash_password("123"),
        rol=RolEnum.vendedor,
        activo=1
    )
    
    db.add(supervisor)
    db.add(vendedor)
    db.commit()
    
    print("✅ Usuarios creados:")
    print("   - super@example.com / 123 (Supervisor)")
    print("   - asesor@example.com / 123 (Vendedor)")


def init_planes():
    """Crea planes de prueba"""
    db = next(get_db())
    
    # Verificar si ya existen planes
    existing_plans = db.query(Plan).count()
    if existing_plans > 0:
        print("⚠️  Ya existen planes en la base de datos. Saltando creación...")
        return
    
    print("📝 Creando planes de prueba...")
    
    planes_exequial = [
        {
            "nombre": "Plan Empresarial Básico",
            "linea_negocio": LineaNegocioEnum.prevision_exequial,
            "tipo_plan": "empresarial_basico",
            "precio_base": 500000.0,
            "descripcion": "Plan básico para empresas con cobertura estándar",
            "caracteristicas": json.dumps({
                "servicio_basico": True,
                "asesoría_legal": False,
                "traslado_nacional": False
            }),
            "max_beneficiarios": 5,
            "max_grado_consanguinidad": 2
        },
        {
            "nombre": "Plan Empresarial Total",
            "linea_negocio": LineaNegocioEnum.prevision_exequial,
            "tipo_plan": "empresarial_total",
            "precio_base": 1200000.0,
            "descripcion": "Plan completo para empresas con todas las coberturas",
            "caracteristicas": json.dumps({
                "servicio_completo": True,
                "asesoría_legal": True,
                "traslado_internacional": True,
                "sala_velacion_premium": True
            }),
            "max_beneficiarios": 10,
            "max_grado_consanguinidad": 2
        },
        {
            "nombre": "Plan Individual Plus",
            "linea_negocio": LineaNegocioEnum.prevision_exequial,
            "tipo_plan": "individual_plus",
            "precio_base": 350000.0,
            "descripcion": "Plan individual con beneficios adicionales",
            "caracteristicas": json.dumps({
                "servicio_completo": True,
                "asesoría_psicológica": True
            }),
            "max_beneficiarios": 1,
            "max_grado_consanguinidad": 2
        },
        {
            "nombre": "Plan Familiar",
            "linea_negocio": LineaNegocioEnum.prevision_exequial,
            "tipo_plan": "familiar",
            "precio_base": 800000.0,
            "descripcion": "Plan para toda la familia",
            "caracteristicas": json.dumps({
                "cobertura_familiar": True,
                "traslado_nacional": True
            }),
            "max_beneficiarios": 6,
            "max_grado_consanguinidad": 2
        }
    ]
    
    planes_bienes = [
        {
            "nombre": "Plan Pagaré - Osario Simple",
            "linea_negocio": LineaNegocioEnum.bienes_servicios,
            "tipo_plan": "pagare_osario",
            "precio_base": 2500000.0,
            "descripcion": "Adquisición de osario individual mediante pagaré",
            "caracteristicas": json.dumps({
                "tipo": "osario_simple",
                "ubicacion": "cementerio_central",
                "mantenimiento_incluido": True
            }),
            "max_beneficiarios": 0,
            "max_grado_consanguinidad": 0
        },
        {
            "nombre": "Plan Pagaré - Osario Doble",
            "linea_negocio": LineaNegocioEnum.bienes_servicios,
            "tipo_plan": "pagare_osario_doble",
            "precio_base": 4500000.0,
            "descripcion": "Adquisición de osario doble mediante pagaré",
            "caracteristicas": json.dumps({
                "tipo": "osario_doble",
                "ubicacion": "cementerio_central",
                "mantenimiento_incluido": True
            }),
            "max_beneficiarios": 0,
            "max_grado_consanguinidad": 0
        },
        {
            "nombre": "Plan Cremación",
            "linea_negocio": LineaNegocioEnum.bienes_servicios,
            "tipo_plan": "cremacion",
            "precio_base": 1800000.0,
            "descripcion": "Servicio de cremación de restos o cuerpo",
            "caracteristicas": json.dumps({
                "tipo_cremacion": "completa",
                "urna_basica_incluida": True,
                "certificado_cremacion": True
            }),
            "max_beneficiarios": 0,
            "max_grado_consanguinidad": 0
        },
        {
            "nombre": "Plan Post Memorial",
            "linea_negocio": LineaNegocioEnum.bienes_servicios,
            "tipo_plan": "post_memorial",
            "precio_base": 3200000.0,
            "descripcion": "Exhumación + Osario",
            "caracteristicas": json.dumps({
                "exhumacion_incluida": True,
                "osario_incluido": True,
                "tramites_legales": True
            }),
            "max_beneficiarios": 0,
            "max_grado_consanguinidad": 0
        },
        {
            "nombre": "Plan Vivencia",
            "linea_negocio": LineaNegocioEnum.bienes_servicios,
            "tipo_plan": "vivencia",
            "precio_base": 2800000.0,
            "descripcion": "Exhumación + Cremación de restos",
            "caracteristicas": json.dumps({
                "exhumacion_incluida": True,
                "cremacion_restos": True,
                "urna_incluida": True
            }),
            "max_beneficiarios": 0,
            "max_grado_consanguinidad": 0,
            
        }
    ]
    
    # Agregar todos los planes
    for plan_data in planes_exequial + planes_bienes:
        # Ya no filtramos max_grado_consanguinidad; el modelo ahora lo soporta
        plan = Plan(**plan_data)
        db.add(plan)
    
    db.commit()
    
    print(f"✅ Planes creados:")
    print(f"   - {len(planes_exequial)} planes de Previsión Exequial")
    print(f"   - {len(planes_bienes)} planes de Bienes y Servicios")


def main():
    """Función principal de inicialización"""
    print("=" * 60)
    print("🚀 Inicializando datos de prueba")
    print("=" * 60)
    
    # Crear tablas si no existen
    db_manager.create_tables()
    
    # Inicializar datos
    init_users()
    init_planes()
    
    print("=" * 60)
    print("✅ Inicialización completada")
    print("=" * 60)
    print("\n📖 Credenciales de acceso:")
    print("   Supervisor: supervisor@example.com / supervisor123")
    print("   Vendedor: vendedor@example.com / vendedor123")
    print("\n🌐 Inicia el servidor con: python src/main.py")
    print("   Documentación: http://localhost:8000/docs")


if __name__ == "__main__":
    main()