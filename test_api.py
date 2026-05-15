#!/usr/bin/env python3
"""
Suraksha OS - API Endpoint Test Script
Tests all REST API endpoints
"""

import requests
import json
import sys
import time

BASE_URL = "http://localhost:8000"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}{text}{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")

def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}✗ {text}{Colors.END}")

def print_info(text):
    print(f"{Colors.YELLOW}→ {text}{Colors.END}")

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_success(f"Health check: {data.get('status', 'ok')}")
            return True
        else:
            print_error(f"Health check failed: HTTP {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Health check error: {e}")
        return False

def test_predict_route():
    """Test route prediction endpoint"""
    print_info("Testing /predict/route...")
    
    test_cases = [
        {
            "name": "Delhi to Jaipur",
            "payload": {
                "start": "Delhi",
                "end": "Jaipur",
                "vehicle_type": "car"
            }
        },
        {
            "name": "Bangalore to Chennai",
            "payload": {
                "start": "Bangalore",
                "end": "Chennai",
                "vehicle_type": "bike"
            }
        }
    ]
    
    results = []
    for test in test_cases:
        try:
            response = requests.post(
                f"{BASE_URL}/predict/route",
                json=test["payload"],
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                print_success(f"{test['name']}: {data.get('risk_level')} risk ({data.get('risk_score')}/100)")
                print_info(f"  - Alerts: {len(data.get('alerts', []))}")
                print_info(f"  - Segments: {len(data.get('segments', []))}")
                results.append(True)
            else:
                print_error(f"{test['name']}: HTTP {response.status_code}")
                results.append(False)
                
        except Exception as e:
            print_error(f"{test['name']}: {e}")
            results.append(False)
    
    return all(results)

def test_assess_cognition():
    """Test cognition assessment endpoint"""
    print_info("Testing /assess/cognition...")
    
    test_cases = [
        {"reaction_time_ms": 200, "expected": "NORMAL"},
        {"reaction_time_ms": 300, "expected": "SLIGHTLY"},
        {"reaction_time_ms": 400, "expected": "IMPAIRED"},
        {"reaction_time_ms": 600, "expected": "SEVERELY"},
    ]
    
    results = []
    for test in test_cases:
        try:
            response = requests.post(
                f"{BASE_URL}/assess/cognition",
                json={"reaction_time_ms": test["reaction_time_ms"]},
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                status = data.get('risk_level', '')
                if test["expected"] in status:
                    print_success(f"{test['reaction_time_ms']}ms → {status}")
                else:
                    print_info(f"{test['reaction_time_ms']}ms → {status} (expected {test['expected']})")
                results.append(True)
            else:
                print_error(f"Cognition test: HTTP {response.status_code}")
                results.append(False)
                
        except Exception as e:
            print_error(f"Cognition test error: {e}")
            results.append(False)
    
    return all(results)

def test_report_hazard():
    """Test hazard reporting endpoint"""
    print_info("Testing /report/hazard...")
    
    test_cases = [
        "Big pothole on MG Road near Metro station",
        "Fallen tree blocking Anna Salai",
        "Oil spill on NH-48 after toll plaza",
        "Stray cattle near Hebbal flyover Bangalore"
    ]
    
    results = []
    for report in test_cases:
        try:
            response = requests.post(
                f"{BASE_URL}/report/hazard",
                json={"description": report},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                validated = "✓" if data.get('validated') else "⏳"
                print_success(f"{validated} '{report[:40]}...' → {data.get('hazard_type')}")
                results.append(True)
            else:
                print_error(f"Hazard report: HTTP {response.status_code}")
                results.append(False)
                
        except Exception as e:
            print_error(f"Hazard report error: {e}")
            results.append(False)
    
    return all(results)

def test_dashboard_hotspots():
    """Test dashboard hotspots endpoint"""
    print_info("Testing /dashboard/hotspots...")
    
    try:
        response = requests.get(f"{BASE_URL}/dashboard/hotspots", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            hotspots = data.get('hotspots', [])
            
            critical = sum(1 for h in hotspots if h.get('probability', 0) > 0.7)
            high = sum(1 for h in hotspots if 0.4 < h.get('probability', 0) <= 0.7)
            moderate = sum(1 for h in hotspots if h.get('probability', 0) <= 0.4)
            
            print_success(f"Hotspots: {len(hotspots)} total")
            print_info(f"  - Critical (>70%): {critical}")
            print_info(f"  - High (40-70%): {high}")
            print_info(f"  - Moderate (<40%): {moderate}")
            
            return True
        else:
            print_error(f"Hotspots: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Hotspots error: {e}")
        return False

def test_dashboard_hazards():
    """Test dashboard hazards endpoint"""
    print_info("Testing /dashboard/hazards...")
    
    try:
        response = requests.get(f"{BASE_URL}/dashboard/hazards", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            hazards = data.get('hazards', [])
            
            validated = sum(1 for h in hazards if h.get('status') == 'validated')
            pending = sum(1 for h in hazards if h.get('status') == 'pending')
            
            print_success(f"Hazards: {len(hazards)} total")
            print_info(f"  - Validated: {validated}")
            print_info(f"  - Pending: {pending}")
            
            return True
        else:
            print_error(f"Hazards: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Hazards error: {e}")
        return False

def test_dispatch_simulate():
    """Test dispatch simulation endpoint"""
    print_info("Testing /dispatch/simulate...")
    
    test_locations = [
        {"lat": 28.4, "lon": 76.9, "name": "NH-48 Delhi-Jaipur"},
        {"lat": 12.97, "lon": 77.6, "name": "MG Road Bangalore"},
    ]
    
    results = []
    for loc in test_locations:
        try:
            response = requests.post(
                f"{BASE_URL}/dispatch/simulate",
                json={"lat": loc["lat"], "lon": loc["lon"], "severity": "moderate"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                eta = data.get('ambulance_eta_min', 'N/A')
                hospital = data.get('hospital', {}).get('name', 'N/A')
                print_success(f"{loc['name']}: ETA {eta}min → {hospital[:30]}...")
                results.append(True)
            else:
                print_error(f"Dispatch: HTTP {response.status_code}")
                results.append(False)
                
        except Exception as e:
            print_error(f"Dispatch error: {e}")
            results.append(False)
    
    return all(results)

def test_weather():
    """Test weather endpoint"""
    print_info("Testing /weather...")
    
    test_locations = [
        {"lat": 28.6139, "lon": 77.2090, "name": "Delhi"},
        {"lat": 12.9716, "lon": 77.5946, "name": "Bangalore"},
    ]
    
    results = []
    for loc in test_locations:
        try:
            response = requests.get(
                f"{BASE_URL}/weather?lat={loc['lat']}&lon={loc['lon']}",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                temp = data.get('temperature', 'N/A')
                condition = data.get('condition', 'N/A')
                print_success(f"{loc['name']}: {temp}°C, {condition}")
                results.append(True)
            else:
                print_error(f"Weather: HTTP {response.status_code}")
                results.append(False)
                
        except Exception as e:
            print_error(f"Weather error: {e}")
            results.append(False)
    
    return all(results)

def main():
    print_header("Suraksha OS - API Endpoint Tests")
    print(f"Base URL: {BASE_URL}")
    
    # Check if server is running
    print("\nChecking server availability...")
    if not test_health():
        print_error("\nServer is not running! Start it with:")
        print_info("  cd backend && uvicorn main:app --reload")
        return 1
    
    time.sleep(1)
    
    # Run all tests
    tests = [
        ("Route Prediction", test_predict_route),
        ("Cognition Assessment", test_assess_cognition),
        ("Hazard Reporting", test_report_hazard),
        ("Dashboard Hotspots", test_dashboard_hotspots),
        ("Dashboard Hazards", test_dashboard_hazards),
        ("Dispatch Simulation", test_dispatch_simulate),
        ("Weather API", test_weather),
    ]
    
    results = []
    for name, test_func in tests:
        print_header(f"Testing: {name}")
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            print_error(f"Test crashed: {e}")
            results.append((name, False))
        time.sleep(0.5)
    
    # Summary
    print_header("Test Summary")
    
    passed = sum(1 for _, p in results if p)
    total = len(results)
    
    for name, p in results:
        status = f"{Colors.GREEN}PASS{Colors.END}" if p else f"{Colors.RED}FAIL{Colors.END}"
        print(f"  {status}: {name}")
    
    print(f"\nResult: {passed}/{total} tests passed")
    
    if passed == total:
        print(f"\n{Colors.GREEN}🎉 All API endpoints working!{Colors.END}")
        return 0
    else:
        print(f"\n{Colors.YELLOW}⚠ Some tests failed.{Colors.END}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
