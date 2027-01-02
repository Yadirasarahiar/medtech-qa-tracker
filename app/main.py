from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.routers import devices

app = FastAPI(
    title = settings.app_name,
    version = "0.1.0",
    description = "Lightweight REST API for managing medical devices, ECNs, and validation protocols."
)
app.include_router(devices.router)

@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)) -> dict[str, str]: #Aqui Depends(get_db) le inyecta la sesión de base de datos automáticamente
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection failed",
        ) from exc

    return {
        "status": "ok",
        "database": "connected",
        "environment": settings.environment,
    }
