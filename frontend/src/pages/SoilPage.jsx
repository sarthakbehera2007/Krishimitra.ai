import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { soilAPI } from '../services/api'
import { FlaskConical, Loader2, TrendingUp } from 'lucide-react'
import toast from 'react-hot-toast'
import ReactMarkdown from 'react-markdown'
import { RadialBarChart, RadialBar, Tooltip, ResponsiveContainer } from 'recharts'

const SOIL_TYPES = ['alluvial','black','red','laterite','desert','mountain','saline','peaty']
const INDIAN_STATES = ['Andhra Pradesh','Assam','Bihar','Gujarat','Haryana','Karnataka','Kerala','Madhya Pradesh','Maharashtra','Odisha','Punjab','Rajasthan','Tamil Nadu','Telangana','Uttar Pradesh','West Bengal']

function NutrientBar({ label, value, max, status, color }) {
  const pct = Math.min(100, (value / max) * 100)
  return (
    <div className="space-y-1">
      <div className="flex justify-between text-xs">
        <span className="text-gray-400">{label}</span>
        <span className={color}>{value} kg/ha · <span className="capitalize">{status}</span></span>
      </div>
      <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
        <div className={`h-full rounded-full ${color.includes('green') ? 'bg-green-500' : color.includes('amber') ? 'bg-amber-500' : 'bg-red-500'}`}
          style={{ width: `${pct}%`, transition: 'width 0.8s ease' }} />
      </div>
    </div>
  )
}

export default function SoilPage() {
  const { t } = useTranslation()
  const [loading, setLoading] = useState(false)
  const [result, setResult]   = useState(null)
  const [form, setForm] = useState({
    ph: 6.5, nitrogen_kg_ha: 240, phosphorus_kg_ha: 25,
    potassium_kg_ha: 205, organic_carbon_percent: 0.8,
    soil_type: 'alluvial', location_state: 'Odisha',
  })

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }))

  const analyze = async () => {
    setLoading(true)
    try {
      const { data } = await soilAPI.analyze(form)
      setResult(data)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Analysis failed')
    } finally {
      setLoading(false)
    }
  }

  const score = result?.data?.health_score
  const radialData = score != null ? [{ name: 'Health Score', value: score, fill: score >= 70 ? '#22c55e' : score >= 40 ? '#f59e0b' : '#ef4444' }] : []

  const nStatus = form.nitrogen_kg_ha < 280 ? 'deficient' : form.nitrogen_kg_ha < 560 ? 'adequate' : 'excess'
  const pStatus = form.phosphorus_kg_ha < 25 ? 'deficient' : form.phosphorus_kg_ha < 55 ? 'adequate' : 'excess'
  const kStatus = form.potassium_kg_ha < 110 ? 'deficient' : form.potassium_kg_ha < 280 ? 'adequate' : 'excess'

  const statusColor = s => s === 'adequate' ? 'text-green-400' : s === 'deficient' ? 'text-red-400' : 'text-amber-400'

  return (
    <div className="space-y-6 max-w-3xl mx-auto animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <FlaskConical className="text-orange-400" size={24} /> {t('soil.title')}
        </h1>
        <p className="text-gray-400 text-sm mt-1">{t('soil.subtitle')}</p>
      </div>

      <div className="card space-y-5">
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
          {/* pH */}
          <div>
            <label className="block text-xs text-gray-400 mb-1">{t('soil.ph')} ({form.ph})</label>
            <input type="range" min="3" max="10" step="0.1" value={form.ph}
              onChange={e => set('ph', parseFloat(e.target.value))}
              className="w-full accent-primary-500" />
            <div className="flex justify-between text-[10px] text-gray-600 mt-0.5">
              <span>Acidic</span><span>Neutral</span><span>Alkaline</span>
            </div>
          </div>
          {/* N */}
          <div>
            <label className="block text-xs text-gray-400 mb-1">{t('soil.nitrogen')}</label>
            <input type="number" className="input-field" value={form.nitrogen_kg_ha}
              onChange={e => set('nitrogen_kg_ha', parseFloat(e.target.value))} />
          </div>
          {/* P */}
          <div>
            <label className="block text-xs text-gray-400 mb-1">{t('soil.phosphorus')}</label>
            <input type="number" className="input-field" value={form.phosphorus_kg_ha}
              onChange={e => set('phosphorus_kg_ha', parseFloat(e.target.value))} />
          </div>
          {/* K */}
          <div>
            <label className="block text-xs text-gray-400 mb-1">{t('soil.potassium')}</label>
            <input type="number" className="input-field" value={form.potassium_kg_ha}
              onChange={e => set('potassium_kg_ha', parseFloat(e.target.value))} />
          </div>
          {/* OC */}
          <div>
            <label className="block text-xs text-gray-400 mb-1">{t('soil.organic_carbon')} ({form.organic_carbon_percent})</label>
            <input type="range" min="0.1" max="3" step="0.05" value={form.organic_carbon_percent}
              onChange={e => set('organic_carbon_percent', parseFloat(e.target.value))}
              className="w-full accent-orange-500" />
          </div>
          {/* Soil type */}
          <div>
            <label className="block text-xs text-gray-400 mb-1">{t('soil.soil_type')}</label>
            <select className="input-field" value={form.soil_type} onChange={e => set('soil_type', e.target.value)}>
              {SOIL_TYPES.map(s => <option key={s} value={s}>{s.charAt(0).toUpperCase()+s.slice(1)}</option>)}
            </select>
          </div>
          {/* State */}
          <div className="col-span-2 sm:col-span-1">
            <label className="block text-xs text-gray-400 mb-1">State</label>
            <select className="input-field" value={form.location_state} onChange={e => set('location_state', e.target.value)}>
              {INDIAN_STATES.map(s => <option key={s}>{s}</option>)}
            </select>
          </div>
        </div>

        {/* Live status bars */}
        <div className="border-t border-gray-800 pt-4 space-y-3">
          <p className="text-xs font-semibold text-gray-400 uppercase">Live Nutrient Status</p>
          <NutrientBar label="Nitrogen (N)" value={form.nitrogen_kg_ha} max={700} status={nStatus} color={statusColor(nStatus)} />
          <NutrientBar label="Phosphorus (P)" value={form.phosphorus_kg_ha} max={100} status={pStatus} color={statusColor(pStatus)} />
          <NutrientBar label="Potassium (K)" value={form.potassium_kg_ha} max={400} status={kStatus} color={statusColor(kStatus)} />
        </div>

        <button onClick={analyze} disabled={loading}
          className="btn-primary flex items-center justify-center gap-2 w-full py-2.5">
          {loading ? <Loader2 size={16} className="animate-spin" /> : <FlaskConical size={16} />}
          {loading ? 'Analyzing with IBM Granite 4.0...' : t('soil.analyze_btn')}
        </button>
      </div>

      {/* Result */}
      {result && (
        <div className="space-y-5 animate-fade-in">
          {/* Score */}
          {score != null && (
            <div className="card flex items-center gap-6">
              <ResponsiveContainer width={100} height={100}>
                <RadialBarChart innerRadius={30} outerRadius={50} data={radialData} startAngle={90} endAngle={-270}>
                  <RadialBar dataKey="value" cornerRadius={6} background={{ fill: '#1f2937' }} />
                </RadialBarChart>
              </ResponsiveContainer>
              <div>
                <p className="text-xs text-gray-500">{t('soil.health_score')}</p>
                <p className={`text-5xl font-bold ${score >= 70 ? 'text-green-400' : score >= 40 ? 'text-amber-400' : 'text-red-400'}`}>{score}</p>
                <p className="text-xs text-gray-400">/100 — {score >= 70 ? 'Good' : score >= 40 ? 'Moderate' : 'Poor'} soil health</p>
              </div>
            </div>
          )}

          {/* AI response */}
          {result.response && (
            <div className="card">
              <h3 className="text-sm font-semibold text-white mb-3">🤖 AI Soil Health Analysis</h3>
              <div className="prose prose-invert prose-sm max-w-none">
                <ReactMarkdown>{result.response}</ReactMarkdown>
              </div>
              <div className="mt-3 pt-3 border-t border-gray-800">
                <p className="text-xs text-gray-500">Sources: {(result.sources || ['ICAR Soil Guidelines','Soil Health Card Manual']).join(' · ')}</p>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
