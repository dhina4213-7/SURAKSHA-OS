import { useState, useEffect, useCallback } from 'react'
import axios from 'axios'
import { Brain, Clock, RefreshCw, AlertTriangle, CheckCircle, XCircle } from 'lucide-react'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export default function CognitionTest() {
  const [testState, setTestState] = useState('idle') // idle, waiting, ready, completed
  const [startTime, setStartTime] = useState(null)
  const [reactionTime, setReactionTime] = useState(null)
  const [result, setResult] = useState(null)
  const [timeoutId, setTimeoutId] = useState(null)

  const startTest = () => {
    setTestState('waiting')
    setReactionTime(null)
    setResult(null)
    
    // Random delay between 2-5 seconds
    const delay = 2000 + Math.random() * 3000
    
    const id = setTimeout(() => {
      setTestState('ready')
      setStartTime(Date.now())
    }, delay)
    
    setTimeoutId(id)
  }

  const handleClick = useCallback(async () => {
    if (testState === 'waiting') {
      // Clicked too early
      clearTimeout(timeoutId)
      setTestState('idle')
      alert('Too early! Wait for the green screen.')
    } else if (testState === 'ready') {
      const endTime = Date.now()
      const time = endTime - startTime
      setReactionTime(time)
      setTestState('completed')
      
      // Send to API
      try {
        const response = await axios.post(`${API_BASE_URL}/assess/cognition`, {
          reaction_time_ms: time,
          sleep_hours: 7,
          alcohol_consumed: false
        })
        setResult(response.data)
      } catch (err) {
        // Calculate locally if API fails
        let riskLevel, riskScore, recommendation
        if (time < 250) {
          riskLevel = 'NORMAL'
          riskScore = 5
          recommendation = 'Fit to drive - Maintain standard safety precautions'
        } else if (time < 350) {
          riskLevel = 'SLIGHTLY IMPAIRED'
          riskScore = 25
          recommendation = 'CAUTION - Reduce speed, take frequent breaks, stay alert'
        } else if (time < 500) {
          riskLevel = 'IMPAIRED'
          riskScore = 50
          recommendation = 'HIGH RISK - Delay driving for 2+ hours, take rest'
        } else {
          riskLevel = 'SEVERELY IMPAIRED'
          riskScore = 80
          recommendation = 'DO NOT DRIVE - Arrange alternative transportation immediately'
        }
        
        setResult({
          reaction_time_ms: time,
          risk_level: riskLevel,
          risk_score: riskScore,
          recommendation,
          factors: [`Reaction time: ${time}ms (${riskLevel})`]
        })
      }
    }
  }, [testState, startTime, timeoutId])

  useEffect(() => {
    return () => {
      if (timeoutId) clearTimeout(timeoutId)
    }
  }, [timeoutId])

  const getStatusColor = (level) => {
    switch (level?.toUpperCase()) {
      case 'NORMAL': return 'text-green-600 bg-green-100 border-green-300'
      case 'SLIGHTLY IMPAIRED': return 'text-yellow-600 bg-yellow-100 border-yellow-300'
      case 'IMPAIRED': return 'text-orange-600 bg-orange-100 border-orange-300'
      case 'SEVERELY IMPAIRED': return 'text-red-600 bg-red-100 border-red-300'
      default: return 'text-gray-600 bg-gray-100 border-gray-300'
    }
  }

  const getStatusIcon = (level) => {
    switch (level?.toUpperCase()) {
      case 'NORMAL': return <CheckCircle className="h-6 w-6" />
      case 'SLIGHTLY IMPAIRED': return <AlertTriangle className="h-6 w-6" />
      case 'IMPAIRED':
      case 'SEVERELY IMPAIRED': return <XCircle className="h-6 w-6" />
      default: return <Clock className="h-6 w-6" />
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        {/* Header */}
        <div className="bg-gradient-to-r from-purple-600 to-blue-600 px-6 py-4">
          <h2 className="text-xl font-bold text-white flex items-center">
            <Brain className="h-6 w-6 mr-2" />
            Driver Cognition Test
          </h2>
          <p className="text-blue-100 text-sm mt-1">
            Test your reaction time to assess driving fitness
          </p>
        </div>

        <div className="p-6">
          {/* Instructions */}
          {testState === 'idle' && (
            <div className="text-center mb-6">
              <div className="bg-blue-50 rounded-lg p-4 mb-4">
                <h3 className="font-semibold text-gray-800 mb-2">How it works:</h3>
                <ol className="text-sm text-gray-600 space-y-2 text-left">
                  <li>1. Click "Start Test" to begin</li>
                  <li>2. Wait for the screen to turn <span className="text-green-600 font-semibold">GREEN</span></li>
                  <li>3. Click immediately when you see green</li>
                  <li>4. Your reaction time will be measured</li>
                </ol>
              </div>
              
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div className="p-3 bg-green-50 rounded-lg">
                  <p className="font-semibold text-green-800">&lt; 250ms</p>
                  <p className="text-green-600">Normal</p>
                </div>
                <div className="p-3 bg-yellow-50 rounded-lg">
                  <p className="font-semibold text-yellow-800">250-350ms</p>
                  <p className="text-yellow-600">Slightly Impaired</p>
                </div>
                <div className="p-3 bg-orange-50 rounded-lg">
                  <p className="font-semibold text-orange-800">350-500ms</p>
                  <p className="text-orange-600">Impaired</p>
                </div>
                <div className="p-3 bg-red-50 rounded-lg">
                  <p className="font-semibold text-red-800">&gt; 500ms</p>
                  <p className="text-red-600">Severely Impaired</p>
                </div>
              </div>
            </div>
          )}

          {/* Test Area */}
          <div
            onClick={testState !== 'idle' ? handleClick : undefined}
            className={`h-64 rounded-xl flex flex-col items-center justify-center cursor-pointer transition-all duration-150 ${
              testState === 'idle'
                ? 'bg-gray-100 border-2 border-dashed border-gray-300'
                : testState === 'waiting'
                ? 'bg-red-500 text-white'
                : testState === 'ready'
                ? 'bg-green-500 text-white'
                : 'bg-gray-50'
            }`}
            role="button"
            aria-label={testState === 'waiting' ? 'Wait for green, do not click yet' : testState === 'ready' ? 'Click now! Test is ready' : 'Reaction test area'}
            aria-live="polite"
            tabIndex={testState !== 'idle' ? 0 : -1}
            onKeyDown={(e) => {
              if ((e.key === 'Enter' || e.key === ' ') && testState !== 'idle') {
                e.preventDefault()
                handleClick()
              }
            }}
          >
            {testState === 'idle' && (
              <>
                <Brain className="h-12 w-12 text-gray-400 mb-2" />
                <p className="text-gray-500">Click Start Test when ready</p>
              </>
            )}
            
            {testState === 'waiting' && (
              <>
                <Clock className="h-12 w-12 mb-2 animate-pulse" />
                <p className="text-xl font-bold">Wait for GREEN...</p>
                <p className="text-sm opacity-75 mt-1">Don't click yet!</p>
              </>
            )}
            
            {testState === 'ready' && (
              <>
                <span className="text-5xl font-bold mb-2">CLICK NOW!</span>
                <p className="text-lg">Tap as fast as you can!</p>
              </>
            )}
            
            {testState === 'completed' && reactionTime && (
              <>
                <Clock className="h-12 w-12 text-suraksha-blue mb-2" />
                <p className="text-5xl font-bold text-gray-900">{reactionTime}ms</p>
                <p className="text-gray-500 mt-2">Your reaction time</p>
              </>
            )}
          </div>

          {/* Start/Retake Button */}
          <div className="mt-6 text-center">
            <button
              onClick={testState === 'completed' ? startTest : startTest}
              disabled={testState === 'waiting' || testState === 'ready'}
              className={`px-8 py-3 rounded-lg font-semibold transition-all ${
                testState === 'waiting' || testState === 'ready'
                  ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  : testState === 'completed'
                  ? 'bg-gray-200 text-gray-700 hover:bg-gray-300 flex items-center'
                  : 'bg-suraksha-blue text-white hover:bg-blue-600'
              }`}
              aria-label={testState === 'completed' ? 'Retake cognition test' : testState === 'idle' ? 'Start reaction time test' : 'Test in progress'}
            >
              {testState === 'completed' ? (
                <>
                  <RefreshCw className="h-5 w-5 mr-2" />
                  Retake Test
                </>
              ) : testState === 'idle' ? (
                'Start Test'
              ) : (
                'Test in Progress...'
              )}
            </button>
          </div>

          {/* Results Panel */}
          {testState === 'completed' && result && (
            <div className="mt-6 border-t border-gray-200 pt-6">
              <h3 className="font-semibold text-gray-900 mb-4">Assessment Result</h3>
              
              <div className={`p-4 rounded-lg border-2 ${getStatusColor(result.risk_level)}`}>
                <div className="flex items-center mb-2">
                  {getStatusIcon(result.risk_level)}
                  <span className="ml-2 text-lg font-bold">{result.risk_level}</span>
                </div>
                <p className="text-sm opacity-75 mb-3">
                  Risk Score: {result.risk_score}/100
                </p>
                <p className="font-medium">{result.recommendation}</p>
              </div>

              {result.factors && result.factors.length > 0 && (
                <div className="mt-4">
                  <h4 className="text-sm font-semibold text-gray-700 mb-2">Risk Factors:</h4>
                  <ul className="text-sm text-gray-600 space-y-1">
                    {result.factors.map((factor, idx) => (
                      <li key={idx} className="flex items-start">
                        <span className="text-gray-400 mr-2">•</span>
                        {factor}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
