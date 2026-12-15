"""" Crear el puente entre Python (SQLAlchemy) y tu PostgreSQL usando settings.database_url"""
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

#La siguiente clase sera el molde Base de mis futuras tablas

class Base(DeclarativeBase):
    """Clase base para todas las tablas de SQLAlchemy"""


engine = create_engine(settings.database_url, pool_pre_ping=True) 
#conecta de nuevo si se desconecto de POSTGRES
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
"""es la fábrica de "mesas de trabajo" individuales. Imagina que 5 usuarios entran a tu API al mismo tiempo. 
No quieres que los 5 mezclen sus consultas o cambios en una sola hoja. 
Cada petición pide su propia sesión temporal (db = SessionLocal()), 
trabaja ahí aislada y al final la cierra."""

#Esto basicamente para abrir y cerar sesiones de consulta en mi Api usando los endpoints
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()