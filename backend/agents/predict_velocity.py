"""
Agent 2: PREDICT VELOCITY AGENT
Dynamic speed limit calculation based on road, weather, time, and history
"""
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Handle imports for both package and standalone contexts
try:
    from ..api.osrm_client import get_route_segments, osrm_client
    from ..api.weather_client import get_weather_for_route, get_weather_factor, get_weather
except ImportError:
    from api.osrm_client import get_route_segments, osrm_client
    from api.weather_client import get_weather_for_route, get_weather_factor, get_weather

# Base speed limits by road class (km/h)
ROAD_CLASS_LIMITS = {
    "motorway": 100,
    "trunk": 80,
    "primary": 60,
    "secondary": 50,
    "tertiary": 40,
    "residential": 30,
    "unclassified": 30
}

# Weather factors
WEATHER_FACTORS = {
    "clear": 1.0,
    "partly_cloudy": 0.9,
    "fog": 0.5,
    "drizzle": 0.8,
    "rain": 0.7,
    "heavy_rain": 0.5,
    "snow": 0.6,
    "thunderstorm": 0.5
}

# Time factors
TIME_FACTORS = {
    "morning": 1.0,
    "afternoon": 1.0,
    "evening": 0.9,
    "night": 0.7,
    "late_night": 0.6,
    "early_morning": 0.8
}

class PredictVelocityAgent:
    """Predict Velocity Agent - Dynamic Speed Recommendations"""
    
    def __init__(self):
        logger.info("Predict Velocity Agent initialized")
    
    def predict(self,
                start_location: Dict[str, float],
                end_location: Optional[Dict[str, float]],
                vehicle_type: str = "car",
                departure_time: Optional[str] = None) -> Dict[str, Any]:
        """
        Predict velocity recommendations for a route
        """
        logger.info(f"Velocity Agent: Analyzing route from {start_location} to {end_location}")
        
        segments = []
        alerts = []
        recommendations = []
        total_risk_score = 0
        
        if end_location:
            # Get route segments
            segments = get_route_segments(
                start_location["lat"], start_location["lon"],
                end_location["lat"], end_location["lon"]
            )
            
            # Get weather for route
            coords = []
            for seg in segments:
                coords.extend(seg.get("coordinates", []))
            
            weather = get_weather_for_route(coords) if coords else get_weather(start_location["lat"], start_location["lon"])
        else:
            # Single point analysis
            weather = get_weather(start_location["lat"], start_location["lon"])
            # Create a dummy segment
            segments = [{
                "distance": 1000,
                "duration": 60,
                "name": "Current Location",
                "road_class": "primary",
                "coordinates": [(start_location["lat"], start_location["lon"])]
            }]
        
        # Determine time of day
        time_of_day = self._get_time_of_day()
        time_factor = TIME_FACTORS.get(time_of_day, 1.0)
        
        # Process each segment
        processed_segments = []
        total_distance = 0
        
        for i, segment in enumerate(segments[:10]):  # Limit to first 10 segments
            road_class = segment.get("road_class", "primary")
            base_limit = ROAD_CLASS_LIMITS.get(road_class, 60)
            
            # Apply weather factor
            weather_factor = get_weather_factor(
                weather.get("condition", "clear"),
                weather.get("precipitation_mm", 0)
            )
            
            # Get historical accident data (mock for now)
            accident_count = self._get_historical_accidents(segment.get("name", ""))
            
            # Calculate accident reduction factor (5% per accident, max 30%)
            accident_factor = max(0.7, 1.0 - (accident_count * 0.05))
            
            # Vehicle type adjustment
            vehicle_factor = self._get_vehicle_factor(vehicle_type)
            
            # Calculate recommended speed
            recommended_speed = int(base_limit * weather_factor * time_factor * accident_factor * vehicle_factor)
            
            # Ensure minimum speed
            recommended_speed = max(20, recommended_speed)
            
            segment_risk = self._calculate_segment_risk(
                base_limit, recommended_speed, accident_count, weather.get("condition", "clear")
            )
            total_risk_score = max(total_risk_score, segment_risk)
            
            # Generate reasons
            reasons = []
            if weather_factor < 1.0:
                reasons.append(f"Weather: {weather.get('condition', 'clear')} ({weather.get('precipitation_mm', 0):.1f}mm rain)")
            if time_factor < 1.0:
                reasons.append(f"Time: {time_of_day}")
            if accident_count > 0:
                reasons.append(f"History: {accident_count} accidents in 5 years")
            if vehicle_type != "car":
                reasons.append(f"Vehicle: {vehicle_type}")
            if not reasons:
                reasons.append("Standard speed limit for road class")
            
            processed_segments.append({
                "index": i + 1,
                "road_name": segment.get("name", "Unknown Road"),
                "road_class": road_class,
                "base_limit": base_limit,
                "recommended_speed": recommended_speed,
                "distance_m": segment.get("distance", 0),
                "duration_s": segment.get("duration", 0),
                "reasons": reasons,
                "risk_score": segment_risk
            })
            
            total_distance += segment.get("distance", 0)
            
            # Generate alerts for high-risk segments
            if segment_risk >= 50:
                alerts.append({
                    "type": "velocity",
                    "severity": "HIGH" if segment_risk >= 70 else "MEDIUM",
                    "message": f"Segment {i+1} ({segment.get('name', 'Unknown')}): High risk - reduce speed to {recommended_speed} km/h"
                })
        
        # Generate recommendations
        if weather.get("precipitation_mm", 0) > 10:
            recommendations.append("Heavy rain detected - Increase following distance to 5+ seconds")
        if time_of_day in ["night", "late_night"]:
            recommendations.append("Night driving - Use high beams where appropriate, reduce speed")
        if total_distance > 50000:  # > 50km
            recommendations.append("Long route planned - Take breaks every 2 hours")
        
        # Vehicle-specific recommendations
        if vehicle_type == "bike":
            recommendations.append("Two-wheeler - Always wear helmet, avoid lane splitting in heavy traffic")
        elif vehicle_type == "truck":
            recommendations.append("Heavy vehicle - Maintain extra distance, check brakes before downhill sections")
        
        # Overall route risk
        if not processed_segments:
            total_risk_score = 20
        
        logger.info(f"Velocity Agent: Completed analysis, {len(processed_segments)} segments, risk={total_risk_score}")
        
        return {
            "segments": processed_segments,
            "alerts": alerts,
            "recommendations": recommendations,
            "risk_score": total_risk_score,
            "weather": weather,
            "time_of_day": time_of_day,
            "total_distance_m": total_distance
        }
    
    def _get_time_of_day(self) -> str:
        """Determine time of day"""
        hour = datetime.now().hour
        if 22 <= hour or hour < 3:
            return "late_night"
        elif 19 <= hour < 22:
            return "night"
        elif 17 <= hour < 19:
            return "evening"
        elif 12 <= hour < 17:
            return "afternoon"
        elif 7 <= hour < 12:
            return "morning"
        else:
            return "early_morning"
    
    def _get_historical_accidents(self, road_name: str) -> int:
        """Get historical accident count for a road (mock data)"""
        # Mock data for known roads
        known_roads = {
            "NH-48": 45,
            "MG Road": 32,
            "Anna Salai": 38,
            "OMR": 28,
            "Hebbal Flyover": 22,
            "Silk Board": 35,
            "Western Express Highway": 40,
            "DND Flyway": 25,
            "Palarivattom": 18,
            "Swargarohini": 12
        }
        
        for known, count in known_roads.items():
            if known.upper() in road_name.upper() or road_name.upper() in known.upper():
                return count
        
        # Default random-ish count based on road name length (for demo consistency)
        return min(30, max(5, len(road_name) * 2))
    
    def _get_vehicle_factor(self, vehicle_type: str) -> float:
        """Get speed adjustment factor for vehicle type"""
        factors = {
            "car": 1.0,
            "bike": 0.85,
            "truck": 0.8,
            "bus": 0.85
        }
        return factors.get(vehicle_type, 1.0)
    
    def _calculate_segment_risk(self, base_limit: int, recommended: int, accidents: int, weather: str) -> float:
        """Calculate risk score for a segment (0-100)"""
        # Speed reduction risk
        if base_limit > 0:
            speed_reduction = (base_limit - recommended) / base_limit
        else:
            speed_reduction = 0
        
        # Weather risk
        weather_risk = {
            "clear": 0, "partly_cloudy": 10, "fog": 50,
            "drizzle": 20, "rain": 30, "heavy_rain": 60,
            "snow": 40, "thunderstorm": 70
        }.get(weather, 0)
        
        # Accident history risk
        accident_risk = min(40, accidents * 0.8)
        
        # Combine risks
        total_risk = (speed_reduction * 20) + weather_risk + accident_risk
        
        return min(100, max(0, total_risk))
