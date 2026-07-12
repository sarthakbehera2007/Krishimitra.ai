import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { cropsAPI } from '../services/api'
import { Sprout, Loader2, TrendingUp, Clock, Droplets } from 'lucide-react'
import toast from 'react-hot-toast'
import ReactMarkdown from 'react-markdown'
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer, Tooltip } from 'recharts'

const SEASONS    = ['kharif','rabi','zaid']
const SOIL_TYPES = ['alluvial','black','red','laterite','desert','mountain','saline','peaty']

export default function CropsPage() {
  const { t } = useTranslation()
  const [loading, setLoading] = useState(false)
  const [result, setResult]   = useState(null)
  const [form, setForm] = useState({
    soil_type: 'alluvial', soil_ph: 6.5, nitrogen_kg_ha: 240,
    phosphorus_kg_ha: 25, potassium_kg_ha: 205, rainfall_mm: 800,
    temperature_c: 28, season: 'kharif', irrigation_available: false,
  })

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }))

  const submit = async () => {
    setLoading(true)
    try {
      const { data } = await cropsAPI.recommend(form)
      setResult(data)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Recommendation failed')
    } finally {
      setLoading(false)
    }
  }

  const topCrops = result?.data?.top_crops || []
  const radarData = topCrops.slice(0, 5).map(c => ({
    crop: c.crop_name,
    score: c.suitability_score,
  }))

  return (
    <div className="space-y-6 max-w-4xl mx-auto animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <Sprout className="text-primary-400" size={24} /> {t('crops.title')}
        </h1>
        <p className="text-gray-400 text-sm mt-1">{t('crops.subtitle')}</p>
      </div>

      <div className="card space-y-5">
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
          {/* Season */}
          <div>
            <label className="block text-xs text-gray-400 mb-1">{t('crops.season')}</label>
            <select className="input-field" value={form.season} onChange={e => set('season', e.target.value)}>
              {SEASONS.map(s => <option key={s} value={s}>{s.charAt(0).toUpperCase()+s.slice(1)}</option>)}
            </select>
          </div>
          {/* Soil type */}
          <div>
            <label className="block text-xs text-gray-400 mb-1">{t('crops.soil_type')}</label>
            <select className="input-field" value={form.soil_type} onChange={e => set('soil_type', e.target.value)}>
              {SOIL_TYPES.map(s => <option key={s} value={s}>{s.charAt(0).toUpperCase()+s.slice(1)}</option>)}
            </select>
          </div>
          {/* pH */}
          <div>
            <label className="block text-xs text-gray-400 mb-1">{t('crops.ph')} ({form.soil_ph})</label>
            <input type="range" min="4" max="9" step="0.1" value={form.soil_ph}
              onChange={e => set('soil_ph', parseFloat(e.target.value))}
              className="w-full accent-primary-500" />
          </div>
          {/* Rainfall */}
          <div>
            <label className="block text-xs text-gray-400 mb-1">Rainfall (mm)</label>
            <input type="number" className="input-field" value={form.rainfall_mm}
              onChange={e => set('rainfall_mm', parseFloat(e.target.value))} />
          </div>
          {/* Temperature */}
          <div>
            <label className="block text-xs text-gray-400 mb-1">Temp (°C)</label>
            <input type="number" className="input-field" value={form.temperature_c}
              onChange={e => set('temperature_c', parseFloat(e.target.value))} />
          </div>
          {/* NPK */}
          <div>
            <label className="block text-xs text-gray-400 mb-1">N (kg/ha)</label>
            <input type="number" className="input-field" value={form.nitrogen_kg_ha}
              onChange={e => set('nitrogen_kg_ha', parseFloat(e.target.value))} />
          </div>
          <div>
            <label className="block text-xs text-gray-400 mb-1">P (kg/ha)</label>
            <input type="number" className="input-field" value={form.phosphorus_kg_ha}
              onChange={e => set('phosphorus_kg_ha', parseFloat(e.target.value))} />
          </div>
          <div>
            <label className="block text-xs text-gray-400 mb-1">K (kg/ha)</label>
            <input type="number" className="input-field" value={form.potassium_kg_ha}
              onChange={e => set('potassium_kg_ha', parseFloat(e.target.value))} />
          </div>
        </div>
        {/* Irrigation */}
        <label className="flex items-center gap-3 cursor-pointer">
          <input type="checkbox" className="accent-primary-500 h-4 w-4"
            checked={form.irrigation_available}
            onChange={e => set('irrigation_available', e.target.checked)} />
          <span className="text-sm text-gray-300">{t('crops.irrigation')} (Drip/Canal/Borewell)</span>
        </label>

        <button onClick={submit} disabled={loading}
          className="btn-primary flex items-center justify-center gap-2 w-full py-2.5">
          {loading ? <Loader2 size={16} className="animate-spin" /> : <Sprout size={16} />}
          {loading ? 'IBM Granite 4.0 analyzing...' : t('crops.get_reco')}
        </button>
      </div>

      {/* Results */}
      {result && (
        <div className="space-y-5 animate-fade-in">
          {/* Best crop banner */}
          {result.data?.best_crop && (
            <div className="bg-primary-900/30 border border-primary-700/50 rounded-xl px-5 py-4">
              <p className="text-xs text-primary-400 font-medium mb-1">🏆 Best Crop Recommendation</p>
              <p className="text-2xl font-bold text-white">{result.data.best_crop}</p>
              <p className="text-sm text-gray-300 mt-1">{result.data.overall_recommendation}</p>
              {result.data.season_calendar && (
                <p className="text-xs text-gray-400 mt-2">📅 {result.data.season_calendar}</p>
              )}
            </div>
          )}

          {/* Radar chart */}
          {radarData.length > 0 && (
            <div className="card">
              <h3 className="text-sm font-semibold text-white mb-4">Suitability Comparison</h3>
              <ResponsiveContainer width="100%" height={220}>
                <RadarChart data={radarData}>
                  <PolarGrid stroke="#374151" />
                  <PolarAngleAxis dataKey="crop" tick={{ fill: '#9ca3af', fontSize: 12 }} />
                  <Radar name="Score" dataKey="score" stroke="#22c55e" fill="#22c55e" fillOpacity={0.2} strokeWidth={2} />
                  <Tooltip contentStyle={{ background: '#111827', border: '1px solid #374151', borderRadius: 8 }} />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          )}

          {/* Crop cards */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {topCrops.map((crop, i) => (
              <div key={i} className="card hover:border-primary-700/50 transition-all space-y-3">
                <div className="flex items-start justify-between">
                  <div>
                    <span className="text-xs text-gray-500">#{crop.rank}</span>
                    <h3 className="font-bold text-white">{crop.crop_name}</h3>
                    {crop.hindi_name && <p className="text-xs text-gray-500">{crop.hindi_name}</p>}
                  </div>
                  <div className="text-right">
                    <p className="text-xl font-bold text-primary-400">{crop.suitability_score}</p>
                    <p className="text-xs text-gray-500">/ 100</p>
                  </div>
                </div>
                <div className="space-y-1.5 text-xs text-gray-400">
                  <div className="flex items-center gap-1.5"><TrendingUp size={12} className="text-amber-400" />
                    Yield: <span className="text-white">{crop.expected_yield_quintals_ha} q/ha</span>
                  </div>
                  <div className="flex items-center gap-1.5"><span className="text-green-400">₹</span>
                    Profit: <span className="text-white">₹{crop.profit_estimate_inr_ha?.toLocaleString('en-IN')}/ha</span>
                  </div>
                  <div className="flex items-center gap-1.5"><Clock size={12} className="text-blue-400" />
                    Duration: <span className="text-white">{crop.duration_days} days</span>
                  </div>
                  <div className="flex items-center gap-1.5"><Droplets size={12} className="text-blue-400" />
                    Water: <span className="text-white">{crop.water_requirement}</span>
                  </div>
                </div>
                {crop.msp_inr_quintal && (
                  <div className="badge-green text-xs">MSP: ₹{crop.msp_inr_quintal}/q</div>
                )}
              </div>
            ))}
          </div>

          {/* AI Text advice */}
          {result.response && (
            <div className="card">
              <h3 className="text-sm font-semibold text-white mb-3">🤖 AI Agronomist Advice</h3>
              <div className="prose prose-invert prose-sm max-w-none">
                <ReactMarkdown>{result.response}</ReactMarkdown>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
