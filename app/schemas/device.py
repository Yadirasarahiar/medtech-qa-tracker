from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from app.models.device import DeviceClass , DeviceStatus

class DeviceCreate(BaseModel):
    part_number: str = Field(..., min_length=2, max_length=64)
    name: str = Field(...,min_length=2, max_length=200)
    device_class: DeviceClass
    current_revision: str = Field(default="Rev A", min_length=1, max_length=32)
    status: DeviceStatus = DeviceStatus.CONCEPT

class DeviceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    device_class: DeviceClass | None = None
    current_revision: str | None = Field(default=None, min_length=1, max_length=32)
    status: DeviceStatus | None = None

class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True) # Esta linea es para que haya comunicacion buena con SQL y se pueda leer
    id: int
    part_number: str
    name: str
    device_class: DeviceClass
    current_revision: str
    status: DeviceStatus
    created_at: datetime
    updated_at: datetime

