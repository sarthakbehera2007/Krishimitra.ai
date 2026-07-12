import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useAuthStore } from '../store/authStore'
import { farmerAPI } from '../services/api'
import { User, MapPin, Leaf, Save, Loader2, BarChart3 } from 'lucide-react'
import toast from 'react-hot-toast'
import { useEffect } from 'react'

const PRACTICES = ['conventional','organic','integrated','precision']

export default function ProfilePage() {
  const { t } = useTranslation()
  const { farmer, updateFarmer } = useAuthStore()
  const [loading, setLoading]   = useState(false)
  const [analytics, setAnalytics] = useState(null)
  const [form, setForm] = useState({
    name: farmer?.name || '',
    preferred_language: farmer?.preferred_language || 'en',
    total_land_hectares: farmer?.total_land_hectares || 1,
    farming_practice: farmer?.farming_practice || 'conventional',
  })

  useEffect(() => {
    farmerAPI.getAnalytics()
      .then(r => setAnalytics(r.data))
      .catch(() => {})
  }, [])

  const save = async () => {
    setLoading(true)
    try {
      const { data } = await farmerAPI.updateProfile(form)
      updateFarmer(data)
      toast.success('Profile updated!')
    } catch {
      toast.error('Update failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6 max-w-2xl mx-auto animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <User className="text-gray-400" size={24} /> My Profile
        </h1>
        <p className="text-gray-400 text-sm mt-1">Manage your farmer account and preferences</p>
      </div>

      {/* Profile card */}
      <div className="card space-y-5">
        <div className="flex items-center gap-4 pb-4 border-b border-gray-800">
          <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-primary-700/30 border border-primary-700/40">
            <Leaf size={28} className="text-primary-400" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-white">{farmer?.name}</h2>
            <p className="text-sm text-gray-400">{farmer?.email}</p>
            <p className="text-xs text-gray-500 mt-0.5 flex items-center gap-1">
              <MapPin size={10} /> {farmer?.location?.district}, {farmer?.location?.state}
            </p>
          </div>
        </div>

        {/* Editable fields */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs text-gray-400 mb-1">Full Name</label>
            <input className="input-field" value={form.name}
              onChange={e => setForm(f => ({ ...f, name: e.target.value }))} />
          </div>
          <div>
            <label className="block text-xs text-gray-400 mb-1">Land (hectares)</label>
            <input type="number" step="0.1" className="input-field" value={form.total_land_hectares}
              onChange={e => setForm(f => ({ ...f, total_land_hectares: parseFloat(e.target.value) }))} />
          </div>
          <div>
            <label className="block text-xs text-gray-400 mb-1">Farming Practice</label>
            <select className="input-field" value={form.farming_practice}
              onChange={e => setForm(f => ({ ...f, farming_practice: e.target.value }))}>
              {PRACTICES.map(p => <option key={p} value={p}>{p.charAt(0).toUpperCase()+p.slice(1)}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs text-gray-400 mb-1">Language</label>
            <select className="input-field" value={form.preferred_language}
              onChange={e => setForm(f => ({ ...f, preferred_language: e.target.value }))}>
              <option value="en">English</option>
              <option value="hi">हिंदी (Hindi)</option>
              <option value="od">ଓଡ଼ିଆ (Odia)</option>
            </select>
          </div>
        </div>

        <button onClick={save} disabled={loading}
          className="btn-primary flex items-center gap-2">
          {loading ? <Loader2 size={16} className="animate-spin" /> : <Save size={16} />}
          {t('common.save')}
        </button>
      </div>

      {/* Analytics */}
      {analytics && (
        <div className="card">
          <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
            <BarChart3 size={16} className="text-primary-400" /> Your Farming Analytics
          </h3>
          <div className="grid grid-cols-2 gap-4 mb-4">
            <div className="bg-gray-800 rounded-xl p-4 text-center">
              <p className="text-3xl font-bold text-primary-400">{analytics.total_chats}</p>
              <p className="text-xs text-gray-500 mt-1">Total AI Queries</p>
            </div>
            <div className="bg-gray-800 rounded-xl p-4 text-center">
              <p className="text-3xl font-bold text-amber-400">{analytics.agent_usage?.length || 0}</p>
              <p className="text-xs text-gray-500 mt-1">Agents Used</p>
            </div>
          </div>
          {analytics.agent_usage?.length > 0 && (
            <div className="space-y-2">
              <p className="text-xs text-gray-500 font-medium uppercase mb-2">Top AI Agents Used</p>
              {analytics.agent_usage.slice(0,5).map((a, i) => (
                <div key={i} className="flex items-center gap-3">
                  <span className="text-xs text-gray-400 w-32 truncate">{a.agent}</span>
                  <div className="flex-1 h-2 bg-gray-800 rounded-full overflow-hidden">
                    <div className="h-full bg-primary-600 rounded-full" style={{ width: `${Math.min(100, a.count * 10)}%` }} />
                  </div>
                  <span className="text-xs text-gray-500">{a.count}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* IBM credit */}
      <div className="rounded-xl bg-blue-950/30 border border-blue-900/30 px-4 py-3 text-center">
        <p className="text-xs text-blue-400">⚡ KrishiMitra AI is powered by <strong>IBM Granite 4.0 8B Instruct</strong> via watsonx.ai</p>
        <p className="text-[10px] text-gray-600 mt-1">IBM SkillsBuild AICTE 2026 National Competition Project</p>
      </div>
    </div>
  )
}
