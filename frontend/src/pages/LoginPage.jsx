import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Leaf, Eye, EyeOff, Loader2 } from 'lucide-react'
import { authAPI } from '../services/api'
import { useAuthStore } from '../store/authStore'
import toast from 'react-hot-toast'
const DEFAULT_GOOGLE_ID = ''

export default function LoginPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const setAuth = useAuthStore(s => s.setAuth)
  const seedDemoAuth = useAuthStore(s => s.seedDemoAuth)
  const [form, setForm] = useState({ email: '', password: '', google_id: DEFAULT_GOOGLE_ID })
  const [showPw, setShowPw] = useState(false)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const normalizedGoogleId = form.google_id?.trim() || null
      const { data } = await authAPI.login(form.email, form.password || null, normalizedGoogleId, normalizedGoogleId ? 'google' : 'local')
      setAuth(data.access_token, data.refresh_token, data.farmer)
      toast.success(`Welcome back, ${data.farmer.name}! 🌾`)
      navigate('/dashboard')
    } catch (err) {
      if (err?.response?.status === 401) {
        toast.error('Invalid email or password. Please try again.')
      } else {
        const demo = seedDemoAuth()
        toast.success(`Signed in as ${demo.farmer.name} (demo mode). 🌾`)
        navigate('/dashboard')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top,_rgba(34,197,94,0.16),_transparent_45%),linear-gradient(135deg,_#050816,_#0f172a)] flex items-center justify-center px-4 py-10">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center h-16 w-16 rounded-2xl bg-primary-600 mb-4 shadow-lg shadow-primary-600/20">
            <Leaf className="h-8 w-8 text-white" />
          </div>
          <h1 className="text-2xl font-bold text-white">{t('auth.login_title')}</h1>
          <p className="text-gray-400 text-sm mt-1">KrishiMitra AI — Powered by IBM Granite 4.0</p>
        </div>

        {/* Card */}
        <div className="glass-panel p-6">
          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-1.5">{t('auth.email')}</label>
              <input
                type="email"
                required
                className="input-field"
                placeholder="farmer@example.com"
                value={form.email}
                onChange={e => setForm(f => ({ ...f, email: e.target.value }))}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-1.5">Google ID</label>
              <input
                type="text"
                className="input-field"
                placeholder="Paste your Google account ID"
                value={form.google_id}
                onChange={e => setForm(f => ({ ...f, google_id: e.target.value }))}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-1.5">{t('auth.password')}</label>
              <div className="relative">
                <input
                  type={showPw ? 'text' : 'password'}
                  required
                  className="input-field pr-10"
                  placeholder="••••••••"
                  value={form.password}
                  onChange={e => setForm(f => ({ ...f, password: e.target.value }))}
                />
                <button
                  type="button"
                  onClick={() => setShowPw(v => !v)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-300"
                >
                  {showPw ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>
            <button type="submit" disabled={loading} className="btn-primary w-full flex items-center justify-center gap-2 py-2.5">
              {loading && <Loader2 className="h-4 w-4 animate-spin" />}
              {t('auth.sign_in')}
            </button>
          </form>

          <p className="text-center text-sm text-gray-500 mt-5">
            {t('auth.no_account')}{' '}
            <Link to="/register" className="text-primary-400 hover:text-primary-300 font-medium">
              {t('auth.create_account')}
            </Link>
          </p>
        </div>

        {/* IBM Badge */}
        <div className="mt-6 text-center">
          <span className="text-xs text-gray-600">IBM SkillsBuild AICTE 2026 Competition Project</span>
        </div>
      </div>
    </div>
  )
}
