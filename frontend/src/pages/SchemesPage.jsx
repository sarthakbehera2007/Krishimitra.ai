import { useState, useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { useAuthStore } from '../store/authStore'
import { schemesAPI } from '../services/api'
import { FileText, Loader2, CheckCircle, XCircle, ExternalLink, Phone } from 'lucide-react'
import toast from 'react-hot-toast'
import ReactMarkdown from 'react-markdown'

const CATEGORIES = [
  { key: null,           label: 'All Schemes' },
  { key: 'income_support', label: '💰 Income' },
  { key: 'insurance',      label: '🛡️ Insurance' },
  { key: 'credit',         label: '💳 Credit' },
  { key: 'irrigation',     label: '💧 Irrigation' },
  { key: 'soil_health',    label: '🌍 Soil' },
  { key: 'market_access',  label: '🏪 Market' },
]

export default function SchemesPage() {
  const { t } = useTranslation()
  const farmer  = useAuthStore(s => s.farmer)
  const [schemes, setSchemes]     = useState([])
  const [eligible, setEligible]   = useState(null)
  const [category, setCategory]   = useState(null)
  const [loading, setLoading]     = useState(false)
  const [checkLoading, setCheck]  = useState(false)
  const [expanded, setExpanded]   = useState(null)

  useEffect(() => {
    setLoading(true)
    schemesAPI.getAll(category)
      .then(r => setSchemes(r.data.schemes))
      .catch(() => toast.error('Failed to load schemes'))
      .finally(() => setLoading(false))
  }, [category])

  const checkEligibility = async () => {
    if (!farmer) return
    setCheck(true)
    try {
      const payload = {
        land_hectares: farmer.total_land_hectares || 1,
        state: farmer.location?.state || 'India',
        has_kisan_card: false,
      }
      const { data } = await schemesAPI.checkEligibility(payload)
      setEligible(data)
      toast.success(`Found ${data.data?.total_eligible} eligible schemes!`)
    } catch {
      toast.error('Eligibility check failed')
    } finally {
      setCheck(false)
    }
  }

  const displaySchemes = eligible?.data?.eligible_schemes || schemes

  return (
    <div className="space-y-6 max-w-4xl mx-auto animate-fade-in">
      <div className="flex items-start justify-between flex-wrap gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2">
            <FileText className="text-blue-400" size={24} /> {t('schemes.title')}
          </h1>
          <p className="text-gray-400 text-sm mt-1">{t('schemes.subtitle')}</p>
        </div>
        <button onClick={checkEligibility} disabled={checkLoading}
          className="btn-primary flex items-center gap-2">
          {checkLoading ? <Loader2 size={16} className="animate-spin" /> : <CheckCircle size={16} />}
          {t('schemes.check_eligibility')}
        </button>
      </div>

      {/* Summary if eligibility checked */}
      {eligible?.data && (
        <div className="bg-primary-900/30 border border-primary-700/50 rounded-xl px-5 py-4 flex flex-wrap gap-6">
          <div>
            <p className="text-xs text-primary-400">Eligible Schemes</p>
            <p className="text-3xl font-bold text-white">{eligible.data.total_eligible}</p>
          </div>
          <div>
            <p className="text-xs text-primary-400">Total Annual Benefit</p>
            <p className="text-xl font-bold text-green-400">{eligible.data.total_benefit_inr}</p>
          </div>
          <div>
            <p className="text-xs text-primary-400">Your Land</p>
            <p className="text-xl font-bold text-white">{eligible.data.farmer_land_ha} ha</p>
          </div>
        </div>
      )}

      {/* AI advisory */}
      {eligible?.response && (
        <div className="card">
          <h3 className="text-sm font-semibold text-white mb-3">🤖 AI Scheme Advisory</h3>
          <div className="prose prose-invert prose-sm max-w-none">
            <ReactMarkdown>{eligible.response}</ReactMarkdown>
          </div>
        </div>
      )}

      {/* Category filter */}
      <div className="flex flex-wrap gap-2">
        {CATEGORIES.map(c => (
          <button key={c.label} onClick={() => setCategory(c.key)}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium border transition-all ${
              category === c.key
                ? 'bg-primary-600 border-primary-600 text-white'
                : 'bg-gray-800 border-gray-700 text-gray-300 hover:border-gray-500'
            }`}>
            {c.label}
          </button>
        ))}
      </div>

      {/* Scheme cards */}
      {loading ? (
        <div className="flex justify-center py-12"><Loader2 className="animate-spin text-primary-400" size={32} /></div>
      ) : (
        <div className="space-y-3">
          {displaySchemes.map((scheme, i) => {
            const isEligible = scheme.is_eligible
            const isOpen     = expanded === i
            return (
              <div key={i}
                className={`card border transition-all cursor-pointer ${
                  isEligible === false ? 'opacity-60' : 'hover:border-gray-600'
                } ${isOpen ? 'border-primary-700/50' : ''}`}
                onClick={() => setExpanded(isOpen ? null : i)}>
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-start gap-3 flex-1">
                    <div className={`mt-0.5 flex-shrink-0 ${isEligible === false ? 'text-red-500' : 'text-green-400'}`}>
                      {isEligible === false ? <XCircle size={18} /> : <CheckCircle size={18} />}
                    </div>
                    <div>
                      <h3 className="font-semibold text-white text-sm">{scheme.name}</h3>
                      <p className="text-xs text-gray-500 mt-0.5">{scheme.ministry}</p>
                      {!isOpen && (
                        <p className="text-xs text-gray-400 mt-1 line-clamp-1">{scheme.description}</p>
                      )}
                    </div>
                  </div>
                  <div className="flex items-center gap-2 flex-shrink-0">
                    {isEligible !== undefined && (
                      <span className={isEligible ? 'badge-green' : 'badge-red'}>
                        {isEligible ? t('schemes.eligible') : t('schemes.not_eligible')}
                      </span>
                    )}
                    <span className="text-gray-600 text-xs">{isOpen ? '▲' : '▼'}</span>
                  </div>
                </div>

                {isOpen && (
                  <div className="mt-4 pt-4 border-t border-gray-800 space-y-3" onClick={e => e.stopPropagation()}>
                    <p className="text-sm text-gray-300">{scheme.description}</p>

                    {/* Benefits */}
                    <div>
                      <p className="text-xs font-semibold text-gray-400 uppercase mb-2">{t('schemes.benefits')}</p>
                      <ul className="space-y-1">
                        {scheme.benefits?.map((b, j) => (
                          <li key={j} className="text-sm text-gray-300 flex items-start gap-2">
                            <span className="text-green-400 mt-0.5">✓</span> {b}
                          </li>
                        ))}
                      </ul>
                    </div>

                    {/* Documents */}
                    {scheme.documents?.length > 0 && (
                      <div>
                        <p className="text-xs font-semibold text-gray-400 uppercase mb-2">{t('schemes.documents')}</p>
                        <div className="flex flex-wrap gap-1.5">
                          {scheme.documents.map((d, j) => (
                            <span key={j} className="badge-blue text-xs">{d}</span>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Apply */}
                    <div>
                      <p className="text-xs font-semibold text-gray-400 uppercase mb-1">{t('schemes.apply')}</p>
                      <p className="text-sm text-gray-300">{scheme.application}</p>
                    </div>

                    {/* Links */}
                    <div className="flex items-center gap-4 flex-wrap">
                      {scheme.helpline && (
                        <a href={`tel:${scheme.helpline}`}
                          className="flex items-center gap-1.5 text-xs text-primary-400 hover:text-primary-300">
                          <Phone size={12} /> {scheme.helpline}
                        </a>
                      )}
                      {scheme.website && (
                        <a href={scheme.website} target="_blank" rel="noreferrer"
                          className="flex items-center gap-1.5 text-xs text-primary-400 hover:text-primary-300">
                          <ExternalLink size={12} /> {t('schemes.website')}
                        </a>
                      )}
                    </div>
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
