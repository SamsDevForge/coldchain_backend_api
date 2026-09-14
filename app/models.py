from sqlalchemy import Column, Integer, Float, Boolean, DateTime
from datetime import datetime
from .database import Base

class Telemetry(Base):
    __tablename__ = "telemetry"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Storage 1
    storage_1_temperature = Column(Float)
    storage_1_humidity = Column(Float)
    storage_1_mq2 = Column(Float)
    storage_1_mq3 = Column(Float)
    storage_1_mq135 = Column(Float)
    
    # Storage 2
    storage_2_temperature = Column(Float)
    storage_2_humidity = Column(Float)
    storage_2_mq2 = Column(Float)
    storage_2_mq3 = Column(Float)
    storage_2_mq135 = Column(Float)
    
    # Carrier
    door_open = Column(Boolean)
    
    # Location
    latitude = Column(Float)
    longitude = Column(Float)
    gps_accuracy = Column(Float)
