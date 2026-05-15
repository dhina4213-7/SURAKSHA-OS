"""
Agent 1: ORCHESTRATOR AGENT (The Brain)
LangGraph state machine that coordinates all agents
"""
from typing import TypedDict, List, Dict, Any, Optional
from datetime import datetime
import logging

try:
    from langgraph.graph import StateGraph, END
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False
    # Mock classes for testing without langgraph
    class StateGraph:
        def __init__(self, state):
            self.state = state
            self.nodes = {}
            self.entry_point = None
        def add_node(self, name, func):
            self.nodes[name] = func
            return self
        def set_entry_point(self, name):
            self.entry_point = name
            return self
        def add_edge(self, a, b):
            return self
        def compile(self):
            return self
        def invoke(self, state):
            # Sequential execution fallback
            for name, func in self.nodes.items():
                if name != self.entry_point and name != 'compile_results':
                    state = func(state)
            # Final compile
            if 'compile_results' in self.nodes:
                state = self.nodes['compile_results'](state)
            return state
    
    class END:
        pass

logger = logging.getLogger(__name__)

# Agent imports with fallback for standalone testing
try:
    from .predict_velocity import PredictVelocityAgent
    from .predict_terrain import PredictTerrainAgent
    from .predict_cognition import PredictCognitionAgent
    from .predict_compliance import PredictComplianceAgent
except ImportError:
    from predict_velocity import PredictVelocityAgent
    from predict_terrain import PredictTerrainAgent
    from predict_cognition import PredictCognitionAgent
    from predict_compliance import PredictComplianceAgent

class RiskState(TypedDict):
    """State definition for LangGraph"""
    location: Dict[str, float]  # lat, lon
    destination: Optional[Dict[str, float]]
    road_type: str
    time_of_day: str
    weather: Dict[str, Any]
    risk_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    risk_score: float  # 0-100
    active_agents: List[str]
    alerts: List[Dict[str, Any]]
    recommendations: List[str]
    vehicle_type: str
    departure_time: Optional[str]
    route_segments: List[Dict[str, Any]]
    cognition_data: Optional[Dict[str, Any]]
    compliance_data: Optional[Dict[str, Any]]
    terrain_data: Optional[Dict[str, Any]]

class OrchestratorAgent:
    """Orchestrator Agent - The Brain of Suraksha OS"""
    
    def __init__(self):
        self.graph = self._build_graph()
        logger.info("Orchestrator Agent initialized")
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine"""
        
        # Define the state graph
        workflow = StateGraph(RiskState)
        
        # Add nodes for parallel execution
        workflow.add_node("initialize", self._initialize_state)
        workflow.add_node("velocity_analysis", self._run_velocity_agent)
        workflow.add_node("terrain_analysis", self._run_terrain_agent)
        workflow.add_node("cognition_analysis", self._run_cognition_agent)
        workflow.add_node("compliance_analysis", self._run_compliance_agent)
        workflow.add_node("compile_results", self._compile_results)
        
        # Add edges - parallel execution first
        workflow.set_entry_point("initialize")
        workflow.add_edge("initialize", "velocity_analysis")
        workflow.add_edge("initialize", "terrain_analysis")
        workflow.add_edge("initialize", "cognition_analysis")
        workflow.add_edge("initialize", "compliance_analysis")
        
        # All parallel nodes converge to compile
        workflow.add_edge("velocity_analysis", "compile_results")
        workflow.add_edge("terrain_analysis", "compile_results")
        workflow.add_edge("cognition_analysis", "compile_results")
        workflow.add_edge("compliance_analysis", "compile_results")
        
        workflow.add_edge("compile_results", END)
        
        return workflow.compile()
    
    def _initialize_state(self, state: RiskState) -> RiskState:
        """Initialize the risk state"""
        logger.info(f"Orchestrator: Initializing state for location {state.get('location')}")
        state["risk_score"] = 0
        state["alerts"] = []
        state["recommendations"] = []
        state["active_agents"] = []
        return state
    
    def _run_velocity_agent(self, state: RiskState) -> RiskState:
        """Run Predict Velocity Agent"""
        agent = PredictVelocityAgent()
        result = agent.predict(
            start_location=state.get("location"),
            end_location=state.get("destination"),
            vehicle_type=state.get("vehicle_type", "car"),
            departure_time=state.get("departure_time")
        )
        
        state["route_segments"] = result.get("segments", [])
        state["alerts"].extend(result.get("alerts", []))
        state["recommendations"].extend(result.get("recommendations", []))
        state["active_agents"].append("velocity")
        
        # Add velocity-specific risk
        velocity_risk = result.get("risk_score", 0)
        state["risk_score"] = max(state.get("risk_score", 0), velocity_risk)
        
        logger.info(f"Velocity Agent completed: risk={velocity_risk}")
        return state
    
    def _run_terrain_agent(self, state: RiskState) -> RiskState:
        """Run Predict Terrain Agent"""
        agent = PredictTerrainAgent()
        
        # Get route coordinates for terrain analysis
        coords = state.get("route_segments", [])
        if coords and len(coords) > 0:
            mid_segment = coords[len(coords) // 2]
            coords_list = mid_segment.get("coordinates", [])
            if coords_list:
                lat, lon = coords_list[0] if coords_list else (28.6, 77.2)
            else:
                lat, lon = state["location"]["lat"], state["location"]["lon"]
        else:
            lat, lon = state["location"]["lat"], state["location"]["lon"]
        
        rain_mm = state.get("weather", {}).get("precipitation_mm", 0)
        
        result = agent.predict(
            lat=lat,
            lon=lon,
            rain_forecast_mm=rain_mm,
            traffic_volume=1500,  # Default mid-range
            road_age=5,
            previous_potholes=3
        )
        
        state["terrain_data"] = result
        
        if result.get("risk_level") in ["HIGH", "CRITICAL"]:
            state["alerts"].append({
                "type": "terrain",
                "severity": result["risk_level"],
                "message": f"Terrain Risk: {result.get('recommended_action', 'Caution advised')}"
            })
            state["recommendations"].append(result.get("recommended_action", "Drive carefully"))
        
        state["active_agents"].append("terrain")
        
        terrain_risk = 70 if result.get("risk_level") == "HIGH" else (
            40 if result.get("risk_level") == "MEDIUM" else 10
        )
        state["risk_score"] = max(state.get("risk_score", 0), terrain_risk)
        
        logger.info(f"Terrain Agent completed: risk={result.get('risk_level')}")
        return state
    
    def _run_cognition_agent(self, state: RiskState) -> RiskState:
        """Run Predict Cognition Agent"""
        agent = PredictCognitionAgent()
        
        # Check if it's late night
        from datetime import datetime
        hour = datetime.now().hour
        is_late_night = 22 <= hour or hour < 3
        is_weekend = datetime.now().weekday() >= 5
        
        result = agent.assess_risk(
            calendar_events=[],
            current_time=datetime.now(),
            location_near_bars=False,
            reaction_time_ms=350,  # Default slightly impaired
            sleep_hours=6,
            alcohol_consumed=False
        )
        
        state["cognition_data"] = result
        
        if result.get("risk_level") in ["IMPAIRED", "SEVERELY IMPAIRED"]:
            state["alerts"].append({
                "type": "cognition",
                "severity": "HIGH",
                "message": f"Driver Condition: {result.get('recommendation', 'Be cautious')}"
            })
        
        state["active_agents"].append("cognition")
        
        cognition_risk = result.get("risk_score", 0)
        state["risk_score"] = max(state.get("risk_score", 0), cognition_risk)
        
        logger.info(f"Cognition Agent completed: risk={result.get('risk_level')}")
        return state
    
    def _run_compliance_agent(self, state: RiskState) -> RiskState:
        """Run Predict Compliance Agent"""
        agent = PredictComplianceAgent()
        
        hour = datetime.now().hour
        day_of_week = datetime.now().weekday()
        
        result = agent.assess_compliance(
            route_type=state.get("road_type", "primary"),
            time_str=f"{hour:02d}:00",
            day_of_week=day_of_week
        )
        
        state["compliance_data"] = result
        
        for alert in result.get("compliance_alerts", []):
            state["alerts"].append({
                "type": "compliance",
                "severity": alert.get("risk_level", "MEDIUM"),
                "message": alert.get("message", "")
            })
        
        state["active_agents"].append("compliance")
        
        compliance_risk = result.get("overall_risk", 0)
        state["risk_score"] = max(state.get("risk_score", 0), compliance_risk)
        
        logger.info(f"Compliance Agent completed: risk={compliance_risk}")
        return state
    
    def _compile_results(self, state: RiskState) -> RiskState:
        """Compile final results from all agents"""
        
        risk_score = state.get("risk_score", 0)
        
        # Determine risk level
        if risk_score >= 70:
            state["risk_level"] = "CRITICAL"
        elif risk_score >= 50:
            state["risk_level"] = "HIGH"
        elif risk_score >= 30:
            state["risk_level"] = "MEDIUM"
        else:
            state["risk_level"] = "LOW"
        
        # Add default recommendations if none exist
        if not state.get("recommendations"):
            state["recommendations"] = [
                "Follow posted speed limits",
                "Maintain safe following distance",
                "Stay alert and avoid distractions"
            ]
        
        logger.info(f"Orchestrator: Final risk level = {state['risk_level']} ({risk_score})")
        return state
    
    def analyze_route(self, 
                      start_location: Dict[str, float],
                      end_location: Dict[str, float],
                      vehicle_type: str = "car",
                      departure_time: Optional[str] = None,
                      weather: Optional[Dict] = None) -> Dict[str, Any]:
        """Main entry point for route risk analysis"""
        
        from datetime import datetime
        hour = datetime.now().hour
        
        if hour >= 22 or hour < 3:
            time_of_day = "late_night"
        elif hour >= 19:
            time_of_day = "night"
        elif hour >= 17:
            time_of_day = "evening"
        elif hour >= 12:
            time_of_day = "afternoon"
        elif hour >= 7:
            time_of_day = "morning"
        else:
            time_of_day = "early_morning"
        
        initial_state: RiskState = {
            "location": start_location,
            "destination": end_location,
            "road_type": "primary",
            "time_of_day": time_of_day,
            "weather": weather or {"condition": "clear", "precipitation_mm": 0},
            "risk_level": "LOW",
            "risk_score": 0,
            "active_agents": [],
            "alerts": [],
            "recommendations": [],
            "vehicle_type": vehicle_type,
            "departure_time": departure_time,
            "route_segments": [],
            "cognition_data": None,
            "compliance_data": None,
            "terrain_data": None
        }
        
        # Run the graph
        final_state = self.graph.invoke(initial_state)
        
        return {
            "risk_level": final_state["risk_level"],
            "risk_score": final_state["risk_score"],
            "alerts": final_state["alerts"],
            "recommendations": final_state["recommendations"],
            "segments": final_state["route_segments"],
            "active_agents": final_state["active_agents"],
            "time_of_day": time_of_day
        }
