#!/usr/bin/env python3
"""
Suraksha OS - System Test Script
Tests all major components without running full servers
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

def test_imports():
    """Test all imports work"""
    print("\n=== Testing Imports ===")
    
    try:
        from database import init_db, AccidentHistory, HazardReport
        print("✓ Database models import")
    except Exception as e:
        print(f"✗ Database import failed: {e}")
        return False
    
    try:
        from agents import (
            OrchestratorAgent, PredictVelocityAgent, PredictTerrainAgent,
            PredictCognitionAgent, PredictComplianceAgent, CrowdAgent, ResponseAgent
        )
        print("✓ All 7 agents import")
    except Exception as e:
        print(f"✗ Agents import failed: {e}")
        return False
    
    try:
        from api import get_weather, get_route_segments
        from main import geocode_location
        print("✓ API clients import")
    except Exception as e:
        print(f"✗ API import failed: {e}")
        return False
    
    return True

def test_database():
    """Test database operations"""
    print("\n=== Testing Database ===")
    
    try:
        from database import init_db, SessionLocal, AccidentHistory
        init_db()
        print("✓ Database initialization")
        
        db = SessionLocal()
        count = db.query(AccidentHistory).count()
        print(f"✓ Database connection ({count} accidents in DB)")
        db.close()
        
        return True
    except Exception as e:
        print(f"✗ Database test failed: {e}")
        return False

def test_geocoding():
    """Test geocoding service"""
    print("\n=== Testing Geocoding ===")
    
    try:
        from main import geocode_location
        
        cities = ["Delhi", "Bangalore", "Chennai", "Mumbai"]
        for city in cities:
            coords = geocode_location(city)
            if coords:
                print(f"✓ {city}: {coords}")
            else:
                print(f"✗ {city}: No coordinates")
                return False
        
        return True
    except Exception as e:
        print(f"✗ Geocoding test failed: {e}")
        return False

def test_weather():
    """Test weather API"""
    print("\n=== Testing Weather API ===")
    
    try:
        from api import get_weather
        
        # Test Delhi weather
        weather = get_weather(28.6139, 77.2090)
        
        if 'temperature' in weather:
            print(f"✓ Weather API: {weather['temperature']}°C, {weather['condition']}")
            return True
        else:
            print("✗ Weather API returned invalid data")
            return False
            
    except Exception as e:
        print(f"✗ Weather API test failed: {e}")
        return False

def test_agents():
    """Test agent functionality"""
    print("\n=== Testing AI Agents ===")
    
    try:
        from agents import (
            PredictVelocityAgent, PredictTerrainAgent, 
            PredictCognitionAgent, PredictComplianceAgent,
            CrowdAgent, ResponseAgent
        )
        
        # Test Velocity Agent
        vel_agent = PredictVelocityAgent()
        result = vel_agent.predict(
            start_location={"lat": 28.6139, "lon": 77.2090},
            end_location={"lat": 26.9124, "lon": 75.7873},
            vehicle_type="car"
        )
        print(f"✓ Velocity Agent: {len(result.get('segments', []))} segments")
        
        # Test Terrain Agent
        terr_agent = PredictTerrainAgent()
        result = terr_agent.predict(lat=28.4, lon=76.9, rain_forecast_mm=50)
        print(f"✓ Terrain Agent: {result['risk_level']} risk")
        
        # Test Cognition Agent
        cog_agent = PredictCognitionAgent()
        result = cog_agent.assess_risk(reaction_time_ms=350)
        print(f"✓ Cognition Agent: {result['risk_level']}")
        
        # Test Compliance Agent
        comp_agent = PredictComplianceAgent()
        result = comp_agent.assess_compliance(route_type="primary", time_str="08:00", day_of_week=1)
        print(f"✓ Compliance Agent: {len(result['compliance_alerts'])} alerts")
        
        # Test Crowd Agent
        crowd_agent = CrowdAgent()
        result = crowd_agent.process_report("Pothole on MG Road Bangalore", "+919999999999")
        print(f"✓ Crowd Agent: {result['hazard_type']} detected")
        
        # Test Response Agent
        resp_agent = ResponseAgent()
        hotspots = resp_agent.predict_hotspots()
        print(f"✓ Response Agent: {len(hotspots)} hotspots predicted")
        
        return True
        
    except Exception as e:
        print(f"✗ Agent test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_orchestrator():
    """Test orchestrator integration"""
    print("\n=== Testing Orchestrator ===")
    
    try:
        from agents import OrchestratorAgent
        
        orch = OrchestratorAgent()
        
        result = orch.analyze_route(
            start_location={"lat": 28.6139, "lon": 77.2090},
            end_location={"lat": 26.9124, "lon": 75.7873},
            vehicle_type="car"
        )
        
        print(f"✓ Orchestrator: {result['risk_level']} risk ({result['risk_score']}/100)")
        print(f"✓ Active agents: {', '.join(result['active_agents'])}")
        print(f"✓ Alerts: {len(result['alerts'])}")
        print(f"✓ Recommendations: {len(result['recommendations'])}")
        
        return True
        
    except Exception as e:
        print(f"✗ Orchestrator test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("Suraksha OS - System Test")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Database", test_database),
        ("Geocoding", test_geocoding),
        ("Weather API", test_weather),
        ("Individual Agents", test_agents),
        ("Orchestrator Integration", test_orchestrator),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            print(f"✗ {name} crashed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    
    passed = sum(1 for _, p in results if p)
    total = len(results)
    
    for name, p in results:
        status = "✓ PASS" if p else "✗ FAIL"
        print(f"{status}: {name}")
    
    print("-" * 50)
    print(f"Result: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready.")
        return 0
    else:
        print("⚠ Some tests failed. Check output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
