import { useState } from 'react'
import axios from 'axios'
import { 
  MapPin, 
  Navigation, 
  Car, 
  Bike, 
  Truck, 
  AlertTriangle, 
  CheckCircle, 
  Clock,
  CloudRain,
  Thermometer,
  Wind,
  Loader2
} from 'lucide-react'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export default function RoutePlanner() {
  const [start, setStart] = useState('')
  const [end, setEnd] = useState('')
  const [vehicleType, setVehicleType] = useState('car')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const vehicleOptions = [
    { id: 'car', label: 'Car', icon: Car },
    { id: 'bike', label: 'Bike', icon: Bike },
    { id: 'truck', label: 'Truck', icon: Truck },
  ]

  const analyzeRisk = async () => {
    if (!start || !end) {
      setError('Please enter both start and destination')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const response = await axios.post(`${API_BASE_URL}/predict/route`, {
        start,
        end,
        vehicle_type: vehicleType
      })
      
      setResult(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to analyze route')
    } finally {
      setLoading(false)
    }
  }

  const getRiskBadgeClass = (level) => {
    switch (level?.toUpperCase()) {
      case 'LOW': return 'bg-green-100 text-green-800 border-green-300'
      case 'MEDIUM': return 'bg-yellow-100 text-yellow-800 border-yellow-300'
      case 'HIGH': return 'bg-orange-100 text-orange-800 border-orange-300'
      case 'CRITICAL': return 'bg-red-100 text-red-800 border-red-300'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const getAlertIcon = (type) => {
    switch (type) {
      case 'velocity': return <Clock className="h-4 w-4" />
      case 'terrain': return <MapPin className="h-4 w-4" />
      case 'cognition': return <AlertTriangle className="h-4 w-4" />
      case 'compliance': return <CheckCircle className="h-4 w-4" />
      default: return <AlertTriangle className="h-4 w-4" />
    }
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      {/* Input Panel */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <Navigation className="h-5 w-5 mr-2 text-suraksha-blue" />
          Route Analysis
        </h2>

        <div className="space-y-4">
          {/* Start Location */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Start Location
            </label>
            <div className="relative">
              <MapPin className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
              <input
                type="text"
                value={start}
                onChange={(e) => setStart(e.target.value)}
                placeholder="e.g., Delhi"
                className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-suraksha-blue focus:border-transparent"
                aria-label="Enter starting location"
              />
            </div>
          </div>

          {/* Destination */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Destination
            </label>
            <div className="relative">
              <MapPin className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
              <input
                type="text"
                value={end}
                onChange={(e) => setEnd(e.target.value)}
                placeholder="e.g., Jaipur"
                className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-suraksha-blue focus:border-transparent"
                aria-label="Enter destination"
              />
            </div>
          </div>

          {/* Vehicle Type */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Vehicle Type
            </label>
            <div className="grid grid-cols-3 gap-3">
              {vehicleOptions.map((option) => {
                const Icon = option.icon
                return (
                  <button
                    key={option.id}
                    onClick={() => setVehicleType(option.id)}
                    className={`flex flex-col items-center p-3 border-2 rounded-lg transition-all ${
                      vehicleType === option.id
                        ? 'border-suraksha-blue bg-blue-50 text-suraksha-blue'
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                    aria-label={`Select ${option.label} as vehicle type`}
                    role="radio"
                    aria-checked={vehicleType === option.id}
                  >
                    <Icon className="h-6 w-6 mb-1" />
                    <span className="text-sm font-medium">{option.label}</span>
                  </button>
                )
              })}
            </div>
          </div>

          {/* Error Message */}
          {error && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
              {error}
            </div>
          )}

          {/* Analyze Button */}
          <button
            onClick={analyzeRisk}
            disabled={loading}
            className="w-full bg-suraksha-blue text-white py-3 rounded-lg font-semibold hover:bg-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
            aria-label={loading ? "Analyzing route risk" : "Analyze route risk"}
          >
            {loading ? (
              <>
                <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                Analyzing...
              </>
            ) : (
              <>
                <AlertTriangle className="h-5 w-5 mr-2" />
                Analyze Risk
              </>
            )}
          </button>
        </div>

        {/* Quick Demo Buttons */}
        <div className="mt-6 pt-6 border-t border-gray-200">
          <p className="text-sm text-gray-500 mb-3">Quick Demo Routes:</p>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => { setStart('Delhi'); setEnd('Jaipur'); }}
              className="px-3 py-1 text-sm bg-gray-100 hover:bg-gray-200 rounded-full text-gray-700 transition-colors"
              aria-label="Quick demo: Delhi to Jaipur route"
            >
              Delhi → Jaipur
            </button>
            <button
              onClick={() => { setStart('Bangalore'); setEnd('Chennai'); }}
              className="px-3 py-1 text-sm bg-gray-100 hover:bg-gray-200 rounded-full text-gray-700 transition-colors"
              aria-label="Quick demo: Bangalore to Chennai route"
            >
              Bangalore → Chennai
            </button>
            <button
              onClick={() => { setStart('Mumbai'); setEnd('Pune'); }}
              className="px-3 py-1 text-sm bg-gray-100 hover:bg-gray-200 rounded-full text-gray-700 transition-colors"
              aria-label="Quick demo: Mumbai to Pune route"
            >
              Mumbai → Pune
            </button>
          </div>
        </div>
      </div>

      {/* Results Panel */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
          Risk Assessment
        </h2>

        {!result && !loading && (
          <div className="flex flex-col items-center justify-center h-64 text-gray-400">
            <Navigation className="h-12 w-12 mb-4 opacity-50" />
            <p>Enter route details and click Analyze Risk</p>
          </div>
        )}

        {result && (
          <div className="space-y-6">
            {/* Risk Level Badge */}
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Overall Risk:</span>
              <span className={`px-4 py-2 rounded-lg font-bold border ${getRiskBadgeClass(result.risk_level)}`}>
                {result.risk_level} ({result.risk_score}/100)
              </span>
            </div>

            {/* Weather Info */}
            {result.weather && (
              <div className="p-4 bg-blue-50 rounded-lg">
                <h3 className="text-sm font-semibold text-gray-700 mb-2 flex items-center">
                  <CloudRain className="h-4 w-4 mr-1" />
                  Weather Conditions
                </h3>
                <div className="grid grid-cols-3 gap-4 text-sm">
                  <div className="flex items-center">
                    <Thermometer className="h-4 w-4 mr-1 text-orange-500" />
                    <span>{result.weather.temperature}°C</span>
                  </div>
                  <div className="flex items-center">
                    <CloudRain className="h-4 w-4 mr-1 text-blue-500" />
                    <span>{result.weather.precipitation_mm}mm</span>
                  </div>
                  <div className="flex items-center">
                    <Wind className="h-4 w-4 mr-1 text-gray-500" />
                    <span>{result.weather.wind_speed}km/h</span>
                  </div>
                </div>
                <p className="text-sm text-gray-600 mt-2 capitalize">
                  Condition: {result.weather.condition.replace('_', ' ')}
                </p>
              </div>
            )}

            {/* Alerts */}
            {result.alerts && result.alerts.length > 0 && (
              <div>
                <h3 className="text-sm font-semibold text-gray-700 mb-2 flex items-center">
                  <AlertTriangle className="h-4 w-4 mr-1 text-orange-500" />
                  Active Alerts ({result.alerts.length})
                </h3>
                <div className="space-y-2">
                  {result.alerts.map((alert, idx) => (
                    <div
                      key={idx}
                      className={`p-3 rounded-lg border-l-4 ${
                        alert.severity === 'HIGH' 
                          ? 'bg-red-50 border-red-500' 
                          : 'bg-yellow-50 border-yellow-500'
                      }`}
                    >
                      <div className="flex items-start">
                        <span className="mt-0.5 mr-2">{getAlertIcon(alert.type)}</span>
                        <div>
                          <p className="text-sm font-medium text-gray-800">{alert.message}</p>
                          <span className="text-xs text-gray-500 capitalize">{alert.type}</span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Recommendations */}
            {result.recommendations && result.recommendations.length > 0 && (
              <div>
                <h3 className="text-sm font-semibold text-gray-700 mb-2 flex items-center">
                  <CheckCircle className="h-4 w-4 mr-1 text-green-500" />
                  Recommendations
                </h3>
                <ul className="space-y-2">
                  {result.recommendations.map((rec, idx) => (
                    <li key={idx} className="flex items-start text-sm text-gray-600">
                      <span className="text-green-500 mr-2">•</span>
                      {rec}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Route Segments */}
            {result.segments && result.segments.length > 0 && (
              <div>
                <h3 className="text-sm font-semibold text-gray-700 mb-2">
                  Route Segments
                </h3>
                <div className="overflow-x-auto">
                  <table className="min-w-full text-sm">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-3 py-2 text-left font-medium text-gray-600">Road</th>
                        <th className="px-3 py-2 text-center font-medium text-gray-600">Speed</th>
                        <th className="px-3 py-2 text-left font-medium text-gray-600">Reason</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                      {result.segments.slice(0, 5).map((seg, idx) => (
                        <tr key={idx}>
                          <td className="px-3 py-2 text-gray-800">{seg.road_name}</td>
                          <td className="px-3 py-2 text-center">
                            <span className={`px-2 py-1 rounded text-xs font-medium ${
                              seg.recommended_speed < seg.base_limit * 0.7
                                ? 'bg-red-100 text-red-800'
                                : 'bg-green-100 text-green-800'
                            }`}>
                              {seg.recommended_speed} km/h
                            </span>
                          </td>
                          <td className="px-3 py-2 text-gray-600 text-xs">
                            {seg.reasons?.[0] || 'Standard limit'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                {result.segments.length > 5 && (
                  <p className="text-xs text-gray-500 mt-2">
                    + {result.segments.length - 5} more segments
                  </p>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
