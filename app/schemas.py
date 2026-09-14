from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class StorageData(BaseModel):
    temperature: float
    humidity: float
    mq2: float
    mq3: float
    mq135: float

class CarrierData(BaseModel):
    door_open: bool

class LocationData(BaseModel):
    latitude: float
    longitude: float
    accuracy: float

class TelemetryCreate(BaseModel):
    timestamp: datetime
    storage_1: StorageData
    storage_2: StorageData
    carrier: CarrierData
    location: LocationData

class TelemetryResponse(TelemetryCreate):
    id: int

    class Config:
        from_attributes = True

class StatusResponse(BaseModel):
    status: str
    alerts: List[str]
    last_telemetry_timestamp: Optional[datetime]
    latest_gps_timestamp: Optional[datetime]
    is_online: bool

class StorageParameters(BaseModel):
    max_temperature: float = 8.0
    max_humidity: float = 80.0
    max_mq2: float = 200.0
    max_mq3: float = 200.0
    max_mq135: float = 300.0

class CriticalParametersBase(BaseModel):
    storage_1: StorageParameters = StorageParameters()
    storage_2: StorageParameters = StorageParameters()

class CriticalParametersUpdate(CriticalParametersBase):
    pass

class CriticalParametersResponse(CriticalParametersBase):
    id: int

    class Config:
        from_attributes = True
