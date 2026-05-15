import requests
from typing import List, Dict, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

OSRM_BASE_URL = "https://router.project-osrm.org"

class OSRMClient:
    def __init__(self, base_url: str = OSRM_BASE_URL):
        self.base_url = base_url
    
    def get_route(self, start_lat: float, start_lon: float, end_lat: float, end_lon: float) -> Optional[Dict]:
        """Get route from OSRM"""
        try:
            url = f"{self.base_url}/route/v1/driving/{start_lon},{start_lat};{end_lon},{end_lat}"
            params = {
                "overview": "full",
                "geometries": "geojson",
                "annotations": "true"
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("code") == "Ok" and data.get("routes"):
                return data["routes"][0]
            return None
        except Exception as e:
            logger.error(f"OSRM route error: {e}")
            return None
    
    def decode_polyline(self, geometry: Dict) -> List[Tuple[float, float]]:
        """Decode OSRM geometry to coordinates"""
        if geometry and "coordinates" in geometry:
            coords = geometry["coordinates"]
            return [(lat, lon) for lon, lat in coords]
        return []
    
    def get_nearest_road(self, lat: float, lon: float) -> Optional[Dict]:
        """Get nearest road information"""
        try:
            url = f"{self.base_url}/nearest/v1/driving/{lon},{lat}"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            data = response.json()
            
            if data.get("code") == "Ok" and data.get("waypoints"):
                return data["waypoints"][0]
            return None
        except Exception as e:
            logger.error(f"OSRM nearest error: {e}")
            return None

# Default client instance
osrm_client = OSRMClient()

def get_route_segments(start_lat: float, start_lon: float, end_lat: float, end_lon: float) -> List[Dict]:
    """Get route segments with coordinates"""
    route = osrm_client.get_route(start_lat, start_lon, end_lat, end_lon)
    if not route:
        return []
    
    legs = route.get("legs", [])
    segments = []
    
    for leg in legs:
        steps = leg.get("steps", [])
        for step in steps:
            segments.append({
                "distance": step.get("distance", 0),
                "duration": step.get("duration", 0),
                "name": step.get("name", "Unknown"),
                "road_class": infer_road_class(step.get("name", ""), step.get("distance", 0)),
                "coordinates": osrm_client.decode_polyline(step.get("geometry", {}))
            })
    
    return segments

def infer_road_class(road_name: str, distance: float) -> str:
    """Infer road class from name"""
    road_name_upper = road_name.upper()
    
    if "NH" in road_name_upper or "HIGHWAY" in road_name_upper or "EXPRESS" in road_name_upper:
        if "MOTORWAY" in road_name_upper or distance > 50000:
            return "motorway"
        return "trunk"
    elif "MG ROAD" in road_name_upper or "ANNA SALAI" in road_name_upper or "PRIMARY" in road_name_upper:
        return "primary"
    elif "OMR" in road_name_upper or "SECONDARY" in road_name_upper:
        return "secondary"
    elif "FLYOVER" in road_name_upper or "BRIDGE" in road_name_upper:
        return "primary"
    elif road_name and len(road_name) > 0 and road_name != "Unknown":
        return "tertiary"
    
    return "residential"

def geocode_location(location_name: str) -> Optional[Tuple[float, float]]:
    """Simple geocoding using Nominatim-like mock for Indian cities"""
    location_mapping = {
        "delhi": (28.6139, 77.2090),
        "new delhi": (28.6139, 77.2090),
        "jaipur": (26.9124, 75.7873),
        "bangalore": (12.9716, 77.5946),
        "bengaluru": (12.9716, 77.5946),
        "chennai": (13.0827, 80.2707),
        "madras": (13.0827, 80.2707),
        "mumbai": (19.0760, 72.8777),
        "bombay": (19.0760, 72.8777),
        "kochi": (10.0159, 76.3419),
        "cochin": (10.0159, 76.3419),
        "noida": (28.5355, 77.3910),
        "gurugram": (28.4595, 77.0266),
        "gurgaon": (28.4595, 77.0266),
        "hyderabad": (17.3850, 78.4867),
        "pune": (18.5204, 73.8567),
        "kolkata": (22.5726, 88.3639),
        "ahmedabad": (23.0225, 72.5714),
        "surat": (21.1702, 72.8311),
        "lucknow": (26.8467, 80.9462),
        "jaipur": (26.9124, 75.7873),
        "kanpur": (26.4499, 80.3319),
        "nagpur": (21.1458, 79.0882),
        "indore": (22.7196, 75.8577),
        "thane": (19.2183, 72.9781),
        "bhopal": (23.2599, 77.4126),
        "visakhapatnam": (17.6868, 83.2185),
        "vadodara": (22.3072, 73.1812),
        "firozabad": (27.1592, 78.3952),
        "ludhiana": (30.9010, 75.8573),
        "patna": (25.5941, 85.1376),
        "agra": (27.1767, 78.0081),
        "madurai": (9.9252, 78.1198),
        "coimbatore": (11.0168, 76.9558),
        "tiruchirappalli": (10.7905, 78.7047),
        "salem": (11.6643, 78.1460),
        "tirunelveli": (8.7139, 77.7567),
        "thoothukudi": (8.8050, 78.1510),
        "vellore": (12.9165, 79.1325),
        "erode": (11.3410, 77.7172),
        "thanjavur": (10.7870, 79.1378),
        "dindigul": (10.3624, 77.9695),
        "sivakasi": (9.4490, 77.7982),
        "karaikudi": (10.0735, 78.7809),
        "nagercoil": (8.1773, 77.4344),
        "kumarakom": (9.6175, 76.4301),
        "alleppey": (9.4981, 76.3388),
        "thrissur": (10.5276, 76.2144),
        "palakkad": (10.7867, 76.6548),
        "malappuram": (11.0510, 76.0711),
        "kozhikode": (11.2588, 75.7804),
        "kannur": (11.8745, 75.3704),
        "kasaragod": (12.5000, 74.9667),
        "pathanamthitta": (9.2648, 76.7872),
        "idukki": (9.9174, 76.9820),
        "wayanad": (11.6854, 76.1320),
        "kollam": (8.8932, 76.6141),
        "trivandrum": (8.5241, 76.9366),
        "thiruvananthapuram": (8.5241, 76.9366),
    }
    
    location_lower = location_name.lower().strip()
    
    # Direct match
    if location_lower in location_mapping:
        return location_mapping[location_lower]
    
    # Partial match
    for name, coords in location_mapping.items():
        if name in location_lower or location_lower in name:
            return coords
    
    # Default to Delhi if not found (for demo purposes)
    logger.warning(f"Location not found: {location_name}, defaulting to Delhi")
    return (28.6139, 77.2090)
