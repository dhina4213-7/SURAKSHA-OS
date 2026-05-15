"""
Agent 6: CROWD AGENT
Processes crowdsourced hazard reports with NLP validation
"""
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import logging
import re

logger = logging.getLogger(__name__)

# Hazard type keywords for zero-shot classification
HAZARD_KEYWORDS = {
    "pothole": ["pothole", "hole", "crater", "bump", "uneven", "damaged road", "bad road"],
    "accident": ["accident", "crash", "collision", "wreck", "vehicle down", "fallen", "overturned"],
    "traffic_jam": ["jam", "traffic", "congestion", "blocked", "standstill", "gridlock", "slow"],
    "fallen_tree": ["tree", "fallen", "branch", "blocking", "obstacle", "log"],
    "oil_spill": ["oil", "spill", "slippery", "leak", "fluid", "diesel", "petrol"],
    "stray_animal": ["animal", "cow", "dog", "buffalo", "stray", "cattle", "dogs", "goat"],
    "water_logging": ["water", "flooding", "flooded", "logging", "stagnant", "rain water", "submerged"],
    "road_closure": ["closed", "block", "barricade", "diversion", "construction", "work"],
    "breakdown": ["breakdown", "stalled", "broken", "stopped vehicle", "tow"]
}

class MockNER:
    """Mock Named Entity Recognition for location extraction"""
    
    KNOWN_LOCATIONS = {
        "delhi": (28.6139, 77.2090),
        "jaipur": (26.9124, 75.7873),
        "bangalore": (12.9716, 77.5946),
        "bengaluru": (12.9716, 77.5946),
        "chennai": (13.0827, 80.2707),
        "madras": (13.0827, 80.2707),
        "mumbai": (19.0760, 72.8777),
        "kochi": (10.0159, 76.3419),
        "cochin": (10.0159, 76.3419),
        "pune": (18.5204, 73.8567),
        "hyderabad": (17.3850, 78.4867),
        "kolkata": (22.5726, 88.3639),
        "mg road": (12.9733, 77.6097),  # Bangalore
        "anna salai": (13.0827, 80.2707),  # Chennai
        "omr": (12.8458, 80.2265),  # Chennai
        "nh-48": (28.4000, 76.9000),
        "hebbal": (13.0350, 77.6000),  # Bangalore
        "silk board": (12.9176, 77.6233),  # Bangalore
        "dnd flyway": (28.5800, 77.3000),
        "palarivattom": (10.0059, 76.3073),
        "swargarohini": (28.7000, 77.1000),
        "western express highway": (19.2000, 72.8500),
        "aiims": (28.5672, 77.2100),
        "safdarjung": (28.5708, 77.1761),
        "manipal": (12.9385, 77.6192),
        "fortis": (12.9244, 77.6011),
        "apollo": (13.0067, 80.2575),
        "km hospital": (9.9816, 76.2995),
        "rajiv gandhi": (28.6895, 77.1822),
        "cmc vellore": (12.8388, 79.1344),
    }
    
    def extract_locations(self, text: str) -> List[Tuple[str, float, float]]:
        """Extract location entities from text"""
        text_lower = text.lower()
        locations = []
        
        for loc_name, coords in self.KNOWN_LOCATIONS.items():
            if loc_name in text_lower:
                locations.append((loc_name.title(), coords[0], coords[1]))
        
        return locations

class CrowdAgent:
    """Crowd Agent - Processes and validates hazard reports"""
    
    def __init__(self):
        self.ner = MockNER()
        self.recent_reports = []  # In-memory store for demo
        logger.info("Crowd Agent initialized")
    
    def process_report(self,
                      description: str,
                      reporter_phone: Optional[str] = None,
                      db_session = None) -> Dict[str, Any]:
        """
        Process a hazard report through NLP pipeline
        """
        logger.info(f"Crowd Agent: Processing report - {description[:50]}...")
        
        # Step 1: Extract location
        locations = self.ner.extract_locations(description)
        
        if locations:
            primary_loc = locations[0]
            lat, lon = primary_loc[1], primary_loc[2]
            location_name = primary_loc[0]
        else:
            # Default to a random Indian city location if not found
            lat, lon = 28.6139, 77.2090  # Delhi default
            location_name = "Unknown Location"
        
        # Step 2: Classify hazard type (zero-shot style)
        hazard_type = self._classify_hazard(description)
        
        # Step 3: Check for existing reports (validation)
        nearby_reports = self._find_nearby_reports(lat, lon, radius_m=500)
        
        # Step 4: Validate based on nearby reports
        is_validated = len(nearby_reports) >= 1  # 2+ reports including current
        validation_count = len(nearby_reports) + 1
        
        # Step 5: Determine status
        if is_validated:
            status = "validated"
            nearby_drivers_warned = 47  # Mock number
            message = self._generate_whatsapp_response(
                hazard_type, location_name, True, nearby_drivers_warned
            )
        else:
            status = "pending"
            nearby_drivers_warned = 0
            message = self._generate_whatsapp_response(
                hazard_type, location_name, False, 0
            )
        
        # Step 6: Create report record
        report = {
            "id": f"HR-{datetime.now().strftime('%Y%m%d%H%M%S')}-{hash(description) % 10000}",
            "description": description,
            "hazard_type": hazard_type,
            "location_name": location_name,
            "lat": lat,
            "lon": lon,
            "status": status,
            "reported_at": datetime.now().isoformat(),
            "expires_at": (datetime.now() + timedelta(hours=24)).isoformat(),
            "validation_count": validation_count,
            "reporter_phone": reporter_phone,
            "message": message,
            "nearby_drivers_warned": nearby_drivers_warned,
            "extracted_locations": [loc[0] for loc in locations]
        }
        
        # Store in memory for validation
        self.recent_reports.append(report)
        # Keep only last 100 reports
        if len(self.recent_reports) > 100:
            self.recent_reports.pop(0)
        
        logger.info(f"Crowd Agent: Report processed - {status}, type={hazard_type}")
        
        return report
    
    def _classify_hazard(self, text: str) -> str:
        """Classify hazard type using keyword matching (zero-shot style)"""
        text_lower = text.lower()
        
        scores = {}
        for hazard_type, keywords in HAZARD_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            if score > 0:
                scores[hazard_type] = score
        
        if scores:
            # Return highest scoring hazard type
            return max(scores, key=scores.get)
        
        return "unknown"
    
    def _find_nearby_reports(self, lat: float, lon: float, radius_m: float = 500) -> List[Dict]:
        """Find reports within radius meters"""
        nearby = []
        
        for report in self.recent_reports:
            if report.get("lat") and report.get("lon"):
                distance = self._haversine_distance(lat, lon, report["lat"], report["lon"])
                if distance <= radius_m / 1000:  # Convert to km
                    nearby.append(report)
        
        return nearby
    
    def _haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance in km between two points"""
        from math import radians, sin, cos, sqrt, atan2
        
        R = 6371  # Earth's radius in km
        
        lat1_rad = radians(lat1)
        lat2_rad = radians(lat2)
        delta_lat = radians(lat2 - lat1)
        delta_lon = radians(lon2 - lon1)
        
        a = sin(delta_lat / 2) ** 2 + cos(lat1_rad) * cos(lat2_rad) * sin(delta_lon / 2) ** 2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))
        
        return R * c
    
    def _generate_whatsapp_response(self, 
                                   hazard_type: str, 
                                   location: str, 
                                   validated: bool,
                                   drivers_warned: int) -> str:
        """Generate WhatsApp-style response message"""
        emoji_map = {
            "pothole": "🕳️",
            "accident": "🚑",
            "traffic_jam": "🚗",
            "fallen_tree": "🌳",
            "oil_spill": "⛽",
            "stray_animal": "🐄",
            "water_logging": "💧",
            "road_closure": "🚧",
            "breakdown": "🛠️",
            "unknown": "⚠️"
        }
        
        emoji = emoji_map.get(hazard_type, "⚠️")
        
        if validated:
            return (
                f"✅ *Hazard Validated* {emoji}\n\n"
                f"📍 *Location:* {location}\n"
                f"⚡ *Type:* {hazard_type.replace('_', ' ').title()}\n\n"
                f"👥 *{drivers_warned} drivers* have been warned on this route.\n\n"
                f"🙏 Thank you for keeping our roads safer!\n"
                f"_Suraksha OS Crowd Intelligence_"
            )
        else:
            return (
                f"⏳ *Hazard Report Received* {emoji}\n\n"
                f"📍 *Location:* {location}\n"
                f"⚡ *Type:* {hazard_type.replace('_', ' ').title()}\n\n"
                f"🔍 *Status:* Pending validation\n"
                f"We're waiting for another report to confirm.\n\n"
                f"📢 *Please share this with others* on the same route!\n\n"
                f"_Suraksha OS Crowd Intelligence_"
            )
    
    def get_validated_hazards(self) -> List[Dict]:
        """Get all validated hazards"""
        return [r for r in self.recent_reports if r["status"] == "validated"]
    
    def get_all_hazards(self) -> List[Dict]:
        """Get all recent hazards"""
        return self.recent_reports
