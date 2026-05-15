"""
Agent 7: RESPONSE AGENT
Pre-positions emergency resources and simulates dispatch
"""
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Mock emergency facility data
EMERGENCY_FACILITIES = {
    "delhi": [
        {"name": "AIIMS Trauma Center", "lat": 28.5672, "lon": 77.2100, "type": "hospital", "trauma_level": 1, "capacity": 50},
        {"name": "Safdarjung Hospital", "lat": 28.5708, "lon": 77.1761, "type": "hospital", "trauma_level": 1, "capacity": 80},
        {"name": "RML Hospital", "lat": 28.6359, "lon": 77.1989, "type": "hospital", "trauma_level": 2, "capacity": 40},
        {"name": "Delhi Fire Station - Connaught Place", "lat": 28.6328, "lon": 77.2197, "type": "fire", "capacity": 5},
        {"name": "Police Station - Tuglaq Road", "lat": 28.6000, "lon": 77.2100, "type": "police", "capacity": 20},
    ],
    "bangalore": [
        {"name": "Manipal Hospital", "lat": 12.9385, "lon": 77.6192, "type": "hospital", "trauma_level": 1, "capacity": 60},
        {"name": "Fortis Hospital", "lat": 12.9244, "lon": 77.6011, "type": "hospital", "trauma_level": 1, "capacity": 45},
        {"name": "Apollo Hospital", "lat": 12.9036, "lon": 77.5990, "type": "hospital", "trauma_level": 1, "capacity": 55},
        {"name": "St. John's Hospital", "lat": 12.9334, "lon": 77.6144, "type": "hospital", "trauma_level": 2, "capacity": 70},
        {"name": "Bangalore Fire Station", "lat": 12.9716, "lon": 77.5946, "type": "fire", "capacity": 8},
    ],
    "chennai": [
        {"name": "Apollo Hospital Greams Road", "lat": 13.0067, "lon": 80.2575, "type": "hospital", "trauma_level": 1, "capacity": 65},
        {"name": "Stanley Hospital", "lat": 13.1067, "lon": 80.2842, "type": "hospital", "trauma_level": 2, "capacity": 50},
        {"name": "KM Hospital Kochi", "lat": 9.9816, "lon": 76.2995, "type": "hospital", "trauma_level": 1, "capacity": 40},
        {"name": "Chennai Corporation Fire", "lat": 13.0827, "lon": 80.2707, "type": "fire", "capacity": 10},
    ],
    "mumbai": [
        {"name": "KEM Hospital", "lat": 19.0018, "lon": 72.8436, "type": "hospital", "trauma_level": 1, "capacity": 75},
        {"name": "Nair Hospital", "lat": 18.9633, "lon": 72.8325, "type": "hospital", "trauma_level": 1, "capacity": 60},
        {"name": "Lilavati Hospital", "lat": 19.0500, "lon": 72.8300, "type": "hospital", "trauma_level": 1, "capacity": 55},
        {"name": "Mumbai Fire Brigade", "lat": 19.0760, "lon": 72.8777, "type": "fire", "capacity": 12},
    ]
}

# Mock ambulance locations
AMBULANCE_LOCATIONS = {
    "delhi": [
        {"id": "A001", "lat": 28.5700, "lon": 77.2000, "status": "available", "eta_min": 0},
        {"id": "A002", "lat": 28.6100, "lon": 77.2200, "status": "available", "eta_min": 0},
        {"id": "A003", "lat": 28.5500, "lon": 77.1800, "status": "on_call", "eta_min": 15},
        {"id": "A004", "lat": 28.6300, "lon": 77.2400, "status": "available", "eta_min": 0},
    ],
    "bangalore": [
        {"id": "B001", "lat": 12.9500, "lon": 77.6100, "status": "available", "eta_min": 0},
        {"id": "B002", "lat": 12.9200, "lon": 77.6000, "status": "available", "eta_min": 0},
        {"id": "B003", "lat": 12.9800, "lon": 77.6300, "status": "available", "eta_min": 0},
    ],
    "chennai": [
        {"id": "C001", "lat": 13.0900, "lon": 80.2600, "status": "available", "eta_min": 0},
        {"id": "C002", "lat": 13.0700, "lon": 80.2800, "status": "available", "eta_min": 0},
    ]
}

class ResponseAgent:
    """Response Agent - Emergency Resource Pre-positioning"""
    
    def __init__(self):
        logger.info("Response Agent initialized")
    
    def predict_hotspots(self, 
                        accident_data: List[Dict] = None,
                        day_of_week: int = None) -> List[Dict]:
        """
        Predict today's accident hotspots based on historical data
        """
        if day_of_week is None:
            day_of_week = datetime.now().weekday()
        
        is_weekend = day_of_week >= 5
        
        logger.info(f"Response Agent: Predicting hotspots - weekend={is_weekend}")
        
        # Base hotspots from accident history
        hotspots = [
            {
                "location": "NH-48 Delhi-Jaipur",
                "lat": 28.4000,
                "lon": 76.9000,
                "road_type": "NH",
                "base_probability": 0.65,
                "accidents_5yr": 45
            },
            {
                "location": "MG Road Bangalore",
                "lat": 12.9733,
                "lon": 77.6097,
                "road_type": "primary",
                "base_probability": 0.55,
                "accidents_5yr": 32
            },
            {
                "location": "Anna Salai Chennai",
                "lat": 13.0827,
                "lon": 80.2707,
                "road_type": "primary",
                "base_probability": 0.70,
                "accidents_5yr": 38
            },
            {
                "location": "Western Express Highway",
                "lat": 19.2000,
                "lon": 72.8500,
                "road_type": "trunk",
                "base_probability": 0.60,
                "accidents_5yr": 40
            },
            {
                "location": "Hebbal Flyover",
                "lat": 13.0350,
                "lon": 77.6000,
                "road_type": "primary",
                "base_probability": 0.50,
                "accidents_5yr": 22
            },
            {
                "location": "Silk Board Junction",
                "lat": 12.9176,
                "lon": 77.6233,
                "road_type": "primary",
                "base_probability": 0.45,
                "accidents_5yr": 35
            }
        ]
        
        # Adjust probabilities based on weekend and other factors
        for hotspot in hotspots:
            probability = hotspot["base_probability"]
            
            # Weekend + NH = higher risk
            if is_weekend and hotspot["road_type"] == "NH":
                probability += 0.15
            
            # Time of day adjustment
            hour = datetime.now().hour
            if 18 <= hour < 22:  # Evening peak
                probability += 0.10
            elif 22 <= hour or hour < 6:  # Night
                probability += 0.20
            
            # Weather adjustment
            # (Would integrate with weather API in real implementation)
            
            hotspot["probability"] = min(0.95, probability)
            
            # Add emergency resources
            hotspot["nearest_ambulance"] = self._find_nearest_ambulance(
                hotspot["lat"], hotspot["lon"]
            )
            hotspot["nearest_hospital"] = self._find_nearest_hospital(
                hotspot["lat"], hotspot["lon"]
            )
            hotspot["citizen_responders"] = self._estimate_responders(
                hotspot["lat"], hotspot["lon"]
            )
        
        # Sort by probability
        hotspots.sort(key=lambda x: x["probability"], reverse=True)
        
        logger.info(f"Response Agent: {len(hotspots)} hotspots identified")
        
        return hotspots
    
    def simulate_dispatch(self, 
                         accident_lat: float, 
                         accident_lon: float,
                         severity: str = "moderate") -> Dict[str, Any]:
        """
        Simulate emergency dispatch to accident location
        """
        logger.info(f"Response Agent: Simulating dispatch to ({accident_lat}, {accident_lon})")
        
        # Find nearest ambulance
        nearest_ambulance = self._find_nearest_ambulance(accident_lat, accident_lon)
        
        # Find nearest hospital
        nearest_hospital = self._find_nearest_hospital(accident_lat, accident_lon)
        
        # Calculate ETA
        ambulance_eta = nearest_ambulance.get("eta_min", 10) if nearest_ambulance else 15
        
        # Generate dispatch plan
        dispatch_plan = {
            "accident_location": {"lat": accident_lat, "lon": accident_lon},
            "severity": severity,
            "dispatch_time": datetime.now().isoformat(),
            "ambulance": nearest_ambulance,
            "hospital": nearest_hospital,
            "ambulance_eta_min": ambulance_eta,
            "first_aid_instructions": self._get_first_aid_instructions(),
            "green_corridor_recommended": ambulance_eta > 10,
            "police_notified": True,
            "traffic_cleared": False
        }
        
        return dispatch_plan
    
    def _find_nearest_ambulance(self, lat: float, lon: float) -> Optional[Dict]:
        """Find nearest available ambulance"""
        city = self._determine_city(lat, lon)
        ambulances = AMBULANCE_LOCATIONS.get(city, [])
        
        if not ambulances:
            # Default fallback
            return {
                "id": "DEFAULT-001",
                "lat": lat + 0.01,
                "lon": lon + 0.01,
                "status": "available",
                "eta_min": 12,
                "distance_km": 3.5
            }
        
        # Find nearest available
        nearest = None
        min_distance = float('inf')
        
        for amb in ambulances:
            if amb["status"] == "available":
                dist = self._haversine_distance(lat, lon, amb["lat"], amb["lon"])
                if dist < min_distance:
                    min_distance = dist
                    nearest = amb
                    nearest["distance_km"] = round(dist, 2)
                    nearest["eta_min"] = int(dist * 3)  # ~20 km/h average in traffic
        
        if nearest:
            return nearest
        
        # Return first ambulance even if busy
        amb = ambulances[0]
        dist = self._haversine_distance(lat, lon, amb["lat"], amb["lon"])
        amb["distance_km"] = round(dist, 2)
        amb["eta_min"] = int(dist * 3) + 10  # Add delay for busy ambulance
        return amb
    
    def _find_nearest_hospital(self, lat: float, lon: float) -> Optional[Dict]:
        """Find nearest hospital with trauma center"""
        city = self._determine_city(lat, lon)
        facilities = EMERGENCY_FACILITIES.get(city, [])
        
        if not facilities:
            return {
                "name": "Nearest Trauma Center",
                "lat": lat + 0.02,
                "lon": lon + 0.02,
                "type": "hospital",
                "trauma_level": 1,
                "distance_km": 5.0,
                "eta_min": 15
            }
        
        # Find nearest hospital
        hospitals = [f for f in facilities if f["type"] == "hospital"]
        
        if not hospitals:
            hospitals = facilities
        
        nearest = None
        min_distance = float('inf')
        
        for hospital in hospitals:
            dist = self._haversine_distance(lat, lon, hospital["lat"], hospital["lon"])
            if dist < min_distance:
                min_distance = dist
                nearest = hospital.copy()
                nearest["distance_km"] = round(dist, 2)
                nearest["eta_min"] = int(dist * 4)  # ~15 km/h with patient
        
        return nearest
    
    def _estimate_responders(self, lat: float, lon: float) -> int:
        """Estimate citizen responders in area"""
        # Mock estimation based on urban density
        city = self._determine_city(lat, lon)
        base_responders = {
            "delhi": 25,
            "bangalore": 20,
            "chennai": 18,
            "mumbai": 22,
            "kochi": 12
        }
        return base_responders.get(city, 15)
    
    def _determine_city(self, lat: float, lon: float) -> str:
        """Determine city from coordinates"""
        # Simple bounding box check
        if 28.4 <= lat <= 28.8 and 76.8 <= lon <= 77.4:
            return "delhi"
        elif 12.8 <= lat <= 13.2 and 77.4 <= lon <= 77.8:
            return "bangalore"
        elif 12.9 <= lat <= 13.3 and 80.1 <= lon <= 80.4:
            return "chennai"
        elif 18.8 <= lat <= 19.3 and 72.7 <= lon <= 73.0:
            return "mumbai"
        elif 9.9 <= lat <= 10.2 and 76.2 <= lon <= 76.5:
            return "kochi"
        return "delhi"  # Default
    
    def _haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance in km between two points"""
        from math import radians, sin, cos, sqrt, atan2
        
        R = 6371
        
        lat1_rad = radians(lat1)
        lat2_rad = radians(lat2)
        delta_lat = radians(lat2 - lat1)
        delta_lon = radians(lon2 - lon1)
        
        a = sin(delta_lat / 2) ** 2 + cos(lat1_rad) * cos(lat2_rad) * sin(delta_lon / 2) ** 2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))
        
        return R * c
    
    def _get_first_aid_instructions(self) -> List[str]:
        """Get first aid instructions for accident victims"""
        return [
            "1. Ensure scene safety before approaching",
            "2. Check victim responsiveness - tap shoulders, shout",
            "3. Call emergency services: 108 (Ambulance), 100 (Police)",
            "4. Do NOT move victim unless immediate danger (fire/oncoming traffic)",
            "5. Check breathing - clear airway if obstructed",
            "6. Control bleeding with direct pressure using clean cloth",
            "7. Keep victim warm with blanket/jacket",
            "8. Monitor pulse and breathing until help arrives",
            "9. If unconscious but breathing, place in recovery position",
            "10. Stay calm and reassure the victim"
        ]
    
    def get_all_facilities(self, city: str = None) -> Dict[str, List[Dict]]:
        """Get all emergency facilities"""
        if city:
            return {city: EMERGENCY_FACILITIES.get(city, [])}
        return EMERGENCY_FACILITIES
