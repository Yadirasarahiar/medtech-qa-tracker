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

@router.get("", response_model=list[DeviceResponse])
def list_devices(
    device_class: DeviceClass | None = None,
    status_filter: DeviceStatus | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
) -> list[MedicalDevice]:
    stmt = select(MedicalDevice)
    if device_class is not None:
        stmt = stmt.where(MedicalDevice.device_class == device_class)
    if status_filter is not None:
        stmt = stmt.where(MedicalDevice.status == status_filter)
    stmt = stmt.order_by(MedicalDevice.id)
    return list(db.scalars(stmt).all())

@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(device_id: int, db: Session = Depends(get_db)) -> MedicalDevice:
    device = db.get(MedicalDevice, device_id)
    if device is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found",
        )
    return device

@router.patch("/{device_id}", response_model=DeviceResponse)
def update_device(
    device_id: int,
    payload: DeviceUpdate,
    db: Session = Depends(get_db),
) -> MedicalDevice:
    device = db.get(MedicalDevice, device_id)
    if device is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found",
        )

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(device, field, value)

    db.commit()
    db.refresh(device)
    return device