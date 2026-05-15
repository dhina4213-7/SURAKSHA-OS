import { useState, Suspense, lazy } from 'react'
import { Shield, MapPin, AlertTriangle, Brain, Users, Activity } from 'lucide-react'
import RoutePlanner from './components/RoutePlanner'
import CognitionTest from './components/CognitionTest'
import HazardReporter from './components/HazardReporter'
import LiveRiskTicker from './components/LiveRiskTicker'

// Lazy load map component for performance
const RiskDashboard = lazy(() => import('./components/RiskDashboard'))

function App() {
  const [activeTab, setActiveTab] = useState('route')
  const [dashboardMode, setDashboardMode] = useState(false)

  const tabs = [
    { id: 'route', label: 'Route Planner', icon: MapPin },
    { id: 'cognition', label: 'Cognition Test', icon: Brain },
    { id: 'hazard', label: 'Report Hazard', icon: AlertTriangle },
  ]

  if (dashboardMode) {
    return (
      <div className="min-h-screen bg-gray-100">
        <LiveRiskTicker />
        <div className="flex h-screen">
          <Suspense fallback={<div className="flex-1 flex items-center justify-center text-gray-500">Loading dashboard...</div>}>
            <RiskDashboard onBack={() => setDashboardMode(false)} />
          </Suspense>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <LiveRiskTicker />
      
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <div className="bg-suraksha-blue p-2 rounded-lg">
                <Shield className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">Suraksha OS</h1>
                <p className="text-xs text-gray-500">AI Road Safety System</p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              <div className="hidden md:flex items-center space-x-2 text-sm text-gray-600">
                <Activity className="h-4 w-4 text-green-500" />
                <span>7 Agents Active</span>
              </div>
              <button
                onClick={() => setDashboardMode(true)}
                className="flex items-center space-x-2 bg-suraksha-dark text-white px-4 py-2 rounded-lg hover:bg-gray-800 transition-colors"
                aria-label="Open Authority Dashboard"
              >
                <Users className="h-4 w-4" />
                <span className="hidden sm:inline">Authority Dashboard</span>
                <span className="sm:hidden">Dashboard</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation */}
      <nav className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8">
            {tabs.map((tab) => {
              const Icon = tab.icon
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center space-x-2 py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                    activeTab === tab.id
                      ? 'border-suraksha-blue text-suraksha-blue'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                  aria-label={`Switch to ${tab.label}`}
                  role="tab"
                  aria-selected={activeTab === tab.id}
                >
                  <Icon className="h-4 w-4" />
                  <span>{tab.label}</span>
                </button>
              )
            })}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8" role="main">
        {activeTab === 'route' && <RoutePlanner />}
        {activeTab === 'cognition' && <CognitionTest />}
        {activeTab === 'hazard' && <HazardReporter />}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex flex-col md:flex-row justify-between items-center text-sm text-gray-500">
            <p>© 2024 Suraksha OS - Zero Hardware, Pure Software Safety</p>
            <div className="flex space-x-4 mt-2 md:mt-0">
              <span className="flex items-center">
                <span className="w-2 h-2 bg-green-500 rounded-full mr-2"></span>
                All Systems Operational
              </span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default App
