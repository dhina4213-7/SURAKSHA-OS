# Suraksha OS - API Documentation

Complete reference for all REST API endpoints.

## Base URL

- Local: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## Endpoints

### Health Check

```http
GET /health
```

Returns service status.

**Response:**
```json
{
  "status": "healthy",
  "service": "Suraksha OS",
  "version": "1.0.0",
  "timestamp": "2024-01-01T12:00:00"
}
```

---

### Route Risk Prediction

```http
POST /predict/route
```

Analyzes route risk using all 7 AI agents.

**Request Body:**
```json
{
  "start": "Delhi",
  "end": "Jaipur",
  "vehicle_type": "car",
  "departure_time": "2024-01-01T14:00:00"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| start | string | Yes | Starting location name |
| end | string | Yes | Destination name |
| vehicle_type | string | No | car, bike, truck (default: car) |
| departure_time | string | No | ISO 8601 datetime |

**Response:**
```json
{
  "risk_level": "HIGH",
  "risk_score": 65.5,
  "alerts": [
    {
      "type": "velocity",
      "severity": "HIGH",
      "message": "Segment 1: High risk - reduce speed to 50 km/h"
    }
  ],
  "recommendations": [
    "Heavy rain detected - Increase following distance",
    "Night driving - Use high beams where appropriate"
  ],
  "segments": [
    {
      "index": 1,
      "road_name": "NH-48",
      "road_class": "trunk",
      "base_limit": 80,
      "recommended_speed": 50,
      "distance_m": 250000,
      "reasons": ["Weather: rain (12.5mm)", "History: 45 accidents"]
    }
  ],
  "time_of_day": "evening",
  "weather": {
    "temperature": 28.5,
    "humidity": 75,
    "precipitation_mm": 12.5,
    "condition": "rain",
    "wind_speed": 15.2
  }
}
```

---

### Cognition Assessment

```http
POST /assess/cognition
```

Assesses driver cognitive impairment.

**Request Body:**
```json
{
  "reaction_time_ms": 350,
  "sleep_hours": 6,
  "alcohol_consumed": false
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| reaction_time_ms | float | Yes | Reaction time in milliseconds |
| sleep_hours | integer | No | Hours of sleep (0-24) |
| alcohol_consumed | boolean | No | Whether alcohol was consumed |

**Response:**
```json
{
  "reaction_time_ms": 350,
  "risk_level": "IMPAIRED",
  "risk_score": 50,
  "recommendation": "HIGH RISK - Delay driving for 2+ hours, take rest",
  "factors": [
    "Reaction time: 350ms (IMPAIRED)",
    "Fatigue risk: 6h sleep (Moderately sleep deprived)"
  ]
}
```

**Risk Levels:**
| Reaction Time | Level | Risk Score |
|--------------|-------|------------|
| < 250ms | NORMAL | 0-20 |
| 250-350ms | SLIGHTLY IMPAIRED | 20-40 |
| 350-500ms | IMPAIRED | 40-60 |
| > 500ms | SEVERELY IMPAIRED | 60-100 |

---

### Report Hazard

```http
POST /report/hazard
```

Submit crowdsourced hazard report.

**Request Body:**
```json
{
  "description": "Big pothole on MG Road near Metro station",
  "reporter_phone": "+919999999999"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| description | string | Yes | Hazard description (min 5 chars) |
| reporter_phone | string | No | Reporter's phone number |

**Response:**
```json
{
  "report_id": "HR-20240101120000-1234",
  "hazard_type": "pothole",
  "location": "MG Road",
  "lat": 12.9733,
  "lon": 77.6097,
  "validated": true,
  "message": "✅ *Hazard Validated* 🕳️\n\n📍 *Location:* MG Road...",
  "nearby_drivers_warned": 47
}
```

**Hazard Types:**
- `pothole`
- `accident`
- `traffic_jam`
- `fallen_tree`
- `oil_spill`
- `stray_animal`
- `water_logging`
- `road_closure`
- `breakdown`

---

### Dashboard Hotspots

```http
GET /dashboard/hotspots
```

Get predicted accident hotspots for today.

**Query Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| lat | float | No | Center latitude |
| lon | float | No | Center longitude |
| radius | float | No | Radius in km (default: 50) |

**Response:**
```json
{
  "hotspots": [
    {
      "location": "NH-48 Delhi-Jaipur",
      "lat": 28.4,
      "lon": 76.9,
      "road_type": "NH",
      "probability": 0.75,
      "accidents_5yr": 45,
      "nearest_ambulance": {
        "id": "A001",
        "eta_min": 8,
        "distance_km": 3.2
      },
      "nearest_hospital": {
        "name": "AIIMS Trauma Center",
        "eta_min": 15,
        "trauma_level": 1
      },
      "citizen_responders": 25
    }
  ]
}
```

---

### Dashboard Hazards

```http
GET /dashboard/hazards?status=validated
```

Get current hazard reports.

**Query Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| status | string | No | Filter: pending, validated, resolved |

**Response:**
```json
{
  "hazards": [
    {
      "id": "HR-20240101120000-1234",
      "description": "Big pothole on MG Road",
      "lat": 12.9733,
      "lon": 77.6097,
      "status": "validated",
      "hazard_type": "pothole",
      "validation_count": 3,
      "reported_at": "2024-01-01T12:00:00"
    }
  ]
}
```

---

### Dispatch Simulation

```http
POST /dispatch/simulate
```

Simulate emergency response to accident location.

**Request Body:**
```json
{
  "lat": 28.4,
  "lon": 76.9,
  "severity": "moderate"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| lat | float | Yes | Accident latitude |
| lon | float | Yes | Accident longitude |
| severity | string | No | low, moderate, high, critical |

**Response:**
```json
{
  "accident_location": {
    "lat": 28.4,
    "lon": 76.9
  },
  "severity": "moderate",
  "ambulance_eta_min": 8,
  "ambulance": {
    "id": "A001",
    "lat": 28.57,
    "lon": 77.2,
    "status": "available",
    "distance_km": 3.2
  },
  "hospital": {
    "name": "AIIMS Trauma Center",
    "lat": 28.5672,
    "lon": 77.21,
    "trauma_level": 1,
    "distance_km": 12.5,
    "eta_min": 15
  },
  "first_aid_instructions": [
    "1. Ensure scene safety before approaching",
    "2. Check victim responsiveness..."
  ],
  "green_corridor_recommended": true,
  "police_notified": true,
  "traffic_cleared": false
}
```

---

### Weather

```http
GET /weather?lat=28.6139&lon=77.2090
```

Get current weather for location.

**Query Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| lat | float | Yes | Latitude |
| lon | float | Yes | Longitude |

**Response:**
```json
{
  "temperature": 28.5,
  "humidity": 75,
  "precipitation_mm": 12.5,
  "wind_speed": 15.2,
  "condition": "rain",
  "weather_code": 61
}
```

**Weather Conditions:**
- `clear` - Clear sky
- `partly_cloudy` - Partly cloudy
- `fog` - Foggy
- `drizzle` - Light rain
- `rain` - Rain
- `heavy_rain` - Heavy rain
- `snow` - Snow
- `thunderstorm` - Thunderstorm

---

### Agents Status

```http
GET /agents/status
```

Get status of all AI agents.

**Response:**
```json
{
  "orchestrator": "active",
  "velocity": "active",
  "terrain": "active",
  "cognition": "active",
  "compliance": "active",
  "crowd": "active",
  "response": "active",
  "timestamp": "2024-01-01T12:00:00"
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error description"
}
```

**HTTP Status Codes:**
| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad Request - Invalid input |
| 404 | Not Found |
| 422 | Validation Error |
| 500 | Internal Server Error |

---

## Rate Limits

- General endpoints: 100 requests/minute
- Route prediction: 30 requests/minute (computationally expensive)
- Hazard reporting: 60 requests/minute

---

## Example Usage

### cURL Examples

**Predict Route:**
```bash
curl -X POST http://localhost:8000/predict/route \
  -H "Content-Type: application/json" \
  -d '{
    "start": "Delhi",
    "end": "Jaipur",
    "vehicle_type": "car"
  }'
```

**Assess Cognition:**
```bash
curl -X POST http://localhost:8000/assess/cognition \
  -H "Content-Type: application/json" \
  -d '{"reaction_time_ms": 350}'
```

**Report Hazard:**
```bash
curl -X POST http://localhost:8000/report/hazard \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Big pothole on MG Road",
    "reporter_phone": "+919999999999"
  }'
```

### Python Example

```python
import requests

# Predict route risk
response = requests.post(
    "http://localhost:8000/predict/route",
    json={
        "start": "Delhi",
        "end": "Jaipur",
        "vehicle_type": "car"
    }
)

data = response.json()
print(f"Risk Level: {data['risk_level']}")
print(f"Risk Score: {data['risk_score']}")
print(f"Alerts: {len(data['alerts'])}")
```

### JavaScript Example

```javascript
// Predict route risk
const response = await fetch('http://localhost:8000/predict/route', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    start: 'Delhi',
    end: 'Jaipur',
    vehicle_type: 'car'
  }),
});

const data = await response.json();
console.log(`Risk Level: ${data.risk_level}`);
console.log(`Risk Score: ${data.risk_score}`);
```

---

## External APIs Used

| API | Purpose | Authentication |
|-----|---------|----------------|
| OSRM | Routing & road data | None required |
| Open-Meteo | Weather data | None required |
| OpenStreetMap | Map tiles | None required |

---

## Support

For issues or questions:
- Check server health: `GET /health`
- View Swagger docs: `http://localhost:8000/docs`
- Run tests: `python test_api.py`
