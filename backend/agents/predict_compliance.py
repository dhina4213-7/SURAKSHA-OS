"""
Agent 5: PREDICT COMPLIANCE AGENT
Predicts traffic violations based on route context
"""
from typing import Dict, List, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class PredictComplianceAgent:
    """Predict Compliance Agent - Traffic Violation Risk"""
    
    # Risk zone definitions
    RISK_ZONES = {
        "school_zone": {
            "morning": {"risk": 0.7, "violation": "triple_riding", "reason": "School rush - parents may triple-ride with children"},
            "afternoon": {"risk": 0.5, "violation": "triple_riding", "reason": "School pickup time"},
            "default": {"risk": 0.2, "violation": "speeding", "reason": "School zone - speed limit enforcement"}
        },
        "market_area": {
            "evening": {"risk": 0.6, "violation": "triple_riding", "reason": "Market rush hour - overloaded vehicles"},
            "default": {"risk": 0.3, "violation": "parking", "reason": "Market area - illegal parking risk"}
        },
        "highway": {
            "weekend": {"risk": 0.5, "violation": "helmet", "reason": "Weekend highway riding - helmet compliance drops"},
            "night": {"risk": 0.4, "violation": "overspeed", "reason": "Highway night driving - overspeed risk"},
            "default": {"risk": 0.2, "violation": "lane_discipline", "reason": "Highway - lane discipline violations"}
        },
        "residential": {
            "evening": {"risk": 0.3, "violation": "noise", "reason": "Residential area - horn violation"},
            "default": {"risk": 0.15, "violation": "speeding", "reason": "Residential area - speed limit compliance"}
        },
        "construction_zone": {
            "default": {"risk": 0.5, "violation": "lane_violation", "reason": "Construction zone - lane violations common"}
        },
        "toll_plaza": {
            "default": {"risk": 0.4, "violation": "queue_jumping", "reason": "Toll plaza - queue jumping risk"}
        }
    }
    
    def __init__(self):
        logger.info("Predict Compliance Agent initialized")
    
    def assess_compliance(self,
                         route_type: str = "primary",
                         time_str: str = None,
                         day_of_week: int = None) -> Dict[str, Any]:
        """
        Assess compliance risk for a route
        """
        if time_str is None:
            hour = datetime.now().hour
            time_str = f"{hour:02d}:00"
        
        if day_of_week is None:
            day_of_week = datetime.now().weekday()
        
        logger.info(f"Compliance Agent: Assessing {route_type} at {time_str}")
        
        # Parse time
        hour = int(time_str.split(":")[0])
        is_weekend = day_of_week >= 5
        
        # Determine time period
        if 7 <= hour < 9:
            time_period = "morning"
        elif 12 <= hour < 14:
            time_period = "afternoon"
        elif 17 <= hour < 20:
            time_period = "evening"
        elif 20 <= hour or hour < 6:
            time_period = "night"
        else:
            time_period = "default"
        
        # Determine zone type from route_type
        zone_type = self._map_route_to_zone(route_type)
        
        compliance_alerts = []
        total_risk = 0
        
        # Check for school zone risk (morning)
        if time_period == "morning" and 7 <= hour < 9:
            risk_data = self.RISK_ZONES["school_zone"]["morning"]
            compliance_alerts.append({
                "zone": "school_zone",
                "risk_level": "HIGH",
                "violation_type": risk_data["violation"],
                "probability": risk_data["risk"],
                "message": risk_data["reason"]
            })
            total_risk = max(total_risk, risk_data["risk"] * 100)
        
        # Check for market area risk (evening)
        if time_period == "evening":
            risk_data = self.RISK_ZONES["market_area"]["evening"]
            compliance_alerts.append({
                "zone": "market_area",
                "risk_level": "MEDIUM",
                "violation_type": risk_data["violation"],
                "probability": risk_data["risk"],
                "message": risk_data["reason"]
            })
            total_risk = max(total_risk, risk_data["risk"] * 100)
        
        # Check for highway weekend risk
        if zone_type == "highway" and is_weekend:
            risk_data = self.RISK_ZONES["highway"]["weekend"]
            compliance_alerts.append({
                "zone": "highway",
                "risk_level": "MEDIUM",
                "violation_type": risk_data["violation"],
                "probability": risk_data["risk"],
                "message": risk_data["reason"]
            })
            total_risk = max(total_risk, risk_data["risk"] * 100)
        
        # Check for highway night risk
        if zone_type == "highway" and time_period == "night":
            risk_data = self.RISK_ZONES["highway"]["night"]
            compliance_alerts.append({
                "zone": "highway",
                "risk_level": "MEDIUM",
                "violation_type": risk_data["violation"],
                "probability": risk_data["risk"],
                "message": risk_data["reason"]
            })
            total_risk = max(total_risk, risk_data["risk"] * 100)
        
        # General residential area risk
        if zone_type == "residential":
            risk_data = self.RISK_ZONES["residential"].get(time_period, self.RISK_ZONES["residential"]["default"])
            compliance_alerts.append({
                "zone": "residential",
                "risk_level": "LOW",
                "violation_type": risk_data["violation"],
                "probability": risk_data["risk"],
                "message": risk_data["reason"]
            })
            total_risk = max(total_risk, risk_data["risk"] * 100)
        
        # Add recommendations based on alerts
        recommendations = []
        for alert in compliance_alerts:
            if alert["violation_type"] == "triple_riding":
                recommendations.append("Ensure no triple-riding - use separate vehicles or multiple trips")
            elif alert["violation_type"] == "helmet":
                recommendations.append("Mandatory helmet check - ensure ISI mark helmet for all riders")
            elif alert["violation_type"] == "overspeed":
                recommendations.append("Stick to speed limits - highway patrols active in this area")
            elif alert["violation_type"] == "speeding":
                recommendations.append("Watch your speed - school/residential zone ahead")
        
        # Default recommendation
        if not recommendations:
            recommendations.append("Follow all traffic rules - maintain documents and insurance")
        
        overall_risk = min(100, int(total_risk))
        
        logger.info(f"Compliance Agent: {len(compliance_alerts)} alerts, risk={overall_risk}")
        
        return {
            "compliance_alerts": compliance_alerts,
            "overall_risk": overall_risk,
            "recommendations": recommendations,
            "zone_type": zone_type,
            "time_period": time_period,
            "is_weekend": is_weekend
        }
    
    def _map_route_to_zone(self, route_type: str) -> str:
        """Map route type to zone classification"""
        route_lower = route_type.lower()
        
        if "motorway" in route_lower or "trunk" in route_lower or "highway" in route_lower or "nh" in route_lower:
            return "highway"
        elif "primary" in route_lower or "secondary" in route_lower:
            return "main_road"
        elif "residential" in route_lower or "tertiary" in route_lower:
            return "residential"
        elif "school" in route_lower:
            return "school_zone"
        elif "market" in route_lower:
            return "market_area"
        else:
            return "main_road"
    
    def check_specific_zone(self, 
                           zone_type: str, 
                           lat: float, 
                           lon: float,
                           time_str: str = None) -> Dict[str, Any]:
        """Check compliance risk for a specific zone"""
        if zone_type not in self.RISK_ZONES:
            return {"risk": 0, "message": "Unknown zone type"}
        
        if time_str is None:
            hour = datetime.now().hour
            time_str = f"{hour:02d}:00"
        
        hour = int(time_str.split(":")[0])
        
        # Determine time period
        if 7 <= hour < 9:
            time_key = "morning"
        elif 17 <= hour < 20:
            time_key = "evening"
        elif 20 <= hour or hour < 6:
            time_key = "night"
        elif 12 <= hour < 14:
            time_key = "afternoon"
        else:
            time_key = "default"
        
        zone_data = self.RISK_ZONES[zone_type]
        risk_data = zone_data.get(time_key, zone_data["default"])
        
        return {
            "zone": zone_type,
            "location": {"lat": lat, "lon": lon},
            "risk_level": "HIGH" if risk_data["risk"] > 0.5 else "MEDIUM" if risk_data["risk"] > 0.3 else "LOW",
            "violation_probability": risk_data["risk"],
            "violation_type": risk_data["violation"],
            "message": risk_data["reason"],
            "time_period": time_key
        }
