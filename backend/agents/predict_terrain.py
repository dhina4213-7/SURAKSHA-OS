"""
Agent 3: PREDICT TERRAIN AGENT
Predicts pothole formation using RandomForest on road conditions
"""
from typing import Dict, Any
from datetime import datetime, timedelta
import logging
import numpy as np

logger = logging.getLogger(__name__)

class MockRandomForest:
    """Mock RandomForest for pothole prediction (no external training data needed)"""
    
    def __init__(self):
        # Pre-defined weights based on domain knowledge
        self.weights = np.array([0.4, 0.3, 0.2, 0.1])  # rain, traffic, road_age, potholes
        self.bias = 0.05
        logger.info("Mock RandomForest model initialized")
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Predict probability of pothole formation"""
        # Simple weighted calculation
        if len(X.shape) == 1:
            X = X.reshape(1, -1)
        
        # Normalize inputs
        rain_norm = np.clip(X[:, 0] / 100, 0, 1)  # 0-100mm rain
        traffic_norm = np.clip(X[:, 1] / 5000, 0, 1)  # 0-5000 vehicles
        age_norm = np.clip(X[:, 2] / 20, 0, 1)  # 0-20 years
        pothole_norm = np.clip(X[:, 3] / 20, 0, 1)  # 0-20 previous potholes
        
        # Calculate probability
        prob = (rain_norm * self.weights[0] + 
                traffic_norm * self.weights[1] + 
                age_norm * self.weights[2] + 
                pothole_norm * self.weights[3] + 
                self.bias)
        
        # Return [prob_no_pothole, prob_pothole]
        return np.column_stack([1 - prob, prob])

class PredictTerrainAgent:
    """Predict Terrain Agent - Pothole Risk Prediction"""
    
    def __init__(self):
        self.model = MockRandomForest()
        self.training_data = [
            ([0, 1000, 5, 2], 0.1),
            ([50, 2000, 10, 8], 0.6),
            ([100, 3000, 15, 15], 0.9)
        ]
        logger.info("Predict Terrain Agent initialized with mock model")
    
    def predict(self,
                lat: float,
                lon: float,
                rain_forecast_mm: float = 0,
                traffic_volume: int = 1000,
                road_age: int = 5,
                previous_potholes: int = 3) -> Dict[str, Any]:
        """
        Predict pothole formation risk
        """
        logger.info(f"Terrain Agent: Analyzing terrain at ({lat}, {lon})")
        
        # Prepare input features
        features = np.array([rain_forecast_mm, traffic_volume, road_age, previous_potholes])
        
        # Get prediction
        proba = self.model.predict_proba(features)
        pothole_probability = float(proba[0][1])
        
        # Determine risk level
        if pothole_probability >= 0.7:
            risk_level = "HIGH"
            days_until_critical = max(1, int((1 - pothole_probability) * 10))
            recommended_action = "URGENT: Road inspection needed - High pothole formation risk"
        elif pothole_probability >= 0.4:
            risk_level = "MEDIUM"
            days_until_critical = max(7, int((1 - pothole_probability) * 30))
            recommended_action = "Schedule road maintenance within 2 weeks - Monitor for potholes"
        else:
            risk_level = "LOW"
            days_until_critical = 90
            recommended_action = "Road condition stable - Routine maintenance sufficient"
        
        # Calculate risk factors
        risk_factors = []
        if rain_forecast_mm > 50:
            risk_factors.append(f"Heavy rain forecast ({rain_forecast_mm}mm) - accelerates road damage")
        if traffic_volume > 2500:
            risk_factors.append(f"High traffic volume ({traffic_volume} vehicles/day)")
        if road_age > 10:
            risk_factors.append(f"Old road infrastructure ({road_age} years)")
        if previous_potholes > 5:
            risk_factors.append(f"History of potholes ({previous_potholes} previous repairs)")
        
        if not risk_factors:
            risk_factors.append("No significant risk factors identified")
        
        logger.info(f"Terrain Agent: Risk={risk_level}, Probability={pothole_probability:.2f}")
        
        return {
            "risk_level": risk_level,
            "pothole_probability": round(pothole_probability, 3),
            "days_until_critical": days_until_critical,
            "recommended_action": recommended_action,
            "risk_factors": risk_factors,
            "location": {"lat": lat, "lon": lon},
            "inputs": {
                "rain_forecast_mm": rain_forecast_mm,
                "traffic_volume": traffic_volume,
                "road_age": road_age,
                "previous_potholes": previous_potholes
            }
        }
    
    def get_road_condition(self, road_name: str) -> Dict[str, Any]:
        """Get current road condition assessment"""
        # Mock data for known roads
        known_conditions = {
            "NH-48": {"age": 8, "potholes": 12, "traffic": 3500},
            "MG Road": {"age": 12, "potholes": 8, "traffic": 2800},
            "OMR": {"age": 5, "potholes": 4, "traffic": 2200},
            "Anna Salai": {"age": 15, "potholes": 15, "traffic": 3200},
            "Hebbal": {"age": 6, "potholes": 3, "traffic": 2500}
        }
        
        for known, data in known_conditions.items():
            if known.upper() in road_name.upper():
                return data
        
        # Default
        return {"age": 7, "potholes": 5, "traffic": 1500}
    
    def predict_batch(self, locations: list) -> list:
        """Predict for multiple locations"""
        results = []
        for loc in locations:
            result = self.predict(
                lat=loc.get("lat", 0),
                lon=loc.get("lon", 0),
                rain_forecast_mm=loc.get("rain", 0),
                traffic_volume=loc.get("traffic", 1000),
                road_age=loc.get("age", 5),
                previous_potholes=loc.get("potholes", 3)
            )
            results.append(result)
        return results
