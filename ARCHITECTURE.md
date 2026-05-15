# Suraksha OS - Architecture Documentation

System architecture and technical design decisions.

## Overview

Suraksha OS is a **multi-agent AI system** that predicts road safety risks using only software — no sensors, no hardware. It combines 7 specialized agents orchestrated through a LangGraph state machine.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         SURAKSHA OS                                   │
│                    Multi-Agent AI System                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │                     FRONTEND (React + Vite)                    │ │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────────┐ │ │
│  │  │RoutePlanner │ │CognitionTest│ │    HazardReporter       │ │ │
│  │  └─────────────┘ └─────────────┘ └─────────────────────────┘ │ │
│  │  ┌─────────────────────────────────────────────────────────┐ │ │
│  │  │                 RiskDashboard (Leaflet)                 │ │ │
│  │  └─────────────────────────────────────────────────────────┘ │ │
│  └────────────────────────────────────────────────────────────────┘ │
│                               │                                      │
│                               │ HTTP / REST API                     │
│                               ▼                                      │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │                     BACKEND (FastAPI)                          │ │
│  │                                                                │ │
│  │  ┌──────────────────────────────────────────────────────────┐  │ │
│  │  │              ORCHESTRATOR AGENT (LangGraph)             │  │ │
│  │  │  State Machine: RiskState → Parallel Agent Execution    │  │ │
│  │  └──────────────────────────────────────────────────────────┘  │ │
│  │                               │                               │ │
│  │          ┌────────────────────┼────────────────────┐          │ │
│  │          │                    │                    │          │ │
│  │  ┌───────▼──────┐   ┌────────▼────────┐  ┌──────▼──────┐   │ │
│  │  │   Velocity   │   │     Terrain     │  │  Cognition  │   │ │
│  │  │    Agent     │   │     Agent       │  │    Agent    │   │ │
│  │  └──────────────┘   └─────────────────┘  └─────────────┘   │ │
│  │                                                              │ │
│  │  ┌──────────────┐   ┌─────────────────┐  ┌──────────────┐   │ │
│  │  │  Compliance  │   │      Crowd      │  │   Response   │   │ │
│  │  │    Agent     │   │     Agent       │  │    Agent     │   │ │
│  │  └──────────────┘   └─────────────────┘  └──────────────┘   │ │
│  │                                                              │ │
│  └────────────────────────────────────────────────────────────────┘ │
│                               │                                      │
│         ┌─────────────────────┼─────────────────────┐               │
│         │                     │                     │               │
│  ┌──────▼──────┐    ┌────────▼────────┐   ┌───────▼──────┐       │
│  │    OSRM     │    │   Open-Meteo    │   │   SQLite DB    │       │
│  │   (Routing) │    │    (Weather)    │   │   (Data Store) │       │
│  └─────────────┘    └─────────────────┘   └──────────────┘       │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## Agent Details

### 1. Orchestrator Agent (The Brain)

**Purpose:** Coordinates all agents through LangGraph state machine

**Implementation:**
```python
class RiskState(TypedDict):
    location: Dict[str, float]
    destination: Optional[Dict[str, float]]
    road_type: str
    time_of_day: str
    weather: Dict[str, Any]
    risk_level: str
    risk_score: float
    active_agents: List[str]
    alerts: List[Dict]
    recommendations: List[str]
```

**Flow:**
1. Initialize state
2. Execute agents in parallel:
   - Velocity Agent
   - Terrain Agent
   - Cognition Agent
   - Compliance Agent
3. Compile results
4. Return final risk assessment

**Key Feature:** Falls back to sequential execution if LangGraph not installed

---

### 2. Predict Velocity Agent

**Purpose:** Calculate dynamic speed limits based on road, weather, time, and history

**Inputs:**
- Start/End coordinates
- Vehicle type (car/bike/truck)
- Departure time

**Algorithm:**
```
speed = base_limit × weather_factor × time_factor × accident_factor × vehicle_factor

Base Limits:
- motorway: 100 km/h
- trunk: 80 km/h
- primary: 60 km/h
- secondary: 50 km/h
- tertiary: 40 km/h
- residential: 30 km/h

Weather Factors:
- clear: 1.0
- rain: 0.7
- heavy_rain: 0.5
- fog: 0.5

Time Factors:
- morning: 1.0
- evening: 0.9
- night: 0.7
- late_night: 0.6

Accident Factor:
- Reduce 5% per historical accident (min 70%)
```

**External APIs:**
- OSRM for routing
- Open-Meteo for weather

---

### 3. Predict Terrain Agent

**Purpose:** Predict pothole formation probability

**Model:** Mock RandomForest (no training data needed)
```
Features: [rain_mm, traffic_volume, road_age, previous_potholes]
Weights: [0.4, 0.3, 0.2, 0.1]
Bias: 0.05

Probability = Σ(feature × weight) + bias
```

**Training Data (Mock):**
- `[0, 1000, 5, 2]` → 0.1 probability
- `[50, 2000, 10, 8]` → 0.6 probability  
- `[100, 3000, 15, 15]` → 0.9 probability

**Output:**
- Risk level (LOW/MEDIUM/HIGH)
- Days until critical
- Recommended action

---

### 4. Predict Cognition Agent

**Purpose:** Assess driver impairment risk

**Risk Calculation:**
```
Drunk Risk (0-100):
- Late night (22:00-03:00): +40
- Weekend night: +20
- Calendar events (party/wedding/drinks): +30
- Near bars: +10
- Alcohol consumed: +50

Reaction Time:
- <250ms: NORMAL (0 points)
- 250-350ms: SLIGHTLY IMPAIRED (+15)
- 350-500ms: IMPAIRED (+30)
- >500ms: SEVERELY IMPAIRED (+50)

Fatigue:
- <4h sleep: +40
- <6h sleep: +25
- <7h sleep: +10
```

**Total Risk = min(100, drunk_risk + reaction_risk + fatigue_risk)**

---

### 5. Predict Compliance Agent

**Purpose:** Predict traffic violations based on route context

**Risk Zones:**
```
School Zone + Morning (7-9 AM):
  → Triple-riding risk: 70%
  
Market Area + Evening (5-8 PM):
  → Triple-riding risk: 60%
  
Highway + Weekend:
  → Helmet compliance risk: 50%
```

---

### 6. Crowd Agent

**Purpose:** Process crowdsourced hazard reports with NLP

**NLP Pipeline:**
1. **Location Extraction:**
   - Mock NER for Indian cities
   - Dictionary lookup for known locations

2. **Hazard Classification (Zero-Shot):**
   ```
   Keyword matching for:
   - pothole: ["pothole", "hole", "crater", "bump"]
   - accident: ["accident", "crash", "collision"]
   - traffic_jam: ["jam", "congestion", "blocked"]
   - ... (9 hazard types total)
   ```

3. **Validation:**
   - Cross-check reports within 500m
   - 2+ reports = "validated"
   - <2 reports = "pending"

4. **Response Generation:**
   - WhatsApp-style formatted message
   - Emoji indicators
   - Driver warning count

---

### 7. Response Agent

**Purpose:** Emergency resource pre-positioning and dispatch simulation

**Hotspot Prediction:**
```
Probability = base_probability + weekend_bonus + time_bonus

Weekend + NH Road: +15%
Evening Peak (6-10 PM): +10%
Night (10 PM-6 AM): +20%
```

**Emergency Facilities (Mock Data):**
- Delhi: AIIMS, Safdarjung, RML
- Bangalore: Manipal, Fortis, Apollo
- Chennai: Apollo, Stanley
- Mumbai: KEM, Nair, Lilavati

**Dispatch Algorithm:**
1. Find nearest available ambulance
2. Calculate ETA based on distance × 3 min/km
3. Find nearest trauma hospital
4. Generate first aid instructions
5. Recommend green corridor if ETA > 10min

---

## Database Schema

### accident_history
```sql
CREATE TABLE accident_history (
    id INTEGER PRIMARY KEY,
    lat REAL NOT NULL,
    lon REAL NOT NULL,
    road_type TEXT NOT NULL,
    severity INTEGER NOT NULL,
    date DATETIME,
    cause TEXT NOT NULL,
    weather TEXT NOT NULL,
    time_of_day TEXT NOT NULL,
    road_name TEXT
);
```

### hazard_reports
```sql
CREATE TABLE hazard_reports (
    id INTEGER PRIMARY KEY,
    description TEXT NOT NULL,
    lat REAL,
    lon REAL,
    status TEXT DEFAULT 'pending',
    reported_at DATETIME,
    expires_at DATETIME,
    validation_count INTEGER DEFAULT 0,
    hazard_type TEXT,
    reporter_phone TEXT
);
```

### road_segments
```sql
CREATE TABLE road_segments (
    id INTEGER PRIMARY KEY,
    osm_id TEXT UNIQUE,
    road_name TEXT NOT NULL,
    road_class TEXT NOT NULL,
    accident_count_5yr INTEGER DEFAULT 0,
    pothole_risk_score REAL DEFAULT 0.0,
    speed_limit_default INTEGER DEFAULT 60,
    lat REAL,
    lon REAL
);
```

### user_trips
```sql
CREATE TABLE user_trips (
    id INTEGER PRIMARY KEY,
    user_id TEXT NOT NULL,
    start_lat REAL NOT NULL,
    start_lon REAL NOT NULL,
    end_lat REAL NOT NULL,
    end_lon REAL NOT NULL,
    risk_score REAL,
    completed BOOLEAN DEFAULT 0,
    created_at DATETIME
);
```

---

## API Design Decisions

### Why FastAPI?
- Automatic OpenAPI/Swagger documentation
- Async support for concurrent requests
- Pydantic validation
- Native Python type hints

### Why REST over GraphQL?
- Simpler for this use case
- Better caching
- Easier frontend integration
- Industry standard for geospatial APIs

### Endpoint Naming
```
POST /predict/route      - Predictions (verb + noun)
POST /assess/cognition   - Assessments
POST /report/hazard      - Actions
GET  /dashboard/hotspots - Resources
```

---

## Frontend Architecture

### Component Structure
```
src/
├── components/
│   ├── RoutePlanner.jsx      # Route input + results
│   ├── RiskDashboard.jsx     # Map + hotspot visualization
│   ├── CognitionTest.jsx     # Reaction time test
│   ├── HazardReporter.jsx    # WhatsApp-style reporting
│   └── LiveRiskTicker.jsx    # Marquee alerts
├── App.jsx                   # Tab navigation
├── main.jsx                  # Entry point
└── index.css                 # Tailwind + custom styles
```

### State Management
- **React useState** - Local component state
- **Axios** - API calls with automatic JSON parsing
- **No Redux/MobX** - Not needed for this scale

### UI Design Decisions
- **Tailwind CSS** - Utility-first, rapid development
- **Lucide React** - Clean, consistent icons
- **Leaflet + React-Leaflet** - Lightweight maps
- **Responsive** - Mobile-first with flex/grid

---

## Deployment Strategy

### Backend (Docker)
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
RUN python seed_data.py
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend (Vite Build)
```
npm run build → dist/
└── Vercel serves static files
```

### Options
1. **Docker Compose** (local): Both services with nginx
2. **Render.com** (backend): `render.yaml` included
3. **Vercel** (frontend): `vercel.json` included

---

## Key Technical Decisions

### Why SQLite?
- Zero configuration
- Sufficient for demo/scale
- Easy to migrate to PostgreSQL later
- File-based, portable

### Why No Real ML Models?
- **Constraint:** "mock training data, no external datasets"
- **Solution:** Rule-based with domain knowledge weights
- **Benefit:** Works offline, no model downloads

### Why No Real Sensors?
- **Constraint:** "zero hardware"
- **Solution:** Infer from:
  - Location → road type
  - Time → traffic patterns
  - Weather API → conditions
  - History → risk patterns

### Why LangGraph?
- State machine pattern fits multi-agent coordination
- Parallel execution built-in
- TypedDict for state validation
- Falls back to sequential if unavailable

---

## Performance Considerations

### Current
- Route prediction: ~2-5s (OSRM + weather API)
- Cognition test: <100ms (local calculation)
- Hazard report: ~500ms (NLP processing)
- Hotspot fetch: <100ms (cached in memory)

### Optimization Opportunities
1. **Redis** - Cache OSRM routes
2. **Background tasks** - Async API calls
3. **CDN** - Static frontend assets
4. **DB indexing** - Query optimization

---

## Security Considerations

### Implemented
- CORS configured for frontend
- Input validation via Pydantic
- SQL injection prevention (SQLAlchemy ORM)
- No API keys in code (env vars)

### Not Implemented (Production Needs)
- Rate limiting
- Authentication/authorization
- HTTPS enforcement
- Input sanitization
- API key management

---

## Testing Strategy

### Unit Tests
- `test_system.py` - Component tests
- `test_api.py` - Endpoint tests

### Manual Tests
1. Route prediction: Delhi→Jaipur
2. Cognition test: 350ms reaction
3. Hazard report: MG Road pothole
4. Dashboard: Hotspot visualization

### Load Testing
```bash
# Example with locust (not included)
locust -f locustfile.py --host=http://localhost:8000
```

---

## Future Enhancements

### Near-term
1. Real-time traffic integration (Google Maps API)
2. Push notifications for validated hazards
3. Driver mobile app (React Native)
4. ML model training with real accident data

### Long-term
1. V2X communication simulation
2. Autonomous vehicle integration
3. City-scale deployment
4. Insurance API integration

---

## Development Setup

```bash
# Clone
cd suraksha-os

# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python seed_data.py
uvicorn main:app --reload

# Frontend (new terminal)
cd frontend
npm install
npm run dev

# Test
cd ..
python test_system.py
python test_api.py
```

---

## Documentation

| File | Purpose |
|------|---------|
| `README.md` | Quick start, features, overview |
| `API.md` | Complete API reference |
| `ARCHITECTURE.md` | This file - technical design |
| `test_*.py` | Test scripts |

---

**Suraksha OS** - Zero Hardware, Pure Software, AI-Powered Road Safety
