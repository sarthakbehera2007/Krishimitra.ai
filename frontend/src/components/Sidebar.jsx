import { NavLink } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import {
  LayoutDashboard, MessageCircle, Microscope, Sprout,
  Cloud, BarChart3, FileText, FlaskConical, User, X, Leaf
} from 'lucide-react'
import { clsx } from 'clsx'

const NAV_ITEMS = [
  { to: '/dashboard', icon: LayoutDashboard, key: 'dashboard' },
  { to: '/chat',      icon: MessageCircle,   key: 'chat' },
  { to: '/disease',   icon: Microscope,      key: 'disease' },
  { to: '/crops',     icon: Sprout,          key: 'crops' },
  { to: '/weather',   icon: Cloud,           key: 'weather' },
  { to: '/market',    icon: BarChart3,       key: 'market' },
  { to: '/schemes',   icon: FileText,        key: 'schemes' },
  { to: '/soil',      icon: FlaskConical,    key: 'soil' },
  { to: '/profile',   icon: User,            key: 'profile' },
]

export default function Sidebar({ open, onClose }) {
  const { t } = useTranslation()

  return (
    <aside
      className={clsx(
        'fixed inset-y-0 left-0 z-30 flex w-64 flex-col bg-gray-900 border-r border-gray-800 transition-transform duration-300',
        'lg:relative lg:translate-x-0',
        open ? 'translate-x-0' : '-translate-x-full'
      )}
    >
      {/* Logo */}
      <div className="flex h-16 items-center justify-between px-5 border-b border-gray-800">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-primary-600">
            <Leaf className="h-5 w-5 text-white" />
          </div>
          <div>
            <p className="text-sm font-bold text-white leading-tight">KrishiMitra</p>
            <p className="text-[10px] text-primary-400 font-medium tracking-wide">AI FARMING ADVISOR</p>
          </div>
        </div>
        <button onClick={onClose} className="lg:hidden text-gray-500 hover:text-white">
          <X className="h-5 w-5" />
        </button>
      </div>

      {/* IBM badge */}
      <div className="mx-4 mt-3 rounded-lg bg-blue-950/60 border border-blue-900/50 px-3 py-1.5 text-center">
        <p className="text-[10px] text-blue-400 font-medium">⚡ IBM Granite 4.0 × watsonx.ai</p>
      </div>

      {/* Nav */}
      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-0.5">
        {NAV_ITEMS.map(({ to, icon: Icon, key }) => (
          <NavLink
            key={to}
            to={to}
            onClick={onClose}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-all duration-150',
                isActive
                  ? 'bg-primary-600/20 text-primary-400 border border-primary-700/40'
                  : 'text-gray-400 hover:bg-gray-800 hover:text-white'
              )
            }
          >
            <Icon className="h-4.5 w-4.5 flex-shrink-0" size={18} />
            {t(`nav.${key}`)}
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="border-t border-gray-800 px-4 py-3">
        <p className="text-[10px] text-gray-600 text-center">IBM SkillsBuild AICTE 2026</p>
      </div>
    </aside>
  )
}
