import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useAuthStore } from '../store/authStore'
import { weatherAPI } from '../services/api'
import { Cloud, Thermometer, Droplets, Wind, AlertTriangle, Loader2, Sun, CloudRain } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import toast from 'react-hot-toast'
import ReactMarkdown from 'react-markdown'

export default function WeatherPage() {
  const { t } = useTranslation()
  const farmer  = useAuthStore(s => s.farmer)
  const [data, setData]     = useState(null)
  const [loading, setLoading] = useState(true)
  const [location, setLocation] = useState(
    farmer?.location?.district
      ? `${farmer.location.district}, ${farmer.location.state}`
      : 'Delhi'
  )
  const [searchInput, setSearchInput] = useState(location)

  const fetchWeather = async (loc) => {
    setLoading(true)
    try {
      const { data: res } = await weatherAPI.getCurrent(null, null, loc)
      setData(res)
    } catch {
      toast.error('Weather fetch failed')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchWeather(location) }, [])

  const search = (e) => {
    e.preventDefault()
    setLocation(searchInput)
    fetchWeather(searchInput)
  }

  const weather  = data?.data || {}
  const forecast = weather.forecast_7days || []

  const chartData = forecast.map(d => ({
    day: d.day?.slice(0,3),
    max: d.temp_max,
    min: d.temp_min,
    rain: d.rainfall_mm,
  }))

  return (
    <div className="space-y-6 max-w-4xl mx-auto animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <Cloud className="text-blue-400" size={24} /> {t('weather.title')}
        </h1>
        <p className="text-gray-400 text-sm mt-1">{t('weather.subtitle')}</p>
      </div>

      {/* Search */}
      <form onSubmit={search} className="flex gap-2">
        <input
          value={searchInput}
          onChange={e => setSearchInput(e.target.value)}
          placeholder="Search location (e.g. Bhubaneswar, Odisha)"
          className="input-field flex-1" />
        <button type="submit" className="btn-primary px-5">Search</button>
      </form>

      {loading ? (
        <div className="flex items-center justify-center h-48">
          <Loader2 className="animate-spin text-blue-400" size={32} />
        </div>
      ) : (
        <>
          {/* Current weather */}
          <div className="card">
            <div className="flex items-start justify-between flex-wrap gap-4">
              <div>
                <p className="text-xs text-gray-500 mb-1">📍 {weather.location || location}</p>
                <p className="text-5xl font-bold text-white">{weather.temperature_c}°C</p>
                <p className="text-gray-300 mt-1 capitalize">{weather.description}</p>
                <p className="text-xs text-gray-500">{t('weather.feels_like')}: {weather.feels_like_c}°C</p>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="flex items-center gap-2 text-sm">
                  <Droplets size={16} className="text-blue-400" />
                  <div>
                    <p className="text-xs text-gray-500">{t('weather.humidity')}</p>
                    <p className="font-semibold text-white">{weather.humidity_percent}%</p>
                  </div>
                </div>
                <div className="flex items-center gap-2 text-sm">
                  <Wind size={16} className="text-gray-400" />
                  <div>
                    <p className="text-xs text-gray-500">{t('weather.wind')}</p>
                    <p className="font-semibold text-white">{weather.wind_speed_kmh} km/h</p>
                  </div>
                </div>
                <div className="flex items-center gap-2 text-sm">
                  <CloudRain size={16} className="text-blue-300" />
                  <div>
                    <p className="text-xs text-gray-500">{t('weather.rainfall')}</p>
                    <p className="font-semibold text-white">{weather.rainfall_mm ?? 0} mm</p>
                  </div>
                </div>
                <div className="flex items-center gap-2 text-sm">
                  <Thermometer size={16} className="text-orange-400" />
                  <div>
                    <p className="text-xs text-gray-500">Pressure</p>
                    <p className="font-semibold text-white">{weather.pressure_hpa} hPa</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Mock badge */}
            {weather.is_mock && (
              <p className="text-xs text-amber-500 mt-3">⚠️ Demo weather data (add OpenWeather API key for live data)</p>
            )}
          </div>

          {/* Alerts */}
          {weather.alerts?.length > 0 && (
            <div className="space-y-2">
              {weather.alerts.map((a, i) => (
                <div key={i} className="flex items-center gap-3 bg-amber-950/40 border border-amber-800/40 rounded-xl px-4 py-3">
                  <AlertTriangle size={14} className="text-amber-400 flex-shrink-0" />
                  <span className="text-sm text-amber-200">{a}</span>
                </div>
              ))}
            </div>
          )}

          {/* 7-day chart */}
          {chartData.length > 0 && (
            <div className="card">
              <h3 className="text-sm font-semibold text-white mb-4">7-Day Forecast</h3>
              <ResponsiveContainer width="100%" height={200}>
                <BarChart data={chartData} barGap={2}>
                  <XAxis dataKey="day" tick={{ fill: '#6b7280', fontSize: 12 }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fill: '#6b7280', fontSize: 12 }} axisLine={false} tickLine={false} />
                  <Tooltip contentStyle={{ background: '#111827', border: '1px solid #374151', borderRadius: 8, color: '#f9fafb' }} />
                  <Bar dataKey="max" name="Max °C" fill="#f97316" radius={[4,4,0,0]} />
                  <Bar dataKey="min" name="Min °C" fill="#3b82f6" radius={[4,4,0,0]} />
                  <Bar dataKey="rain" name="Rain mm" fill="#06b6d4" radius={[4,4,0,0]} />
                </BarChart>
              </ResponsiveContainer>
              {/* Day forecast cards */}
              <div className="grid grid-cols-4 sm:grid-cols-7 gap-2 mt-4">
                {forecast.map((d, i) => (
                  <div key={i} className="bg-gray-800 rounded-xl p-2 text-center">
                    <p className="text-xs text-gray-500">{d.day?.slice(0,3)}</p>
                    <p className="text-xs font-semibold text-white mt-1">{d.temp_max}°</p>
                    <p className="text-xs text-gray-500">{d.temp_min}°</p>
                    {d.rainfall_mm > 0 && <p className="text-[10px] text-blue-400 mt-1">🌧 {d.rainfall_mm}mm</p>}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* AI Advisory */}
          {data?.response && (
            <div className="card">
              <h3 className="text-sm font-semibold text-white mb-3 flex items-center gap-2">
                🤖 AI Farming Advisory
              </h3>
              <div className="prose prose-invert prose-sm max-w-none">
                <ReactMarkdown>{data.response}</ReactMarkdown>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}
