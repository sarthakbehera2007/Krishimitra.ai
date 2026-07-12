import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useAuthStore } from '../store/authStore'
import { farmerAPI } from '../services/api'
import {
  Cloud, TrendingUp, FileText, MessageCircle,
  Microscope, FlaskConical, BarChart3, Sprout,
  Thermometer, Droplets, Wind, AlertTriangle, Loader2
} from 'lucide-react'
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import toast from 'react-hot-toast'

const QUICK_ACTIONS = [
  { label: 'Ask AI', to: '/chat',    icon: MessageCircle, color: 'bg-primary-600' },
  { label: 'Disease', to: '/disease', icon: Microscope,   color: 'bg-red-700' },
  { label: 'Crops',   to: '/crops',   icon: Sprout,       color: 'bg-emerald-700' },
  { label: 'Market',  to: '/market',  icon: BarChart3,    color: 'bg-amber-700' },
  { label: 'Soil',    to: '/soil',    icon: FlaskConical, color: 'bg-orange-700' },
  { label: 'Schemes', to: '/schemes', icon: FileText,     color: 'bg-blue-700' },
]

function StatCard({ icon: Icon, label, value, sub, color = 'text-primary-400' }) {
  return (
    <div className="card flex items-start gap-4">
      <div className={`p-2.5 rounded-xl bg-gray-800 ${color}`}>
        <Icon size={20} />
      </div>
      <div>
        <p className="text-xs text-gray-500">{label}</p>
        <p className="text-xl font-bold text-white mt-0.5">{value}</p>
        {sub && <p className="text-xs text-gray-500 mt-0.5">{sub}</p>}
      </div>
    </div>
  )
}

export default function DashboardPage() {
  const { t } = useTranslation()
  const farmer = useAuthStore(s => s.farmer)
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  const hour = new Date().getHours()
  const timeGreet = hour < 12 ? 'Good Morning' : hour < 17 ? 'Good Afternoon' : 'Good Evening'

  useEffect(() => {
    farmerAPI.getDashboard()
      .then(r => setData(r.data))
      .catch(() => toast.error('Could not load dashboard'))
      .finally(() => setLoading(false))
  }, [])

  const weather  = data?.weather?.data  || {}
  const market   = data?.market?.data   || {}
  const schemes  = data?.schemes?.data  || {}

  const forecastChart = (weather.forecast_7days || []).map(d => ({
    day: d.day?.slice(0, 3),
    max: d.temp_max,
    min: d.temp_min,
    rain: d.rainfall_mm,
  }))

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Greeting */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">
            {timeGreet}, <span className="text-primary-400">{farmer?.name?.split(' ')[0] || 'Farmer'}</span>! 🌾
          </h1>
          <p className="text-gray-400 text-sm mt-1">
            {farmer?.location?.district}, {farmer?.location?.state} · {farmer?.total_land_hectares} ha
          </p>
        </div>
        <div className="hidden sm:flex items-center gap-2 bg-blue-950/60 border border-blue-900/40 rounded-xl px-4 py-2">
          <span className="text-xs text-blue-400 font-medium">⚡ IBM Granite 4.0</span>
        </div>
      </div>

      {/* Quick Actions */}
      <div>
        <h2 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">Quick Actions</h2>
        <div className="grid grid-cols-3 sm:grid-cols-6 gap-3">
          {QUICK_ACTIONS.map(a => (
            <Link key={a.to} to={a.to}
              className="flex flex-col items-center gap-2 p-4 rounded-xl bg-gray-900 border border-gray-800 hover:border-gray-600 transition-all group">
              <div className={`p-2.5 rounded-xl ${a.color} group-hover:scale-110 transition-transform`}>
                <a.icon size={18} className="text-white" />
              </div>
              <span className="text-xs text-gray-400 group-hover:text-white">{a.label}</span>
            </Link>
          ))}
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
        <div className="card">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-white">Today's Focus</h3>
            <span className="badge-blue">AI recommended</span>
          </div>
          <p className="text-sm text-gray-400 leading-relaxed">
            {weather.description ? `Current conditions suggest ${weather.description.toLowerCase()} with ${weather.humidity_percent ? `${weather.humidity_percent}% humidity` : 'stable air conditions'}.` : 'Use the AI assistant for a quick crop or irrigation check.'}
          </p>
        </div>
        <div className="card">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-white">Smart Tips</h3>
            <span className="badge-green">Live</span>
          </div>
          <ul className="space-y-2 text-sm text-gray-400">
            <li>• Check pest pressure before spraying.</li>
            <li>• Review irrigation timing after midday heat.</li>
            <li>• Compare market rates before harvesting.</li>
          </ul>
        </div>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-40">
          <Loader2 className="animate-spin text-primary-400" size={32} />
        </div>
      ) : (
        <>
          {/* Stats row */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard icon={Thermometer} label="Temperature"
              value={weather.temperature_c ? `${weather.temperature_c}°C` : '--'}
              sub={weather.description} color="text-orange-400" />
            <StatCard icon={Droplets} label="Humidity"
              value={weather.humidity_percent ? `${weather.humidity_percent}%` : '--'}
              sub="Relative humidity" color="text-blue-400" />
            <StatCard icon={TrendingUp} label="Market Price"
              value={market.prices?.modal_price_inr_quintal ? `₹${market.prices.modal_price_inr_quintal}/q` : '--'}
              sub={`${market.crop || 'Your crop'} modal price`} color="text-amber-400" />
            <StatCard icon={FileText} label="Eligible Schemes"
              value={schemes.total_eligible ?? '--'}
              sub={schemes.total_benefit_inr || 'Government benefits'} color="text-primary-400" />
          </div>

          {/* Weather alerts */}
          {weather.alerts?.length > 0 && (
            <div className="space-y-2">
              {weather.alerts.map((alert, i) => (
                <div key={i} className="flex items-center gap-3 bg-amber-950/50 border border-amber-800/50 rounded-xl px-4 py-3">
                  <AlertTriangle size={16} className="text-amber-400 flex-shrink-0" />
                  <span className="text-sm text-amber-200">{alert}</span>
                </div>
              ))}
            </div>
          )}

          {/* 7-day forecast chart */}
          {forecastChart.length > 0 && (
            <div className="card">
              <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
                <Cloud size={16} className="text-blue-400" /> 7-Day Weather Forecast
              </h3>
              <ResponsiveContainer width="100%" height={180}>
                <AreaChart data={forecastChart}>
                  <defs>
                    <linearGradient id="maxGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#f97316" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#f97316" stopOpacity={0} />
                    </linearGradient>
                    <linearGradient id="rainGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <XAxis dataKey="day" tick={{ fill: '#6b7280', fontSize: 12 }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fill: '#6b7280', fontSize: 12 }} axisLine={false} tickLine={false} />
                  <Tooltip contentStyle={{ background: '#111827', border: '1px solid #374151', borderRadius: 8, color: '#f9fafb' }} />
                  <Area type="monotone" dataKey="max" stroke="#f97316" fill="url(#maxGrad)" strokeWidth={2} name="Max °C" />
                  <Area type="monotone" dataKey="rain" stroke="#3b82f6" fill="url(#rainGrad)" strokeWidth={2} name="Rain mm" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          )}

          {/* Bottom row: AI advisory */}
          {data?.weather?.response && (
            <div className="card">
              <h3 className="text-sm font-semibold text-white mb-3 flex items-center gap-2">
                🤖 AI Farming Advisory — Today
              </h3>
              <p className="text-sm text-gray-300 leading-relaxed whitespace-pre-wrap line-clamp-6">
                {data.weather.response}
              </p>
              <Link to="/chat" className="inline-flex items-center gap-1 text-xs text-primary-400 hover:text-primary-300 mt-3">
                Ask more questions →
              </Link>
            </div>
          )}
        </>
      )}
    </div>
  )
}
