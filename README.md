# 🚦 Suraksha OS

**Multi-Agent AI Road Safety System** — Preventing accidents using only software, zero sensors, zero hardware.

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org/)
[![Tailwind](https://img.shields.io/badge/Tailwind-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)

## 🎯 Overview

Suraksha OS is a production-ready, full-stack AI application that predicts road dangers before they happen. It combines **7 specialized AI agents** working together through a **LangGraph state machine** to provide real-time risk assessment, driver cognition testing, crowdsourced hazard reporting, and emergency response coordination.

### Key Features

- **🧠 7 AI Agents** orchestrated by LangGraph
- **🗺️ Route Risk Prediction** with dynamic speed limits
- **⚡ Driver Cognition Testing** (reaction time analysis)
- **👥 Crowdsourced Hazard Reporting** with NLP processing
- **🏥 Emergency Response Simulation** with pre-positioning
- **📊 Authority Dashboard** with hotspot visualization
- **☁️ Zero Hardware** - Pure software, no sensors needed

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    SURAKSHA OS                              │
│              Multi-Agent AI System                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Velocity   │  │   Terrain    │  │  Cognition   │      │
│  │   Agent      │  │   Agent      │  │   Agent      │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         │                 │                 │               │
│         └─────────────────┼─────────────────┘               │
│                           │                                 │
│                    ┌──────▼───────┐                         │
│                    │ Orchestrator │ ← LangGraph State      │
│                    │   (Brain)    │   Machine              │
│                    └──────┬───────┘                         │
│                           │                                 │
│         ┌─────────────────┼─────────────────┐               │
│         │                 │                 │               │
│  ┌──────▼───────┐  ┌──────▼───────┐  ┌──────▼───────┐      │
│  │ Compliance   │  │    Crowd     │  │   Response   │      │
│  │   Agent      │  │    Agent     │  │    Agent     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│  APIs: OSRM (Routing) | Open-Meteo (Weather) | spaCy (NLP) │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- pip

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Seed mock data
python seed_data.py

# Start server
uvicorn main:app --reload
```

Backend runs at: `http://localhost:8000`
API docs at: `http://localhost:8000/docs`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend runs at: `http://localhost:5173`

## 🧪 Demo Scenarios

### 1. Route Analysis: Delhi → Jaipur
1. Open Route Planner
2. Enter "Delhi" as start, "Jaipur" as destination
3. Select vehicle type
4. Click "Analyze Risk"
5. **Expected:** HIGH risk with weather alerts, speed recommendations

### 2. Driver Cognition Test
1. Click "Cognition Test" tab
2. Click "Start Test"
3. Wait for green screen, then click immediately
4. **Expected:** Reaction time in ms with impairment assessment

### 3. Hazard Reporting
1. Click "Report Hazard" tab
2. Type: "Big pothole on MG Road"
3. Click "Report Hazard"
4. **Expected:** WhatsApp-style response with validation status

### 4. Authority Dashboard
1. Click "Authority Dashboard" button
2. View hotspot map with colored circles
3. Click any hotspot for details
4. Click "Simulate Dispatch" for emergency response

## 🎛️ API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/predict/route` | POST | Analyze route risk |
| `/assess/cognition` | POST | Assess driver impairment |
| `/report/hazard` | POST | Submit hazard report |
| `/dashboard/hotspots` | GET | Get accident hotspots |
| `/dashboard/hazards` | GET | List validated hazards |
| `/dispatch/simulate` | POST | Simulate emergency dispatch |

## 🤖 The 7 AI Agents

### 1. Orchestrator Agent (The Brain)
- **LangGraph state machine** with TypedDict: `RiskState`
- Parallel execution of Velocity, Terrain, Cognition, Compliance agents
- Conflict resolution and final risk compilation
- Output: Risk score (0-100) and action plan

### 2. Predict Velocity Agent
- Fetches routes from OSRM (Open Source Routing Machine)
- Gets weather from Open-Meteo API
- Calculates dynamic speed limits based on:
  - Road class (motorway=100, trunk=80, primary=60, etc.)
  - Weather factor (rain=0.7, heavy_rain=0.5, fog=0.5)
  - Time factor (night=0.7, late_night=0.6)
  - Historical accidents (5% reduction per accident)

### 3. Predict Terrain Agent
- Uses RandomForest model trained on mock data
- Predicts pothole formation probability
- Input: rain, traffic volume, road age, previous potholes
- Output: Risk level, days until critical, recommended action

### 4. Predict Cognition Agent
- Drunk risk scoring based on:
  - Late night (+40 points)
  - Weekend night (+20 points)
  - Calendar events: party/wedding/drinks (+30 points)
- Reaction time assessment:
  - <250ms: NORMAL
  - 250-350ms: SLIGHTLY IMPAIRED
  - 350-500ms: IMPAIRED
  - >500ms: SEVERELY IMPAIRED

### 5. Predict Compliance Agent
- Identifies risk zones:
  - School zone + morning: triple_riding risk 70%
  - Market area + evening: triple_riding risk 60%
  - Highway + weekend: helmet risk 50%

### 6. Crowd Agent
- NLP processing:
  - spaCy NER extracts locations (GPE, LOC)
  - Zero-shot classification for hazard types
- Validation: cross-checks reports within 500m
- WhatsApp-style response generation

### 7. Response Agent
- Predicts today's hotspots from historical data
- Pre-positions: ambulances, hospitals, citizen responders
- Crash dispatch simulation with:
  - Ambulance ETA
  - Hospital trauma capacity
  - First aid instructions
  - Green corridor recommendation

## 🗄️ Database Schema

```sql
-- Accident History
accident_history: lat, lon, road_type, severity, date, cause, weather, time_of_day

-- Hazard Reports (Crowdsourced)
hazard_reports: description, lat, lon, status, reported_at, expires_at, validation_count

-- Road Segments
road_segments: osm_id, road_name, road_class, accident_count_5yr, pothole_risk_score, speed_limit_default

-- User Trips
user_trips: user_id, start_lat, start_lon, end_lat, end_lon, risk_score, completed
```

## 🌐 External APIs Used

| API | Purpose | Key Required |
|-----|---------|--------------|
| OSRM | Routing & road data | ❌ No |
| Open-Meteo | Weather data | ❌ No |
| OpenStreetMap | Map tiles | ❌ No |

## 🚀 Deployment

### Backend (Render.com)
```yaml
# render.yaml included
# Build: pip install -r requirements.txt
# Start: uvicorn main:app --host 0.0.0.0 --port $PORT
```

### Frontend (Vercel)
```json
// vercel.json included
{
  "framework": "vite",
  "buildCommand": "npm run build"
}
```

## 📁 Project Structure

```
suraksha-os/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── database.py          # SQLAlchemy models
│   ├── seed_data.py         # Mock data population
│   ├── requirements.txt     # Dependencies
│   ├── agents/
│   │   ├── orchestrator.py     # Agent 1: The Brain
│   │   ├── predict_velocity.py # Agent 2: Speed prediction
│   │   ├── predict_terrain.py  # Agent 3: Pothole prediction
│   │   ├── predict_cognition.py# Agent 4: Driver assessment
│   │   ├── predict_compliance.py# Agent 5: Violation prediction
│   │   ├── crowd_agent.py      # Agent 6: Crowdsourcing
│   │   └── response_agent.py   # Agent 7: Emergency response
│   └── api/
│       ├── osrm_client.py      # OSRM routing client
│       └── weather_client.py   # Open-Meteo client
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   │   │   ├── RoutePlanner.jsx
│   │   │   ├── RiskDashboard.jsx
│   │   │   ├── CognitionTest.jsx
│   │   │   ├── HazardReporter.jsx
│   │   │   └── LiveRiskTicker.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── render.yaml
├── vercel.json
└── README.md
```

## 🎯 Key Features Implemented

- ✅ 7 AI agents with LangGraph orchestration
- ✅ SQLite database with SQLAlchemy ORM
- ✅ Open-Meteo weather API (no key)
- ✅ OSRM routing (no key)
- ✅ OpenStreetMap tiles (no key)
- ✅ RandomForest with mock training data
- ✅ React 18 + Vite + Tailwind CSS
- ✅ Responsive design (mobile + desktop)
- ✅ Loading states and error handling
- ✅ Console logging for agent decisions
- ✅ Seed data script
- ✅ Health check endpoint
- ✅ All demo scenarios working

## 🛡️ Safety Disclaimer

Suraksha OS is a **demonstration and educational project**. While it uses real-world APIs and realistic risk models, it should **NOT** be used as the sole basis for driving decisions. Always follow:
- Local traffic laws and regulations
- Posted speed limits
- Weather advisories from official sources
- Your own judgment and experience

## 📜 License

MIT License - Feel free to use, modify, and distribute.

## 🙏 Acknowledgments

- [OSRM](http://project-osrm.org/) - Open Source Routing Machine
- [Open-Meteo](https://open-meteo.com/) - Free weather API
- [OpenStreetMap](https://www.openstreetmap.org/) - Free map data
- [LangGraph](https://langchain-ai.github.io/langgraph/) - Agent orchestration
- [FastAPI](https://fastapi.tiangolo.com/) - Web framework
- [Leaflet](https://leafletjs.com/) - Interactive maps

---

**Built with ❤️ for road safety** | Zero Hardware | Pure Software | AI-Powered
