import requests
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

def get_weather(lat: float, lon: float) -> Dict:
    """Get current weather from Open-Meteo API (no key required)"""
    try:
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,precipitation,rain,weather_code,wind_speed_10m",
            "hourly": "precipitation,temperature_2m",
            "forecast_days": 1
        }
        
        response = requests.get(OPEN_METEO_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        current = data.get("current", {})
        
        # Map WMO weather codes to conditions
        weather_code = current.get("weather_code", 0)
        condition = map_weather_code(weather_code)
        
        rain_mm = current.get("rain", 0) or current.get("precipitation", 0)
        
        return {
            "temperature": current.get("temperature_2m", 25),
            "humidity": current.get("relative_humidity_2m", 60),
            "precipitation_mm": rain_mm,
            "wind_speed": current.get("wind_speed_10m", 10),
            "condition": condition,
            "weather_code": weather_code
        }
    except Exception as e:
        logger.error(f"Weather API error: {e}")
        # Return default clear weather
        return {
            "temperature": 25,
            "humidity": 60,
            "precipitation_mm": 0,
            "wind_speed": 10,
            "condition": "clear",
            "weather_code": 0
        }

def get_weather_for_route(coords: list) -> Dict:
    """Get weather for a route (uses midpoint)"""
    if not coords or len(coords) == 0:
        return get_weather(28.6139, 77.2090)  # Default Delhi
    
    # Use midpoint of route
    mid_idx = len(coords) // 2
    mid = coords[mid_idx]
    return get_weather(mid[0], mid[1])

def map_weather_code(code: int) -> str:
    """Map WMO weather code to condition string"""
    if code == 0:
        return "clear"
    elif code in [1, 2, 3]:
        return "partly_cloudy"
    elif code in [45, 48]:
        return "fog"
    elif code in [51, 53, 55, 56, 57]:
        return "drizzle"
    elif code in [61, 63, 65, 66, 67]:
        return "rain"
    elif code in [71, 73, 75, 77]:
        return "snow"
    elif code in [80, 81, 82]:
        return "heavy_rain"
    elif code in [95, 96, 99]:
        return "thunderstorm"
    else:
        return "clear"

def get_weather_factor(condition: str, precipitation_mm: float) -> float:
    """Get weather speed reduction factor"""
    if condition in ["thunderstorm", "heavy_rain"] or precipitation_mm > 20:
        return 0.5
    elif condition in ["rain", "drizzle", "snow"] or precipitation_mm > 5:
        return 0.7
    elif condition == "fog":
        return 0.5
    elif condition == "partly_cloudy":
        return 0.9
    else:
        return 1.0
