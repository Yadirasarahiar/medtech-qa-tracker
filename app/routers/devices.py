from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.device import DeviceClass, DeviceStatus, MedicalDevice
from app.schemas.device import DeviceCreate, DeviceResponse, DeviceUpdate

router = APIRouter(prefix="/api/v1/devices", tags=["Devices"])    #como iniciacion para los endpoints
@router.post("", status_code = status.HTTP_201_CREATED, response_model = DeviceResponse)
def create_device(payload: DeviceCreate, db: Session = Depends(get_db)) -> MedicalDevice: 
    device = MedicalDevice(**payload.model_dump()) 
    db.add(device)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Device with this part_number already exists",
        ) from exc
    db.refresh(device)
    return device

