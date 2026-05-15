"""
Seed data script for Suraksha OS
Populates database with mock accident history, road segments, and hazard reports
"""
from datetime import datetime, timedelta
from database import init_db, SessionLocal, AccidentHistory, RoadSegment, HazardReport

def seed_accident_history():
    """Seed accident history table with 10 records"""
    accidents = [
        {
            "latitude": 28.4, "longitude": 76.9,
            "road_type": "NH",
            "severity": 5,
            "cause": "overspeed",
            "weather": "rain",
            "time_of_day": "night",
            "date": datetime(2023, 8, 15, 22, 30)
        },
        {
            "latitude": 12.97, "longitude": 77.6,
            "road_type": "primary",
            "severity": 4,
            "cause": "pothole",
            "weather": "clear",
            "time_of_day": "evening",
            "date": datetime(2023, 7, 20, 18, 45)
        },
        {
            "latitude": 12.8, "longitude": 80.2,
            "road_type": "primary",
            "severity": 3,
            "cause": "triple_riding",
            "weather": "clear",
            "time_of_day": "morning",
            "date": datetime(2023, 9, 5, 8, 15)
        },
        {
            "latitude": 13.08, "longitude": 80.27,
            "road_type": "primary",
            "severity": 5,
            "cause": "overspeed",
            "weather": "rain",
            "time_of_day": "night",
            "date": datetime(2023, 6, 12, 23, 10)
        },
        {
            "latitude": 19.2, "longitude": 72.8,
            "road_type": "trunk",
            "severity": 4,
            "cause": "drunk",
            "weather": "clear",
            "time_of_day": "late_night",
            "date": datetime(2023, 10, 1, 2, 30)
        },
        {
            "latitude": 13.05, "longitude": 77.6,
            "road_type": "primary",
            "severity": 3,
            "cause": "distraction",
            "weather": "fog",
            "time_of_day": "morning",
            "date": datetime(2023, 11, 15, 7, 45)
        },
        {
            "latitude": 12.92, "longitude": 77.62,
            "road_type": "primary",
            "severity": 4,
            "cause": "triple_riding",
            "weather": "rain",
            "time_of_day": "evening",
            "date": datetime(2023, 8, 25, 19, 20)
        },
        {
            "latitude": 28.58, "longitude": 77.3,
            "road_type": "trunk",
            "severity": 3,
            "cause": "overspeed",
            "weather": "clear",
            "time_of_day": "afternoon",
            "date": datetime(2023, 7, 8, 14, 30)
        },
        {
            "latitude": 10.0, "longitude": 76.3,
            "road_type": "secondary",
            "severity": 4,
            "cause": "pothole",
            "weather": "heavy_rain",
            "time_of_day": "night",
            "date": datetime(2023, 9, 18, 21, 15)
        },
        {
            "latitude": 28.7, "longitude": 77.1,
            "road_type": "residential",
            "severity": 2,
            "cause": "compliance",
            "weather": "clear",
            "time_of_day": "morning",
            "date": datetime(2023, 10, 10, 9, 0)
        },
    ]
    
    return accidents

def seed_road_segments():
    """Seed road segments table with 5 records"""
    segments = [
        {
            "osm_id": "osm_123",
            "road_name": "NH-48 Delhi-Jaipur",
            "road_class": "trunk",
            "accident_count_5yr": 45,
            "fatal_count_5yr": 12,
            "pothole_risk_score": 0.7,
            "speed_limit_default": 80
        },
        {
            "osm_id": "osm_456",
            "road_name": "MG Road Bangalore",
            "road_class": "primary",
            "accident_count_5yr": 32,
            "fatal_count_5yr": 8,
            "pothole_risk_score": 0.5,
            "speed_limit_default": 60
        },
        {
            "osm_id": "osm_789",
            "road_name": "OMR Chennai",
            "road_class": "primary",
            "accident_count_5yr": 28,
            "fatal_count_5yr": 6,
            "pothole_risk_score": 0.4,
            "speed_limit_default": 60
        },
        {
            "osm_id": "osm_101",
            "road_name": "Anna Salai Chennai",
            "road_class": "primary",
            "accident_count_5yr": 38,
            "fatal_count_5yr": 15,
            "pothole_risk_score": 0.8,
            "speed_limit_default": 50
        },
        {
            "osm_id": "osm_112",
            "road_name": "Hebbal Flyover",
            "road_class": "primary",
            "accident_count_5yr": 22,
            "fatal_count_5yr": 5,
            "pothole_risk_score": 0.3,
            "speed_limit_default": 50
        }
    ]
    
    return segments

def seed_hazard_reports():
    """Seed hazard reports table with 3 pre-populated records for demo"""
    now = datetime(2024, 1, 15, 10, 0, 0)
    hazards = [
        {
            "description": "Big pothole on MG Road near Trinity Circle",
            "latitude": 12.97,
            "longitude": 77.6,
            "status": "validated",
            "reported_at": now,
            "expires_at": now + timedelta(hours=2),
            "validation_count": 3,
            "hazard_type": "pothole"
        },
        {
            "description": "Oil spill on NH-48 after Manesar",
            "latitude": 28.35,
            "longitude": 76.85,
            "status": "validated",
            "reported_at": now - timedelta(minutes=30),
            "expires_at": now + timedelta(hours=1, minutes=30),
            "validation_count": 2,
            "hazard_type": "oil_spill"
        },
        {
            "description": "Fallen tree blocking OMR",
            "latitude": 12.82,
            "longitude": 80.22,
            "status": "pending",
            "reported_at": now - timedelta(minutes=60),
            "expires_at": now + timedelta(hours=1),
            "validation_count": 1,
            "hazard_type": "fallen_tree"
        }
    ]
    
    return hazards

def main():
    """Main seeding function"""
    print("🚦 Suraksha OS - Database Seeding")
    print("=" * 50)
    
    # Initialize database
    init_db()
    print("✓ Database initialized")
    
    # Create session
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_accidents = db.query(AccidentHistory).count()
        existing_segments = db.query(RoadSegment).count()
        existing_hazards = db.query(HazardReport).count()
        
        if existing_accidents > 0:
            print(f"⚠ Accident history already has {existing_accidents} records. Skipping...")
        else:
            # Seed accident history
            accidents = seed_accident_history()
            for acc_data in accidents:
                accident = AccidentHistory(**acc_data)
                db.add(accident)
            db.commit()
            print(f"✓ Seeded {len(accidents)} accident records")
        
        if existing_segments > 0:
            print(f"⚠ Road segments already has {existing_segments} records. Skipping...")
        else:
            # Seed road segments
            segments = seed_road_segments()
            for seg_data in segments:
                segment = RoadSegment(**seg_data)
                db.add(segment)
            db.commit()
            print(f"✓ Seeded {len(segments)} road segments")
        
        if existing_hazards > 0:
            print(f"⚠ Hazard reports already has {existing_hazards} records. Skipping...")
        else:
            # Seed hazard reports
            hazards = seed_hazard_reports()
            for haz_data in hazards:
                hazard = HazardReport(**haz_data)
                db.add(hazard)
            db.commit()
            print(f"✓ Seeded {len(hazards)} hazard reports")
        
        print("=" * 50)
        print("✅ Seeding complete!")
        
    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()
