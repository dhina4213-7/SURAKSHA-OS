"""
Suraksha OS - Main FastAPI Application
Multi-Agent AI Road Safety System - Zero Hardware, Pure Software
"""
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import init_db, get_db, SessionLocal
from database import AccidentHistory, HazardReport, RoadSegment, UserTrip
from api import get_weather
from agents import (
    OrchestratorAgent,
    PredictCognitionAgent,
    CrowdAgent,
    ResponseAgent
)

# City coordinates for geocoding (no external API needed for demo)
CITY_COORDS = {
    "delhi": (28.6, 77.2),
    "new delhi": (28.6, 77.2),
    "jaipur": (26.9, 75.8),
    "bangalore": (12.97, 77.6),
    "bengaluru": (12.97, 77.6),
    "chennai": (13.08, 80.27),
    "madras": (13.08, 80.27),
    "mumbai": (19.07, 72.87),
    "bombay": (19.07, 72.87),
    "hyderabad": (17.38, 78.48),
    "kochi": (10.0, 76.3),
    "cochin": (10.0, 76.3),
    "kolkata": (22.57, 88.36),
    "calcutta": (22.57, 88.36),
    "pune": (18.52, 73.85),
    "noida": (28.58, 77.32),
    "gurgaon": (28.45, 77.1),
    "gurugram": (28.45, 77.1),
    "ahmedabad": (23.02, 72.57),
    "lucknow": (26.85, 80.95),
    "chandigarh": (30.73, 76.78)
}

def geocode_location(location: str) -> Optional[tuple]:
    """Geocode location using city dictionary"""
    location_lower = location.lower().strip()
    return CITY_COORDS.get(location_lower)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Suraksha OS",
    description="Multi-Agent AI Road Safety System - Zero Hardware, Pure Software",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agents
orchestrator = OrchestratorAgent()
crowd_agent = CrowdAgent()
response_agent = ResponseAgent()

# Request/Response Models
class RouteRequest(BaseModel):
    start: str = Field(..., description="Starting location (e.g., 'Delhi')")
    end: str = Field(..., description="Destination (e.g., 'Jaipur')")
    vehicle_type: str = Field(default="car", description="car, bike, or truck")
    departure_time: Optional[str] = Field(None, description="ISO format datetime")

class RouteResponse(BaseModel):
    risk_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    risk_score: float
    alerts: List[Dict[str, Any]]
    recommendations: List[str]
    segments: List[Dict[str, Any]]
    time_of_day: str
    weather: Optional[Dict[str, Any]] = None

class SelfAssessment(BaseModel):
    reaction_time_ms: float = Field(..., gt=0, description="Reaction time in milliseconds")
    sleep_hours: int = Field(default=7, ge=0, le=24)
    alcohol_consumed: bool = Field(default=False)

class CognitionResponse(BaseModel):
    reaction_time_ms: float
    risk_level: str  # NORMAL, SLIGHTLY_IMPAIRED, IMPAIRED, SEVERELY_IMPAIRED
    risk_score: float
    recommendation: str
    factors: List[str]

class RiskReport(BaseModel):
    description: str = Field(..., min_length=5)
    reporter_phone: Optional[str] = None

class HazardReportResponse(BaseModel):
    report_id: str
    hazard_type: str
    location: str
    latitude: float
    longitude: float
    validated: bool
    message: str
    nearby_drivers_warned: int

class HotspotResponse(BaseModel):
    hotspots: List[Dict[str, Any]]

class HazardListResponse(BaseModel):
    hazards: List[Dict[str, Any]]

class DispatchRequest(BaseModel):
    lat: float
    lon: float
    severity: str = "moderate"

class DispatchResponse(BaseModel):
    accident_location: Dict[str, float]
    severity: str
    ambulance_eta_min: int
    ambulance: Dict[str, Any]
    hospital: Dict[str, Any]
    first_aid_instructions: List[str]
    green_corridor_recommended: bool

# Startup event
@app.on_event("startup")
async def startup_event():
    init_db()
    logger.info("Suraksha OS API started - Database initialized")

# Health check
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "agents_loaded": 7,
        "service": "Suraksha OS",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }

# API Endpoints
@app.post("/predict/route", response_model=RouteResponse)
def predict_route(request: RouteRequest, db: Session = Depends(get_db)):
    """
    Predict route risk using all 7 AI agents
    """
    try:
        logger.info(f"Route prediction: {request.start} -> {request.end}")
        
        # Geocode locations
        start_coords = geocode_location(request.start)
        end_coords = geocode_location(request.end)
        
        if not start_coords or not end_coords:
            raise HTTPException(status_code=400, detail="Could not geocode locations")
        
        start_loc = {"lat": start_coords[0], "lon": start_coords[1]}
        end_loc = {"lat": end_coords[0], "lon": end_coords[1]}
        
        # Get weather for start location
        weather = get_weather(start_loc["lat"], start_loc["lon"])
        
        # Run orchestrator
        result = orchestrator.analyze_route(
            start_location=start_loc,
            end_location=end_loc,
            vehicle_type=request.vehicle_type,
            departure_time=request.departure_time,
            weather=weather
        )
        
        # Add weather info to response
        result["weather"] = weather
        
        # Log agent decisions
        logger.info(f"Route risk: {result['risk_level']} ({result['risk_score']})")
        logger.info(f"Active agents: {result['active_agents']}")
        logger.info(f"Alerts: {len(result['alerts'])}")
        
        return RouteResponse(**result)
    
    except Exception as e:
        logger.error(f"Route prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/assess/cognition", response_model=CognitionResponse)
def assess_cognition(request: SelfAssessment):
    """
    Assess driver cognitive impairment using reaction time test
    """
    try:
        agent = PredictCognitionAgent()
        result = agent.quick_assessment(request.reaction_time_ms)
        
        # Override with request data if provided
        if request.sleep_hours != 7 or request.alcohol_consumed:
            full_result = agent.assess_risk(
                reaction_time_ms=request.reaction_time_ms,
                sleep_hours=request.sleep_hours,
                alcohol_consumed=request.alcohol_consumed
            )
            result = full_result
        
        return CognitionResponse(
            reaction_time_ms=result["reaction_time_ms"],
            risk_level=result["risk_level"],
            risk_score=result["risk_score"],
            recommendation=result["recommendation"],
            factors=result["factors"]
        )
    
    except Exception as e:
        logger.error(f"Cognition assessment error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/report/hazard", response_model=HazardReportResponse)
def report_hazard(request: RiskReport, db: Session = Depends(get_db)):
    """
    Submit and process a crowdsourced hazard report
    """
    try:
        result = crowd_agent.process_report(
            description=request.description,
            reporter_phone=request.reporter_phone
        )
        
        # Store in database
        db_report = HazardReport(
            description=request.description,
            latitude=result["lat"],
            longitude=result["lon"],
            status=result["status"],
            hazard_type=result["hazard_type"],
            validation_count=result["validation_count"],
            reporter_phone=request.reporter_phone,
            expires_at=datetime.utcnow() + timedelta(hours=2)
        )
        db.add(db_report)
        db.commit()
        
        return HazardReportResponse(
            report_id=result["id"],
            hazard_type=result["hazard_type"],
            location=result["location_name"],
            latitude=result["lat"],
            longitude=result["lon"],
            validated=result["status"] == "validated",
            message=result["message"],
            nearby_drivers_warned=result["nearby_drivers_warned"]
        )
    
    except Exception as e:
        logger.error(f"Hazard report error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/dashboard/hotspots", response_model=HotspotResponse)
def get_hotspots(
    lat: Optional[float] = Query(None, description="Center latitude"),
    lon: Optional[float] = Query(None, description="Center longitude"),
    radius: float = Query(50, description="Radius in km")
):
    """
    Get predicted accident hotspots for today
    """
    try:
        hotspots = response_agent.predict_hotspots()
        
        # Filter by radius if center provided
        if lat is not None and lon is not None:
            from agents.response_agent import ResponseAgent
            filtered = []
            for h in hotspots:
                dist = ResponseAgent()._haversine_distance(lat, lon, h["lat"], h["lon"])
                if dist <= radius:
                    filtered.append(h)
            hotspots = filtered
        
        return HotspotResponse(hotspots=hotspots)
    
    except Exception as e:
        logger.error(f"Hotspots error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/dashboard/hazards", response_model=HazardListResponse)
def get_hazards(
    status: Optional[str] = Query(None, description="Filter by status: pending, validated, fixed, expired"),
    db: Session = Depends(get_db)
):
    """
    Get current hazard reports from database
    """
    try:
        # Get from database
        query = db.query(HazardReport)
        if status:
            query = query.filter(HazardReport.status == status)
        db_hazards = query.all()
        
        hazards = []
        for h in db_hazards:
            hazard_dict = {
                "id": f"DB-{h.id}",
                "description": h.description,
                "latitude": h.latitude,
                "longitude": h.longitude,
                "status": h.status,
                "hazard_type": h.hazard_type or "unknown",
                "validation_count": h.validation_count,
                "reported_at": h.reported_at.isoformat() if h.reported_at else None
            }
            hazards.append(hazard_dict)
        
        return HazardListResponse(hazards=hazards)
    
    except Exception as e:
        logger.error(f"Hazards error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/dispatch/simulate", response_model=DispatchResponse)
def simulate_dispatch(request: DispatchRequest):
    """
    Simulate emergency dispatch to accident location
    """
    try:
        result = response_agent.simulate_dispatch(
            accident_lat=request.lat,
            accident_lon=request.lon,
            severity=request.severity
        )
        
        return DispatchResponse(**result)
    
    except Exception as e:
        logger.error(f"Dispatch simulation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Additional utility endpoints
@app.get("/weather")
def get_current_weather(lat: float, lon: float):
    """Get current weather for location"""
    return get_weather(lat, lon)

@app.get("/agents/status")
def get_agents_status():
    """Get status of all AI agents"""
    return {
        "orchestrator": "active",
        "velocity": "active",
        "terrain": "active", 
        "cognition": "active",
        "compliance": "active",
        "crowd": "active",
        "response": "active",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/")
def root():
    """Root endpoint with API info"""
    return {
        "name": "Suraksha OS",
        "description": "Multi-agent AI road safety system. Zero sensors. 100% software.",
        "version": "1.0.0",
        "endpoints": [
            "/health",
            "/predict/route",
            "/assess/cognition",
            "/report/hazard",
            "/dashboard/hotspots",
            "/dashboard/hazards",
            "/dispatch/simulate"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
