import { useTranslation } from 'react-i18next'
import { Menu, Globe, Bell, LogOut } from 'lucide-react'
import { useAuthStore } from '../store/authStore'
import { useNavigate } from 'react-router-dom'
import { authAPI } from '../services/api'
import toast from 'react-hot-toast'
import i18n from '../i18n/config'

const LANGS = [
  { code: 'en', label: 'EN', name: 'English' },
  { code: 'hi', label: 'हि', name: 'Hindi' },
  { code: 'od', label: 'ଓ', name: 'Odia' },
]

export default function Header({ onMenuClick }) {
  const { t } = useTranslation()
  const { farmer, logout } = useAuthStore()
  const navigate = useNavigate()

  const handleLogout = async () => {
    try { await authAPI.logout() } catch (_) {}
    logout()
    navigate('/login')
    toast.success('Logged out successfully')
  }

  const changeLanguage = (code) => {
    i18n.changeLanguage(code)
    localStorage.setItem('km_lang', code)
  }

  const currentLang = LANGS.find(l => l.code === i18n.language) || LANGS[0]

  return (
    <header className="flex h-16 items-center justify-between border-b border-gray-800 bg-gray-900 px-4 lg:px-8">
      {/* Left */}
      <div className="flex items-center gap-3">
        <button
          onClick={onMenuClick}
          className="lg:hidden text-gray-400 hover:text-white p-1 rounded"
        >
          <Menu className="h-5 w-5" />
        </button>
        <div className="hidden lg:block">
          <p className="text-xs text-gray-500">{t('common.powered_ibm')}</p>
        </div>
      </div>

      {/* Right */}
      <div className="flex items-center gap-2">
        {/* Language switcher */}
        <div className="flex items-center gap-1 rounded-lg bg-gray-800 border border-gray-700 p-0.5">
          {LANGS.map(lang => (
            <button
              key={lang.code}
              onClick={() => changeLanguage(lang.code)}
              title={lang.name}
              className={`px-2.5 py-1 rounded-md text-xs font-medium transition-all ${
                currentLang.code === lang.code
                  ? 'bg-primary-600 text-white'
                  : 'text-gray-400 hover:text-white'
              }`}
            >
              {lang.label}
            </button>
          ))}
        </div>

        {/* Farmer name */}
        {farmer && (
          <span className="hidden sm:block text-sm text-gray-300 px-2">
            {farmer.name?.split(' ')[0]}
          </span>
        )}

        {/* Logout */}
        <button
          onClick={handleLogout}
          className="flex items-center gap-1.5 text-sm text-gray-400 hover:text-red-400 px-3 py-1.5 rounded-lg hover:bg-gray-800 transition-all"
        >
          <LogOut className="h-4 w-4" />
          <span className="hidden sm:block">{t('auth.logout')}</span>
        </button>
      </div>
    </header>
  )
}
