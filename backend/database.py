from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

DATABASE_URL = "sqlite:///./suraksha.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class AccidentHistory(Base):
    __tablename__ = "accident_history"
    
    id = Column(Integer, primary_key=True, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    road_type = Column(String, nullable=False)  # NH, SH, primary, secondary, tertiary, residential
    severity = Column(Integer, nullable=False)  # 1-5, 5=most severe
    date = Column(DateTime, default=datetime.utcnow)
    cause = Column(String, nullable=False)  # overspeed, pothole, drunk, distraction, triple_riding, compliance, other
    weather = Column(String, nullable=False)  # clear, rain, heavy_rain, fog
    time_of_day = Column(String, nullable=False)  # morning, afternoon, evening, night, late_night

class HazardReport(Base):
    __tablename__ = "hazard_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    description = Column(Text, nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    status = Column(String, default="pending")  # pending, validated, fixed, expired
    reported_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)  # 2 hours from reported_at
    validation_count = Column(Integer, default=1)
    hazard_type = Column(String, nullable=True)  # pothole, accident, traffic_jam, fallen_tree, oil_spill, stray_animal, water_logging

class RoadSegment(Base):
    __tablename__ = "road_segments"
    
    id = Column(Integer, primary_key=True, index=True)
    osm_id = Column(String, unique=True, index=True)
    road_name = Column(String, nullable=False)
    road_class = Column(String, nullable=False)  # motorway, trunk, primary, secondary, tertiary, residential
    accident_count_5yr = Column(Integer, default=0)
    fatal_count_5yr = Column(Integer, default=0)
    pothole_risk_score = Column(Float, default=0.0)
    speed_limit_default = Column(Integer, default=60)

class UserTrip(Base):
    __tablename__ = "user_trips"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, nullable=False)
    start_lat = Column(Float, nullable=False)
    start_lon = Column(Float, nullable=False)
    end_lat = Column(Float, nullable=False)
    end_lon = Column(Float, nullable=False)
    planned_speed_avg = Column(Float, nullable=True)
    actual_speed_avg = Column(Float, nullable=True)
    risk_score = Column(Float, nullable=True)
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    Base.metadata.create_all(bind=engine)
