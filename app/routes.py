from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from . import models, schemas, database, websocket, config

router = APIRouter()

def get_critical_parameters(db: Session) -> models.CriticalParameters:
    params = db.query(models.CriticalParameters).first()
    if not params:
        params = models.CriticalParameters()
        db.add(params)
        db.commit()
        db.refresh(params)
    return params

@router.get("/api/parameters", response_model=schemas.CriticalParametersResponse)
def read_parameters(db: Session = Depends(database.get_db)):
    params = get_critical_parameters(db)
    return schemas.CriticalParametersResponse(
        id=params.id,
        storage_1=schemas.StorageParameters(
            max_temperature=params.storage_1_max_temperature,
            max_humidity=params.storage_1_max_humidity,
            max_mq2=params.storage_1_max_mq2,
            max_mq3=params.storage_1_max_mq3,
            max_mq135=params.storage_1_max_mq135
        ),
        storage_2=schemas.StorageParameters(
            max_temperature=params.storage_2_max_temperature,
            max_humidity=params.storage_2_max_humidity,
            max_mq2=params.storage_2_max_mq2,
            max_mq3=params.storage_2_max_mq3,
            max_mq135=params.storage_2_max_mq135
        )
    )

@router.post("/api/parameters", response_model=schemas.CriticalParametersResponse)
def update_parameters(updates: schemas.CriticalParametersUpdate, db: Session = Depends(database.get_db)):
    params = get_critical_parameters(db)
    
    # Update storage 1
    params.storage_1_max_temperature = updates.storage_1.max_temperature
    params.storage_1_max_humidity = updates.storage_1.max_humidity
    params.storage_1_max_mq2 = updates.storage_1.max_mq2
    params.storage_1_max_mq3 = updates.storage_1.max_mq3
    params.storage_1_max_mq135 = updates.storage_1.max_mq135
    
    # Update storage 2
    params.storage_2_max_temperature = updates.storage_2.max_temperature
    params.storage_2_max_humidity = updates.storage_2.max_humidity
    params.storage_2_max_mq2 = updates.storage_2.max_mq2
    params.storage_2_max_mq3 = updates.storage_2.max_mq3
    params.storage_2_max_mq135 = updates.storage_2.max_mq135
    
    db.commit()
    db.refresh(params)
    return read_parameters(db)

@router.post("/api/telemetry", response_model=schemas.TelemetryResponse)
async def create_telemetry(telemetry: schemas.TelemetryCreate, db: Session = Depends(database.get_db)):
    db_item = models.Telemetry(
        timestamp=telemetry.timestamp,
        storage_1_temperature=telemetry.storage_1.temperature,
        storage_1_humidity=telemetry.storage_1.humidity,
        storage_1_mq2=telemetry.storage_1.mq2,
        storage_1_mq3=telemetry.storage_1.mq3,
        storage_1_mq135=telemetry.storage_1.mq135,
        storage_2_temperature=telemetry.storage_2.temperature,
        storage_2_humidity=telemetry.storage_2.humidity,
        storage_2_mq2=telemetry.storage_2.mq2,
        storage_2_mq3=telemetry.storage_2.mq3,
        storage_2_mq135=telemetry.storage_2.mq135,
        door_open=telemetry.carrier.door_open,
        latitude=telemetry.location.latitude,
        longitude=telemetry.location.longitude,
        gps_accuracy=telemetry.location.accuracy
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    response_data = _orm_to_pydantic(db_item)
    
    # Broadcast to websocket clients
    await websocket.manager.broadcast(response_data.model_dump())
    
    return response_data

@router.get("/api/telemetry/latest", response_model=schemas.TelemetryResponse)
def get_latest_telemetry(db: Session = Depends(database.get_db)):
    db_item = db.query(models.Telemetry).order_by(models.Telemetry.timestamp.desc()).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="No telemetry data found")
    
    return _orm_to_pydantic(db_item)

@router.get("/api/telemetry/history", response_model=list[schemas.TelemetryResponse])
def get_telemetry_history(limit: int = Query(10, ge=1, le=100), db: Session = Depends(database.get_db)):
    db_items = db.query(models.Telemetry).order_by(models.Telemetry.timestamp.desc()).limit(limit).all()
    return [_orm_to_pydantic(item) for item in db_items]

@router.get("/api/location")
def get_latest_location(db: Session = Depends(database.get_db)):
    db_item = db.query(models.Telemetry).order_by(models.Telemetry.timestamp.desc()).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="No location data found")
    
    return {
        "latitude": db_item.latitude,
        "longitude": db_item.longitude,
        "accuracy": db_item.gps_accuracy,
        "timestamp": db_item.timestamp
    }

@router.get("/api/status", response_model=schemas.StatusResponse)
def get_status(db: Session = Depends(database.get_db)):
    db_item = db.query(models.Telemetry).order_by(models.Telemetry.timestamp.desc()).first()
    
    if not db_item:
        return schemas.StatusResponse(
            status="offline",
            alerts=["No data received yet"],
            last_telemetry_timestamp=None,
            latest_gps_timestamp=None,
            is_online=False
        )
    
    now = datetime.now(timezone.utc)
    # Ensure timezone info is present for comparison
    item_time = db_item.timestamp
    if item_time.tzinfo is None:
        item_time = item_time.replace(tzinfo=timezone.utc)
        
    delta_seconds = (now - item_time).total_seconds()
    is_online = delta_seconds < config.settings.STALE_DATA_SECONDS
    
    alerts = []
    status = "ok"
    
    if not is_online:
        alerts.append("Data is stale/offline. No recent telemetry.")
        status = "error"
    else:
        if db_item.door_open:
            alerts.append("Carrier door is open")
            status = "warning"
            
        params = get_critical_parameters(db)
            
        if db_item.storage_1_temperature > params.storage_1_max_temperature:
            alerts.append(f"Storage 1 temperature is high: {db_item.storage_1_temperature}°C")
            status = "warning"
            
        if db_item.storage_2_temperature > params.storage_2_max_temperature:
            alerts.append(f"Storage 2 temperature is high: {db_item.storage_2_temperature}°C")
            status = "warning"
            
        if db_item.storage_1_humidity > params.storage_1_max_humidity:
            alerts.append(f"Storage 1 humidity is high: {db_item.storage_1_humidity}%")
            status = "warning"
            
        if db_item.storage_2_humidity > params.storage_2_max_humidity:
            alerts.append(f"Storage 2 humidity is high: {db_item.storage_2_humidity}%")
            status = "warning"
            
        if db_item.storage_1_mq2 > params.storage_1_max_mq2:
            alerts.append(f"Storage 1 MQ2 gas level is high: {db_item.storage_1_mq2}")
            status = "warning"
            
        if db_item.storage_2_mq2 > params.storage_2_max_mq2:
            alerts.append(f"Storage 2 MQ2 gas level is high: {db_item.storage_2_mq2}")
            status = "warning"
            
        if db_item.storage_1_mq3 > params.storage_1_max_mq3:
            alerts.append(f"Storage 1 MQ3 gas level is high: {db_item.storage_1_mq3}")
            status = "warning"
            
        if db_item.storage_2_mq3 > params.storage_2_max_mq3:
            alerts.append(f"Storage 2 MQ3 gas level is high: {db_item.storage_2_mq3}")
            status = "warning"
            
        if db_item.storage_1_mq135 > params.storage_1_max_mq135:
            alerts.append(f"Storage 1 MQ135 gas level is high: {db_item.storage_1_mq135}")
            status = "warning"
            
        if db_item.storage_2_mq135 > params.storage_2_max_mq135:
            alerts.append(f"Storage 2 MQ135 gas level is high: {db_item.storage_2_mq135}")
            status = "warning"

    return schemas.StatusResponse(
        status=status,
        alerts=alerts,
        last_telemetry_timestamp=db_item.timestamp,
        latest_gps_timestamp=db_item.timestamp,
        is_online=is_online
    )

@router.get("/health")
def health_check():
    return {"status": "ok"}


def _orm_to_pydantic(db_item: models.Telemetry) -> schemas.TelemetryResponse:
    return schemas.TelemetryResponse(
        id=db_item.id,
        timestamp=db_item.timestamp,
        storage_1=schemas.StorageData(
            temperature=db_item.storage_1_temperature,
            humidity=db_item.storage_1_humidity,
            mq2=db_item.storage_1_mq2,
            mq3=db_item.storage_1_mq3,
            mq135=db_item.storage_1_mq135
        ),
        storage_2=schemas.StorageData(
            temperature=db_item.storage_2_temperature,
            humidity=db_item.storage_2_humidity,
            mq2=db_item.storage_2_mq2,
            mq3=db_item.storage_2_mq3,
            mq135=db_item.storage_2_mq135
        ),
        carrier=schemas.CarrierData(door_open=db_item.door_open),
        location=schemas.LocationData(
            latitude=db_item.latitude,
            longitude=db_item.longitude,
            accuracy=db_item.gps_accuracy
        )
    )
