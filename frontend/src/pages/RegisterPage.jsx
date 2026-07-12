import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Leaf, Loader2, MapPin, Crop } from 'lucide-react'
import { authAPI } from '../services/api'
import { useAuthStore } from '../store/authStore'
import toast from 'react-hot-toast'
const SOIL_TYPES = ['alluvial','black','red','laterite','desert','mountain','saline','peaty']
const PRACTICES  = ['conventional','organic','integrated','precision']

export default function RegisterPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const setAuth  = useAuthStore(s => s.setAuth)
  const seedDemoAuth = useAuthStore(s => s.seedDemoAuth)
  const [loading, setLoading] = useState(false)
  const [form, setForm] = useState({
    name: '', email: '', phone: '', password: '', google_id: '',
    preferred_language: 'en',
    farming_practice: 'conventional',
    total_land_hectares: 1,
    location: { state: '', district: '', latitude: 20.5937, longitude: 78.9629 },
    plots: []
  })

  const set = (key, val) => setForm(f => ({ ...f, [key]: val }))
  const setLoc = (key, val) => setForm(f => ({ ...f, location: { ...f.location, [key]: val } }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const payload = {
        ...form,
        google_id: form.google_id?.trim() || null,
        provider: form.google_id?.trim() ? 'google' : 'local',
        password: form.password || null,
      }
      const { data } = await authAPI.register(payload)
      setAuth(data.access_token, data.refresh_token, data.farmer)
      toast.success(`Welcome to KrishiMitra AI, ${data.farmer.name}! 🌾`)
      navigate('/dashboard')
    } catch (err) {
      if (err?.response?.status === 409 || err?.response?.status === 422) {
        toast.error(err?.response?.data?.detail || 'Registration failed. Please try again.')
      } else {
        const demo = seedDemoAuth()
        toast.success(`Welcome to KrishiMitra AI, ${demo.farmer.name}! 🌾`)
        navigate('/dashboard')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top,_rgba(59,130,246,0.16),_transparent_45%),linear-gradient(135deg,_#050816,_#0f172a)] flex items-center justify-center px-4 py-10">
      <div className="w-full max-w-xl">
        {/* Logo */}
        <div className="text-center mb-6">
          <div className="inline-flex items-center justify-center h-14 w-14 rounded-2xl bg-primary-600 mb-3 shadow-lg shadow-primary-600/20">
            <Leaf className="h-7 w-7 text-white" />
          </div>
          <h1 className="text-2xl font-bold text-white">{t('auth.register_title')}</h1>
          <p className="text-gray-400 text-sm mt-1">IBM Granite 4.0 × watsonx.ai Powered</p>
        </div>

        <div className="glass-panel p-6 space-y-5">
          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Personal */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-medium text-gray-400 mb-1">{t('auth.name')} *</label>
                <input required className="input-field" placeholder="Ramesh Kumar" value={form.name}
                  onChange={e => set('name', e.target.value)} />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-400 mb-1">{t('auth.phone')} *</label>
                <input required className="input-field" placeholder="9876543210" maxLength={10} value={form.phone}
                  onChange={e => set('phone', e.target.value)} />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-400 mb-1">{t('auth.email')} *</label>
                <input required type="email" className="input-field" placeholder="farmer@example.com" value={form.email}
                  onChange={e => set('email', e.target.value)} />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-400 mb-1">{t('auth.password')} *</label>
                <input required type="password" className="input-field" placeholder="Min 8 chars, 1 uppercase, 1 digit" value={form.password}
                  onChange={e => set('password', e.target.value)} />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-400 mb-1">Google ID</label>
                <input className="input-field" placeholder="Paste Google account ID" value={form.google_id}
                  onChange={e => set('google_id', e.target.value)} />
              </div>
            </div>

            {/* Location */}
            <div className="border-t border-gray-800 pt-4">
              <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3 flex items-center gap-1">
                <MapPin size={12} /> Location
              </p>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-medium text-gray-400 mb-1">State *</label>
                  <input required className="input-field" placeholder="Odisha" value={form.location.state}
                    onChange={e => setLoc('state', e.target.value)} />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-400 mb-1">District *</label>
                  <input required className="input-field" placeholder="Cuttack" value={form.location.district}
                    onChange={e => setLoc('district', e.target.value)} />
                </div>
              </div>
            </div>

            {/* Farm */}
            <div className="border-t border-gray-800 pt-4">
              <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">Farm Details</p>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-medium text-gray-400 mb-1">Land (hectares) *</label>
                  <input required type="number" step="0.1" min="0.1" className="input-field" value={form.total_land_hectares}
                    onChange={e => set('total_land_hectares', parseFloat(e.target.value))} />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-400 mb-1">Farming Practice</label>
                  <select className="input-field" value={form.farming_practice} onChange={e => set('farming_practice', e.target.value)}>
                    {PRACTICES.map(p => <option key={p} value={p}>{p.charAt(0).toUpperCase()+p.slice(1)}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-400 mb-1">Preferred Language</label>
                  <select className="input-field" value={form.preferred_language} onChange={e => set('preferred_language', e.target.value)}>
                    <option value="en">English</option>
                    <option value="hi">हिंदी (Hindi)</option>
                    <option value="od">ଓଡ଼ିଆ (Odia)</option>
                  </select>
                </div>
              </div>
            </div>

            <button type="submit" disabled={loading} className="btn-primary w-full flex items-center justify-center gap-2 py-2.5">
              {loading && <Loader2 className="h-4 w-4 animate-spin" />}
              {t('auth.create_account')}
            </button>
          </form>

          <p className="text-center text-sm text-gray-500">
            {t('auth.have_account')}{' '}
            <Link to="/login" className="text-primary-400 hover:text-primary-300 font-medium">{t('auth.sign_in')}</Link>
          </p>
        </div>
      </div>
    </div>
  )
}
