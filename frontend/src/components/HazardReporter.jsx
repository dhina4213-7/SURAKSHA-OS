import { useState } from 'react'
import axios from 'axios'
import { AlertTriangle, Send, CheckCircle, Clock, MapPin, Users, Phone } from 'lucide-react'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export default function HazardReporter() {
  const [description, setDescription] = useState('')
  const [phone, setPhone] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const submitReport = async () => {
    if (!description.trim() || description.length < 5) {
      setError('Please enter a description (at least 5 characters)')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const response = await axios.post(`${API_BASE_URL}/report/hazard`, {
        description: description.trim(),
        reporter_phone: phone.trim() || undefined
      })
      
      setResult(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to submit report')
    } finally {
      setLoading(false)
    }
  }

  const demoReports = [
    "Big pothole on MG Road near Metro station",
    "Fallen tree blocking half of Anna Salai",
    "Oil spill on NH-48 after toll plaza",
    "Stray cattle near Hebbal flyover",
    "Water logging on OMR after heavy rain"
  ]

  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        {/* Header */}
        <div className="bg-gradient-to-r from-orange-500 to-red-500 px-6 py-4">
          <h2 className="text-xl font-bold text-white flex items-center">
            <AlertTriangle className="h-6 w-6 mr-2" />
            Crowdsourced Hazard Reporting
          </h2>
          <p className="text-orange-100 text-sm mt-1">
            Report road hazards to warn other drivers
          </p>
        </div>

        <div className="p-6">
          {/* Description Input */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Describe the hazard
            </label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="e.g., Big pothole on MG Road near the Metro station, very dangerous for two-wheelers"
              rows={4}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent resize-none"
              aria-label="Describe the road hazard in detail"
            />
          </div>

          {/* Phone Input */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Your Phone (optional)
            </label>
            <div className="relative">
              <Phone className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
              <input
                type="tel"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                placeholder="+91 XXXXX XXXXX"
                className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                aria-label="Enter your phone number (optional)"
              />
            </div>
          </div>

          {/* Error */}
          {error && (
            <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
              {error}
            </div>
          )}

          {/* Submit Button */}
          <button
            onClick={submitReport}
            disabled={loading}
            className="w-full bg-gradient-to-r from-orange-500 to-red-500 text-white py-3 rounded-lg font-semibold hover:from-orange-600 hover:to-red-600 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
            aria-label={loading ? "Submitting hazard report" : "Submit hazard report"}
          >
            {loading ? (
              <>
                <Clock className="h-5 w-5 mr-2 animate-spin" />
                Processing...
              </>
            ) : (
              <>
                <Send className="h-5 w-5 mr-2" />
                Report Hazard
              </>
            )}
          </button>

          {/* Quick Demo Buttons */}
          <div className="mt-6 pt-6 border-t border-gray-200">
            <p className="text-sm text-gray-500 mb-3">Quick Demo Reports:</p>
            <div className="flex flex-wrap gap-2">
              {demoReports.map((report, idx) => (
                <button
                  key={idx}
                  onClick={() => setDescription(report)}
                  className="px-3 py-1 text-sm bg-gray-100 hover:bg-gray-200 rounded-full text-gray-700 transition-colors"
                >
                  {report}
                </button>
              ))}
            </div>
          </div>

          {/* WhatsApp-style Response */}
          {result && (
            <div className="mt-6">
              <h3 className="text-sm font-medium text-gray-700 mb-3 flex items-center">
                <span className="w-2 h-2 bg-green-500 rounded-full mr-2"></span>
                System Response
              </h3>
              
              <div className="whatsapp-bubble">
                {/* WhatsApp-style header */}
                <div className="flex items-center mb-3 pb-2 border-b border-green-200">
                  <div className="w-8 h-8 bg-green-500 rounded-full flex items-center justify-center mr-2">
                    <AlertTriangle className="h-4 w-4 text-white" />
                  </div>
                  <div>
                    <p className="font-semibold text-gray-800">Suraksha OS</p>
                    <p className="text-xs text-gray-500">AI Road Safety</p>
                  </div>
                  <span className="ml-auto text-xs text-gray-400">{new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
                </div>

                {/* Message content */}
                <div className="whitespace-pre-line text-sm">
                  {result.message}
                </div>

                {/* Status badge */}
                <div className="mt-4 flex items-center justify-between">
                  <div className="flex items-center">
                    {result.validated ? (
                      <>
                        <CheckCircle className="h-5 w-5 text-green-600 mr-1" />
                        <span className="text-sm font-medium text-green-700">Validated</span>
                      </>
                    ) : (
                      <>
                        <Clock className="h-5 w-5 text-yellow-600 mr-1" />
                        <span className="text-sm font-medium text-yellow-700">Pending Confirmation</span>
                      </>
                    )}
                  </div>
                  
                  {result.validated && (
                    <div className="flex items-center text-sm text-green-700 bg-green-100 px-3 py-1 rounded-full">
                      <Users className="h-4 w-4 mr-1" />
                      {result.nearby_drivers_warned} drivers warned
                    </div>
                  )}
                </div>

                {/* Location info */}
                <div className="mt-3 pt-3 border-t border-green-200 flex items-center text-xs text-gray-600">
                  <MapPin className="h-3 w-3 mr-1" />
                  {result.location} ({result.lat.toFixed(4)}, {result.lon.toFixed(4)})
                </div>

                {/* Report ID */}
                <p className="mt-2 text-xs text-gray-400">
                  Report ID: {result.report_id}
                </p>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* How it works */}
      <div className="mt-6 bg-blue-50 rounded-xl p-4">
        <h3 className="font-semibold text-gray-800 mb-2">How Crowd Reporting Works:</h3>
        <ol className="text-sm text-gray-600 space-y-2">
          <li className="flex items-start">
            <span className="bg-blue-500 text-white rounded-full w-5 h-5 flex items-center justify-center text-xs mr-2 flex-shrink-0">1</span>
            <span>Submit hazard description with location</span>
          </li>
          <li className="flex items-start">
            <span className="bg-blue-500 text-white rounded-full w-5 h-5 flex items-center justify-center text-xs mr-2 flex-shrink-0">2</span>
            <span>AI extracts location and classifies hazard type</span>
          </li>
          <li className="flex items-start">
            <span className="bg-blue-500 text-white rounded-full w-5 h-5 flex items-center justify-center text-xs mr-2 flex-shrink-0">3</span>
            <span>System checks for other reports within 500m</span>
          </li>
          <li className="flex items-start">
            <span className="bg-blue-500 text-white rounded-full w-5 h-5 flex items-center justify-center text-xs mr-2 flex-shrink-0">4</span>
            <span>2+ reports = Validated & drivers warned instantly</span>
          </li>
        </ol>
      </div>
    </div>
  )
}
