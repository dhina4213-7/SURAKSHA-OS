import { useEffect, useState } from 'react'
import { AlertTriangle, CloudRain, Moon, Sun, Wind } from 'lucide-react'

export default function LiveRiskTicker() {
  const [currentAlert, setCurrentAlert] = useState(0)
  
  // Simulated real-time alerts
  const alerts = [
    {
      type: 'critical',
      icon: AlertTriangle,
      message: 'NH-48 Delhi-Jaipur: HIGH RISK - Rain + Night + 45 historical accidents',
      color: 'bg-red-600'
    },
    {
      type: 'weather',
      icon: CloudRain,
      message: 'Heavy rain forecast for Chennai - Reduce speeds on Anna Salai',
      color: 'bg-blue-600'
    },
    {
      type: 'time',
      icon: Moon,
      message: 'Late night driving alert: 40% higher risk on highways',
      color: 'bg-purple-600'
    },
    {
      type: 'road',
      icon: AlertTriangle,
      message: 'MG Road Bangalore: Pothole reported near Metro - Drive carefully',
      color: 'bg-orange-600'
    },
    {
      type: 'compliance',
      icon: Sun,
      message: 'School zone morning rush: Triple-riding violations peak at 7-9 AM',
      color: 'bg-yellow-600'
    }
  ]

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentAlert((prev) => (prev + 1) % alerts.length)
    }, 8000) // Rotate every 8 seconds

    return () => clearInterval(interval)
  }, [])

  const AlertIcon = alerts[currentAlert].icon

  return (
    <div className={`${alerts[currentAlert].color} text-white py-2 px-4 overflow-hidden`}>
      <div className="max-w-7xl mx-auto">
        <div className="flex items-center justify-center">
          <div className="flex items-center space-x-2 animate-pulse">
            <AlertIcon className="h-4 w-4" />
            <span className="text-sm font-medium truncate">
              {alerts[currentAlert].message}
            </span>
          </div>
          
          {/* Alert dots */}
          <div className="hidden sm:flex items-center ml-4 space-x-1">
            {alerts.map((_, idx) => (
              <button
                key={idx}
                onClick={() => setCurrentAlert(idx)}
                className={`w-2 h-2 rounded-full transition-all ${
                  idx === currentAlert ? 'bg-white' : 'bg-white/40'
                }`}
              />
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
