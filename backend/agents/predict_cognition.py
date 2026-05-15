"""
Agent 4: PREDICT COGNITION AGENT
Assesses driver impairment risk from behavioral patterns
"""
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Reaction time thresholds (milliseconds)
REACTION_THRESHOLDS = {
    "NORMAL": 250,
    "SLIGHTLY_IMPAIRED": 350,
    "IMPAIRED": 500,
    "SEVERELY_IMPAIRED": 500  # >500 is severely impaired
}

class PredictCognitionAgent:
    """Predict Cognition Agent - Driver Impairment Assessment"""
    
    def __init__(self):
        logger.info("Predict Cognition Agent initialized")
    
    def assess_risk(self,
                   calendar_events: List[str] = None,
                   current_time: Optional[datetime] = None,
                   location_near_bars: bool = False,
                   reaction_time_ms: float = 300,
                   sleep_hours: int = 7,
                   alcohol_consumed: bool = False) -> Dict[str, Any]:
        """
        Assess driver cognitive impairment risk
        """
        if calendar_events is None:
            calendar_events = []
        
        if current_time is None:
            current_time = datetime.now()
        
        logger.info(f"Cognition Agent: Assessing risk - reaction_time={reaction_time_ms}ms")
        
        # Calculate drunk risk score
        drunk_risk = self._calculate_drunk_risk(
            calendar_events, current_time, location_near_bars, alcohol_consumed
        )
        
        # Assess reaction time
        reaction_status, reaction_risk = self._assess_reaction_time(reaction_time_ms)
        
        # Assess fatigue
        fatigue_risk, fatigue_status = self._assess_fatigue(sleep_hours, current_time)
        
        # Combined risk score (0-100)
        total_risk = min(100, drunk_risk + reaction_risk + fatigue_risk)
        
        # Determine overall risk level
        if total_risk >= 60:
            risk_level = "SEVERELY IMPAIRED"
            recommendation = "DO NOT DRIVE - Arrange alternative transportation immediately"
        elif total_risk >= 40:
            risk_level = "IMPAIRED"
            recommendation = "HIGH RISK - Delay driving for 2+ hours, take rest"
        elif total_risk >= 20:
            risk_level = "SLIGHTLY IMPAIRED"
            recommendation = "CAUTION - Reduce speed, take frequent breaks, stay alert"
        else:
            risk_level = "NORMAL"
            recommendation = "Fit to drive - Maintain standard safety precautions"
        
        # Collect all risk factors
        factors = []
        if drunk_risk > 0:
            factors.append(f"Social context risk: +{drunk_risk} points")
        if reaction_risk > 10:
            factors.append(f"Reaction time: {reaction_time_ms}ms ({reaction_status})")
        if fatigue_risk > 10:
            factors.append(f"Fatigue risk: {sleep_hours}h sleep ({fatigue_status})")
        
        if not factors:
            factors.append("No impairment indicators detected")
        
        logger.info(f"Cognition Agent: Risk={risk_level}, Score={total_risk}")
        
        return {
            "risk_score": total_risk,
            "risk_level": risk_level,
            "reaction_time_ms": reaction_time_ms,
            "reaction_status": reaction_status,
            "drunk_risk_points": drunk_risk,
            "fatigue_risk_points": fatigue_risk,
            "recommendation": recommendation,
            "factors": factors,
            "sleep_hours": sleep_hours,
            "alcohol_consumed": alcohol_consumed
        }
    
    def _calculate_drunk_risk(self, 
                              calendar_events: List[str], 
                              current_time: datetime,
                              location_near_bars: bool,
                              alcohol_consumed: bool) -> int:
        """Calculate drunk driving risk score (0-100)"""
        risk = 0
        factors = []
        
        hour = current_time.hour
        weekday = current_time.weekday()
        
        # Time-based risk
        if 22 <= hour or hour < 3:
            risk += 40
            factors.append("Late night hours (22:00-03:00)")
        elif 18 <= hour < 22:
            risk += 20
            factors.append("Evening hours (18:00-22:00)")
        
        # Weekend risk
        if weekday >= 5:  # Friday, Saturday, Sunday
            risk += 20
            factors.append("Weekend night")
        
        # Calendar event risk
        risky_keywords = ["party", "wedding", "birthday", "drinks", "celebration", "bar", "club", "pub"]
        for event in calendar_events:
            event_lower = event.lower()
            for keyword in risky_keywords:
                if keyword in event_lower:
                    risk += 30
                    factors.append(f"Event: '{event}'")
                    break
        
        # Location risk
        if location_near_bars:
            risk += 10
            factors.append("Near bars/clubs")
        
        # Direct alcohol consumption
        if alcohol_consumed:
            risk += 50
            factors.append("Alcohol reported consumed")
        
        logger.debug(f"Drunk risk factors: {factors}, Score: {min(100, risk)}")
        return min(100, risk)
    
    def _assess_reaction_time(self, reaction_time_ms: float) -> tuple:
        """Assess reaction time status and risk"""
        if reaction_time_ms < REACTION_THRESHOLDS["NORMAL"]:
            return "NORMAL", 0
        elif reaction_time_ms < REACTION_THRESHOLDS["SLIGHTLY_IMPAIRED"]:
            return "SLIGHTLY_IMPAIRED", 15
        elif reaction_time_ms < REACTION_THRESHOLDS["IMPAIRED"]:
            return "IMPAIRED", 30
        else:
            return "SEVERELY_IMPAIRED", 50
    
    def _assess_fatigue(self, sleep_hours: int, current_time: datetime) -> tuple:
        """Assess fatigue risk"""
        hour = current_time.hour
        
        # Risk from sleep deprivation
        if sleep_hours < 4:
            sleep_risk = 40
            status = "Severely sleep deprived"
        elif sleep_hours < 6:
            sleep_risk = 25
            status = "Moderately sleep deprived"
        elif sleep_hours < 7:
            sleep_risk = 10
            status = "Slightly sleep deprived"
        else:
            sleep_risk = 0
            status = "Well rested"
        
        # Additional risk for early morning driving after late night
        if 4 <= hour < 7 and sleep_hours < 6:
            sleep_risk += 15
            status = "Early morning + insufficient sleep"
        
        # Post-lunch dip risk
        if 13 <= hour < 15:
            sleep_risk += 10
            status += " + Post-lunch dip"
        
        return sleep_risk, status
    
    def quick_assessment(self, reaction_time_ms: float) -> Dict[str, Any]:
        """Quick assessment based on reaction time only"""
        return self.assess_risk(
            calendar_events=[],
            reaction_time_ms=reaction_time_ms,
            sleep_hours=7,
            alcohol_consumed=False
        )
    
    def test_reaction_time_simulation(self) -> float:
        """Simulate a reaction time test (for demo purposes)"""
        # In real implementation, this would be an interactive test
        # Returns a random but realistic reaction time
        import random
        # Simulate typical human reaction times (200-600ms)
        return round(random.uniform(200, 600), 1)
