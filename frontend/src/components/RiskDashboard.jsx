import { useEffect, useState } from 'react'
import axios from 'axios'
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet'
import { 
  ArrowLeft, 
  AlertTriangle, 
  MapPin, 
  Ambulance, 
  Hospital, 
  Users,
  Activity,
  Clock,
  Navigation
} from 'lucide-react'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export default function RiskDashboard({ onBack }) {
  const [hotspots, setHotspots] = useState([])
  const [hazards, setHazards] = useState([])
  const [selectedHotspot, setSelectedHotspot] = useState(null)
  const [dispatchResult, setDispatchResult] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchData()
    const interval = setInterval(fetchData, 30000) // Refresh every 30s
    return () => clearInterval(interval)
  }, [])

  const fetchData = async () => {
    try {
      const [hotspotsRes, hazardsRes] = await Promise.all([
        axios.get(`${API_BASE_URL}/dashboard/hotspots`),
        axios.get(`${API_BASE_URL}/dashboard/hazards`)
      ])
      
      setHotspots(hotspotsRes.data.hotspots)
      setHazards(hazardsRes.data.hazards.filter(h => h.status === 'validated'))
    } catch (err) {
      console.error('Dashboard data error:', err)
    } finally {
      setLoading(false)
    }
  }

  const simulateDispatch = async (hotspot) => {
    try {
      const response = await axios.post(`${API_BASE_URL}/dispatch/simulate`, {
        lat: hotspot.lat,
        lon: hotspot.lon,
        severity: hotspot.probability > 0.7 ? 'high' : 'moderate'
      })
      setDispatchResult(response.data)
      setSelectedHotspot(hotspot)
    } catch (err) {
      console.error('Dispatch simulation error:', err)
    }
  }

  const getHotspotColor = (probability) => {
    if (probability > 0.7) return '#DC2626'  // Red
    if (probability > 0.4) return '#F97316'  // Orange
    return '#FACC15'  // Yellow
  }

  const getRiskLabel = (probability) => {
    if (probability > 0.7) return 'CRITICAL'
    if (probability > 0.4) return 'HIGH'
    return 'MODERATE'
  }

  // Default center on India
  const defaultCenter = [20.5937, 78.9629]

  return (
    <div className="flex flex-col h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-suraksha-dark text-white p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <button
              onClick={onBack}
              className="flex items-center space-x-2 text-gray-300 hover:text-white transition-colors"
            >
              <ArrowLeft className="h-5 w-5" />
              <span>Back to App</span>
            </button>
            <div className="h-6 w-px bg-gray-600"></div>
            <div className="flex items-center space-x-2">
              <Activity className="h-5 w-5 text-green-400" />
              <span className="font-semibold">Authority Dashboard</span>
            </div>
          </div>
          
          <div className="flex items-center space-x-6 text-sm">
            <div className="flex items-center space-x-2">
              <span className="w-3 h-3 rounded-full bg-red-500"></span>
              <span>Critical ({hotspots.filter(h => h.probability > 0.7).length})</span>
            </div>
            <div className="flex items-center space-x-2">
              <span className="w-3 h-3 rounded-full bg-orange-500"></span>
              <span>High ({hotspots.filter(h => h.probability > 0.4 && h.probability <= 0.7).length})</span>
            </div>
            <div className="flex items-center space-x-2">
              <span className="w-3 h-3 rounded-full bg-yellow-500"></span>
              <span>Moderate ({hotspots.filter(h => h.probability <= 0.4).length})</span>
            </div>
          </div>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        {/* Map Section */}
        <div className="flex-1 relative">
          <MapContainer
            center={defaultCenter}
            zoom={5}
            style={{ height: '100%', width: '100%' }}
          >
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            
            {hotspots.map((hotspot, idx) => (
              <CircleMarker
                key={idx}
                center={[hotspot.lat, hotspot.lon]}
                radius={8 + hotspot.probability * 20}
                fillColor={getHotspotColor(hotspot.probability)}
                color="#fff"
                weight={2}
                fillOpacity={0.7}
              >
                <Popup>
                  <div className="p-2 min-w-[250px]">
                    <h3 className="font-bold text-gray-900">{hotspot.location}</h3>
                    <div className="mt-2 space-y-1 text-sm">
                      <p className="flex justify-between">
                        <span className="text-gray-600">Risk Level:</span>
                        <span className={`font-semibold ${
                          hotspot.probability > 0.7 ? 'text-red-600' :
                          hotspot.probability > 0.4 ? 'text-orange-600' : 'text-yellow-600'
                        }`}>
                          {getRiskLabel(hotspot.probability)}
                        </span>
                      </p>
                      <p className="flex justify-between">
                        <span className="text-gray-600">Probability:</span>
                        <span>{(hotspot.probability * 100).toFixed(1)}%</span>
                      </p>
                      <p className="flex justify-between">
                        <span className="text-gray-600">5Y Accidents:</span>
                        <span>{hotspot.accidents_5yr}</span>
                      </p>
                      <p className="flex justify-between">
                        <span className="text-gray-600">Nearest Ambulance:</span>
                        <span className="text-blue-600">{hotspot.nearest_ambulance?.id || 'N/A'}</span>
                      </p>
                      <p className="flex justify-between">
                        <span className="text-gray-600">Nearest Hospital:</span>
                        <span className="text-green-600">{hotspot.nearest_hospital?.name || 'N/A'}</span>
                      </p>
                      <p className="flex justify-between">
                        <span className="text-gray-600">Citizen Responders:</span>
                        <span className="text-purple-600">{hotspot.citizen_responders}</span>
                      </p>
                    </div>
                    <button
                      onClick={() => simulateDispatch(hotspot)}
                      className="mt-3 w-full bg-suraksha-blue text-white py-2 rounded-lg text-sm font-medium hover:bg-blue-600 transition-colors flex items-center justify-center"
                    >
                      <Navigation className="h-4 w-4 mr-1" />
                      Simulate Dispatch
                    </button>
                  </div>
                </Popup>
              </CircleMarker>
            ))}
          </MapContainer>
        </div>

        {/* Side Panel */}
        <div className="w-96 bg-white border-l border-gray-200 overflow-y-auto">
          {/* Dispatch Simulation Result */}
          {dispatchResult && (
            <div className="p-4 bg-blue-50 border-b border-blue-200">
              <h3 className="font-semibold text-blue-900 flex items-center mb-3">
                <Ambulance className="h-4 w-4 mr-2" />
                Dispatch Simulation
              </h3>
              
              <div className="space-y-2 text-sm">
                <div className="flex items-center justify-between">
                  <span className="text-gray-600">Ambulance ETA:</span>
                  <span className="font-bold text-orange-600">{dispatchResult.ambulance_eta_min} min</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-gray-600">Ambulance ID:</span>
                  <span className="font-medium">{dispatchResult.ambulance?.id}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-gray-600">Hospital:</span>
                  <span className="font-medium text-blue-600">{dispatchResult.hospital?.name}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-gray-600">Green Corridor:</span>
                  <span className={`font-medium ${dispatchResult.green_corridor_recommended ? 'text-green-600' : 'text-gray-500'}`}>
                    {dispatchResult.green_corridor_recommended ? 'Recommended' : 'Not Needed'}
                  </span>
                </div>
              </div>

              <div className="mt-3 pt-3 border-t border-blue-200">
                <h4 className="font-medium text-blue-900 mb-2 flex items-center">
                  <Hospital className="h-4 w-4 mr-1" />
                  First Aid Instructions
                </h4>
                <ul className="text-xs text-gray-700 space-y-1 max-h-32 overflow-y-auto">
                  {dispatchResult.first_aid_instructions.slice(0, 5).map((instruction, idx) => (
                    <li key={idx} className="flex items-start">
                      <span className="text-blue-500 mr-1">•</span>
                      {instruction}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          )}

          {/* Validated Hazards */}
          <div className="p-4">
            <h3 className="font-semibold text-gray-900 flex items-center mb-4">
              <AlertTriangle className="h-5 w-5 mr-2 text-orange-500" />
              Validated Hazards
            </h3>

            {loading ? (
              <div className="text-center py-8 text-gray-500">
                <Activity className="h-8 w-8 mx-auto mb-2 animate-spin" />
                Loading...
              </div>
            ) : hazards.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                <CheckCircle className="h-8 w-8 mx-auto mb-2 text-green-500" />
                <p>No validated hazards at this time</p>
              </div>
            ) : (
              <div className="space-y-3">
                {hazards.map((hazard, idx) => (
                  <div
                    key={idx}
                    className="p-3 bg-gray-50 rounded-lg border border-gray-200"
                  >
                    <div className="flex items-start justify-between">
                      <div>
                        <span className={`inline-block px-2 py-1 text-xs font-medium rounded mb-2 ${
                          hazard.hazard_type === 'pothole' ? 'bg-orange-100 text-orange-800' :
                          hazard.hazard_type === 'accident' ? 'bg-red-100 text-red-800' :
                          'bg-blue-100 text-blue-800'
                        }`}>
                          {hazard.hazard_type?.replace('_', ' ') || 'Unknown'}
                        </span>
                        <p className="text-sm text-gray-800 line-clamp-2">{hazard.description}</p>
                      </div>
                    </div>
                    <div className="mt-2 flex items-center justify-between text-xs text-gray-500">
                      <span className="flex items-center">
                        <MapPin className="h-3 w-3 mr-1" />
                        {hazard.lat?.toFixed(2)}, {hazard.lon?.toFixed(2)}
                      </span>
                      <span className="flex items-center">
                        <Users className="h-3 w-3 mr-1" />
                        {hazard.validation_count} confirmations
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Stats Summary */}
          <div className="p-4 border-t border-gray-200">
            <h3 className="font-semibold text-gray-900 mb-3">System Overview</h3>
            <div className="grid grid-cols-2 gap-3">
              <div className="p-3 bg-blue-50 rounded-lg text-center">
                <p className="text-2xl font-bold text-blue-600">{hotspots.length}</p>
                <p className="text-xs text-gray-600">Hotspots Today</p>
              </div>
              <div className="p-3 bg-green-50 rounded-lg text-center">
                <p className="text-2xl font-bold text-green-600">{hazards.length}</p>
                <p className="text-xs text-gray-600">Active Hazards</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
