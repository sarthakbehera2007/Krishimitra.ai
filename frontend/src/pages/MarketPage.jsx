import { useState, useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { marketAPI } from '../services/api'
import { BarChart3, TrendingUp, TrendingDown, Minus, Loader2, Search } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, ReferenceLine } from 'recharts'
import toast from 'react-hot-toast'
import ReactMarkdown from 'react-markdown'

const MAJOR_CROPS = ['Wheat','Rice','Maize','Tomato','Onion','Potato','Cotton','Soybean','Groundnut','Mustard','Chili','Turmeric']
const STATES = ['All India','Punjab','Haryana','Uttar Pradesh','Madhya Pradesh','Maharashtra','Odisha','Karnataka','Andhra Pradesh','West Bengal','Rajasthan','Gujarat']

const TREND_ICON = {
  rising:  <TrendingUp  size={14} className="text-green-400" />,
  falling: <TrendingDown size={14} className="text-red-400" />,
  stable:  <Minus       size={14} className="text-gray-400" />,
}

export default function MarketPage() {
  const { t } = useTranslation()
  const [crop, setCrop]   = useState('Wheat')
  const [state, setState] = useState('All India')
  const [data, setData]   = useState(null)
  const [msp, setMsp]     = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    marketAPI.getMSP().then(r => setMsp(r.data.msp)).catch(() => {})
  }, [])

  const search = async () => {
    setLoading(true)
    try {
      const { data: res } = await marketAPI.getPrices(crop, state === 'All India' ? null : state)
      setData(res)
    } catch {
      toast.error('Price fetch failed')
    } finally {
      setLoading(false)
    }
  }

  const prices = data?.data?.prices || {}
  const mspVal = prices.msp_inr_quintal

  const barData = [
    { name: 'Min',   price: prices.min_price_inr_quintal },
    { name: 'Modal', price: prices.modal_price_inr_quintal },
    { name: 'Max',   price: prices.max_price_inr_quintal },
    { name: 'MSP',   price: mspVal },
  ].filter(d => d.price)

  // Top 10 MSP for table
  const mspList = msp ? Object.entries(msp).slice(0, 12).map(([k, v]) => ({
    crop: k.replace(/_/g,' ').replace(/\b\w/g, c => c.toUpperCase()),
    msp: v,
  })) : []

  return (
    <div className="space-y-6 max-w-4xl mx-auto animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <BarChart3 className="text-amber-400" size={24} /> {t('market.title')}
        </h1>
        <p className="text-gray-400 text-sm mt-1">{t('market.subtitle')}</p>
      </div>

      {/* Search */}
      <div className="card space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-xs text-gray-400 mb-1">{t('market.crop')}</label>
            <select className="input-field" value={crop} onChange={e => setCrop(e.target.value)}>
              {MAJOR_CROPS.map(c => <option key={c}>{c}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs text-gray-400 mb-1">{t('market.state')}</label>
            <select className="input-field" value={state} onChange={e => setState(e.target.value)}>
              {STATES.map(s => <option key={s}>{s}</option>)}
            </select>
          </div>
        </div>
        <button onClick={search} disabled={loading}
          className="btn-primary flex items-center justify-center gap-2 w-full py-2.5">
          {loading ? <Loader2 size={16} className="animate-spin" /> : <Search size={16} />}
          {loading ? 'Fetching market data...' : t('market.search')}
        </button>
      </div>

      {/* Result */}
      {data && (
        <div className="space-y-5 animate-fade-in">
          {/* Price cards */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            {[
              { label: t('market.min_price'),   val: prices.min_price_inr_quintal,   color: 'text-gray-300' },
              { label: t('market.modal_price'),  val: prices.modal_price_inr_quintal, color: 'text-white' },
              { label: t('market.max_price'),    val: prices.max_price_inr_quintal,   color: 'text-green-400' },
              { label: t('market.msp'),          val: mspVal,                          color: 'text-amber-400' },
            ].map((item, i) => (
              <div key={i} className="card text-center">
                <p className="text-xs text-gray-500">{item.label}</p>
                <p className={`text-xl font-bold mt-1 ${item.color}`}>
                  {item.val ? `₹${item.val?.toLocaleString('en-IN')}` : '—'}
                </p>
                <p className="text-xs text-gray-600">per quintal</p>
              </div>
            ))}
          </div>

          {/* Trend & Market */}
          <div className="flex items-center gap-4 flex-wrap">
            <div className="flex items-center gap-2 bg-gray-900 border border-gray-800 rounded-xl px-4 py-2">
              {TREND_ICON[prices.trend] || <Minus size={14} />}
              <span className="text-sm font-medium text-white capitalize">{prices.trend}</span>
              <span className="text-xs text-gray-500">trend</span>
            </div>
            <div className="text-xs text-gray-500">
              📍 Market: <span className="text-white">{prices.market}</span>
            </div>
            {prices.above_msp !== null && (
              <span className={prices.above_msp ? 'badge-green' : 'badge-red'}>
                {prices.above_msp ? '✅ Above MSP' : '⚠️ Below MSP'}
              </span>
            )}
          </div>

          {/* Bar chart */}
          {barData.length > 0 && (
            <div className="card">
              <h3 className="text-sm font-semibold text-white mb-4">Price Comparison (₹/quintal)</h3>
              <ResponsiveContainer width="100%" height={180}>
                <BarChart data={barData}>
                  <XAxis dataKey="name" tick={{ fill: '#9ca3af', fontSize: 12 }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fill: '#6b7280', fontSize: 11 }} axisLine={false} tickLine={false} />
                  <Tooltip
                    formatter={v => `₹${v?.toLocaleString('en-IN')}`}
                    contentStyle={{ background: '#111827', border: '1px solid #374151', borderRadius: 8, color: '#f9fafb' }} />
                  <Bar dataKey="price" radius={[6,6,0,0]}>
                    {barData.map((_, i) => (
                      <Cell key={i} fill={['#6b7280','#22c55e','#f97316','#f59e0b'][i] || '#6b7280'} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}

          {/* Nearby markets */}
          {prices.nearby_markets?.length > 0 && (
            <div className="card">
              <h3 className="text-sm font-semibold text-white mb-3">🏪 Nearby Mandis</h3>
              <div className="space-y-2">
                {prices.nearby_markets.map((m, i) => (
                  <div key={i} className="flex items-center justify-between bg-gray-800 rounded-xl px-4 py-2.5 text-sm">
                    <div>
                      <span className="text-white font-medium">{m.name}</span>
                      {m.online && <span className="ml-2 badge-blue">Online</span>}
                      <span className="ml-2 text-xs text-gray-500">{m.distance_km} km</span>
                    </div>
                    <span className="text-amber-400 font-semibold">₹{m.price_modal?.toLocaleString('en-IN')}/q</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* AI analysis */}
          {data.response && (
            <div className="card">
              <h3 className="text-sm font-semibold text-white mb-3">🤖 AI Market Analysis</h3>
              <div className="prose prose-invert prose-sm max-w-none">
                <ReactMarkdown>{data.response}</ReactMarkdown>
              </div>
            </div>
          )}
        </div>
      )}

      {/* MSP Table */}
      {mspList.length > 0 && (
        <div className="card">
          <h3 className="text-sm font-semibold text-white mb-4">📋 MSP 2024-25 (₹/quintal)</h3>
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-2">
            {mspList.map((item, i) => (
              <div key={i} className="bg-gray-800 rounded-xl px-3 py-2 flex justify-between items-center">
                <span className="text-xs text-gray-300">{item.crop}</span>
                <span className="text-xs font-bold text-amber-400">₹{item.msp?.toLocaleString('en-IN')}</span>
              </div>
            ))}
          </div>
          <p className="text-xs text-gray-600 mt-3">Source: Cabinet Committee on Economic Affairs (CCEA), Govt. of India</p>
        </div>
      )}
    </div>
  )
}
