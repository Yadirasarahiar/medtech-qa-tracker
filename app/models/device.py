from datetime import datetime
import enum

from sqlalchemy import DateTime, Enum, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base

# Tenemois que definir cuales nos los tipos de devices que cepta la base de datos, su clafsificacion
# La palbra enum es  = valores permitidos, en este caso se definen y se aceptan cuando se necesiten 

class DeviceClass(str, enum.Enum):
    CLASS_I = "Class I"
    CLASS_II = "Class II"
    CLASS_III = "Class III"

class DeviceStatus(str, enum.Enum):
    CONCEPT = "Concept"
    ACTIVE = "Active"
    OBSOLETE = "Obsolete"

class MedicalDevice(Base):  #nombre real de la tabal de la base de datos y cada atributo = 1 columna
    __tablename__ = "medical_devices"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    part_number: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    device_class: Mapped[DeviceClass] = mapped_column(
        Enum(
            DeviceClass,
            native_enum=False,
            values_callable=lambda obj:[e.value for e in obj],
            length =32,
        ),
        nullable=False,
    )

    current_revision: Mapped[str] = mapped_column(String(32), nullable = False, default = "Rev A")
    status: Mapped[DeviceStatus] = mapped_column(
        Enum(
            DeviceStatus,
            native_enum=False,
            values_callable=lambda obj: [e.value for e in obj],
            length=32,
        ),
        nullable=False,
        default=DeviceStatus.CONCEPT,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
    

