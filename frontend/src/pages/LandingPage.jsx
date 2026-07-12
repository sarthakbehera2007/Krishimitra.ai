import { Link } from 'react-router-dom'
import { Leaf, Zap, Shield, Globe, Sprout, Microscope, Cloud, BarChart3, FileText, FlaskConical, MessageCircle, ArrowRight, Star } from 'lucide-react'

const FEATURES = [
  { icon: MessageCircle, title: '13 AI Agents',       desc: 'Intent routing, crop, disease, weather, market, schemes & more', color: 'text-primary-400' },
  { icon: Microscope,    title: 'Disease Detection',  desc: 'Upload plant photo — AI diagnoses disease instantly',             color: 'text-red-400' },
  { icon: Cloud,         title: 'Weather Advisory',   desc: 'Real-time weather with crop-specific farming guidance',           color: 'text-blue-400' },
  { icon: BarChart3,     title: 'Market Prices',      desc: 'Live mandi prices, MSP comparison & AI market analysis',         color: 'text-amber-400' },
  { icon: FileText,      title: 'Govt. Schemes',      desc: 'Auto-check eligibility for PM-Kisan, PMFBY, KCC & more',        color: 'text-purple-400' },
  { icon: FlaskConical,  title: 'Soil Analysis',      desc: 'Soil health score with AI amendment recommendations',            color: 'text-orange-400' },
  { icon: Sprout,        title: 'Crop Advisor',       desc: 'Season-wise crop recommendations based on your soil & weather',  color: 'text-green-400' },
  { icon: Globe,         title: 'Multilingual',       desc: 'Full support for English, Hindi (हिंदी) & Odia (ଓଡ଼ିଆ)',        color: 'text-cyan-400' },
]

const STATS = [
  { value: '13',    label: 'AI Agents' },
  { value: '140M',  label: 'Farmers Targeted' },
  { value: '94.2%', label: 'Disease Accuracy' },
  { value: '3',     label: 'Languages' },
]

const AGENTS = [
  'Intent Router','Farmer Profile','Weather Intelligence','Soil Analysis',
  'Crop Recommendation','Plant Disease','Fertilizer Advisor','Pest Control',
  'Irrigation Planner','Govt Schemes','Market Prices','Sustainability','Decision Fusion'
]

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">

      {/* ── Navbar ── */}
      <nav className="fixed top-0 left-0 right-0 z-50 flex items-center justify-between px-6 py-4 bg-gray-950/80 backdrop-blur border-b border-gray-800">
        <div className="flex items-center gap-2">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-primary-600">
            <Leaf className="h-5 w-5 text-white" />
          </div>
          <div>
            <p className="text-sm font-bold text-white leading-none">KrishiMitra AI</p>
            <p className="text-[10px] text-primary-400">IBM Granite 4.0</p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/login"    className="text-sm text-gray-400 hover:text-white px-3 py-1.5">Login</Link>
          <Link to="/register" className="btn-primary text-sm px-4 py-1.5">Get Started Free</Link>
        </div>
      </nav>

      {/* ── Hero ── */}
      <section className="pt-32 pb-20 px-6 text-center">
        <div className="inline-flex items-center gap-2 bg-blue-950/60 border border-blue-900/50 rounded-full px-4 py-1.5 mb-6">
          <Zap size={12} className="text-blue-400" />
          <span className="text-xs text-blue-300 font-medium">IBM Granite 4.0 × watsonx.ai × IBM SkillsBuild AICTE 2026</span>
        </div>

        <h1 className="text-4xl sm:text-6xl font-bold text-white max-w-4xl mx-auto leading-tight">
          India's First{' '}
          <span className="text-primary-400">Agentic AI</span>
          <br />Smart Farming Advisor
        </h1>
        <p className="mt-6 text-lg text-gray-400 max-w-2xl mx-auto leading-relaxed">
          कृषिमित्र AI helps farmers make faster, smarter decisions with personalized crop advice,
          disease detection, market insights and government scheme guidance — all in English, Hindi and Odia.
        </p>

        <div className="mt-8 flex items-center justify-center gap-4 flex-wrap">
          <Link to="/register"
            className="flex items-center gap-2 bg-primary-600 hover:bg-primary-500 text-white font-semibold px-8 py-3 rounded-xl transition-all text-sm shadow-lg shadow-primary-600/20">
            Start Farming Smarter <ArrowRight size={16} />
          </Link>
          <Link to="/login"
            className="flex items-center gap-2 bg-gray-800 hover:bg-gray-700 border border-gray-700 text-white font-medium px-8 py-3 rounded-xl transition-all text-sm">
            Login to Dashboard
          </Link>
        </div>

        <div className="mt-10 grid gap-4 lg:grid-cols-[1.3fr_0.7fr] max-w-5xl mx-auto text-left">
          <div className="glass-panel p-6">
            <div className="flex items-center gap-2 text-primary-400 text-sm font-semibold mb-3">
              <Star size={14} /> Trusted by modern farmers
            </div>
            <p className="text-gray-300 text-sm leading-relaxed">
              From weather alerts to disease diagnosis and subsidy eligibility, KrishiMitra AI brings expert agricultural support to your phone in a single, simple experience.
            </p>
          </div>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-1">
            <div className="glass-panel p-4">
              <p className="text-xs uppercase tracking-[0.25em] text-primary-400">Live Insight</p>
              <p className="text-sm text-gray-300 mt-1">Weather + crop guidance + market context in one view.</p>
            </div>
            <div className="glass-panel p-4">
              <p className="text-xs uppercase tracking-[0.25em] text-primary-400">Regional Language</p>
              <p className="text-sm text-gray-300 mt-1">English, Hindi and Odia support for inclusive access.</p>
            </div>
          </div>
        </div>

        {/* Stats */}
        <div className="mt-12 grid grid-cols-2 sm:grid-cols-4 gap-4 max-w-3xl mx-auto">
          {STATS.map((s, i) => (
            <div key={i} className="bg-gray-900 border border-gray-800 rounded-2xl px-4 py-5">
              <p className="text-3xl font-bold text-primary-400">{s.value}</p>
              <p className="text-xs text-gray-500 mt-1">{s.label}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── IBM Tech Banner ── */}
      <section className="py-6 border-y border-gray-800 bg-gray-900/50">
        <div className="flex items-center justify-center gap-8 flex-wrap px-6 text-center">
          {['IBM Granite 4.0 8B Instruct','IBM watsonx.ai','IBM Slate Embeddings','ChromaDB RAG','LangFlow Orchestration','MongoDB Atlas','FastAPI + React 18'].map((t, i) => (
            <span key={i} className="text-xs text-gray-400 font-medium">⚡ {t}</span>
          ))}
        </div>
      </section>

      {/* ── Features ── */}
      <section className="py-20 px-6 max-w-6xl mx-auto">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold text-white">Everything a Farmer Needs</h2>
          <p className="text-gray-400 mt-2">13 specialized AI agents working together for you</p>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {FEATURES.map((f, i) => (
            <div key={i} className="glass-panel hover:border-primary-600/30 rounded-2xl p-5 transition-all duration-200">
              <div className={`mb-3 ${f.color}`}><f.icon size={22} /></div>
              <h3 className="font-semibold text-white text-sm">{f.title}</h3>
              <p className="text-xs text-gray-500 mt-1 leading-relaxed">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── 13 Agents ── */}
      <section className="py-16 px-6 bg-gray-900/40 border-y border-gray-800">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-2xl font-bold text-white mb-2">13 Autonomous AI Agents</h2>
          <p className="text-gray-400 text-sm mb-8">Each agent specializes in one domain — all powered by IBM Granite 4.0</p>
          <div className="flex flex-wrap justify-center gap-2">
            {AGENTS.map((a, i) => (
              <span key={i} className="bg-gray-800 border border-gray-700 text-gray-300 text-xs font-medium px-3 py-1.5 rounded-full">
                {i + 1}. {a}
              </span>
            ))}
          </div>
        </div>
      </section>

      {/* ── How it works ── */}
      <section className="py-20 px-6 max-w-4xl mx-auto">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold text-white">How KrishiMitra AI Works</h2>
        </div>
        <div className="grid sm:grid-cols-3 gap-6">
          {[
            { step:'1', title:'Ask in Any Language',  desc:'Type or speak your farming question in English, Hindi, or Odia', icon:'🗣️' },
            { step:'2', title:'13 Agents Analyze',    desc:'IBM Granite 4.0 routes your query to specialist AI agents with RAG knowledge', icon:'🤖' },
            { step:'3', title:'Get Expert Advice',    desc:'Receive personalized, actionable farming guidance in seconds', icon:'🌾' },
          ].map((s, i) => (
            <div key={i} className="text-center">
              <div className="text-4xl mb-4">{s.icon}</div>
              <div className="inline-flex items-center justify-center w-7 h-7 rounded-full bg-primary-600 text-white text-xs font-bold mb-3">{s.step}</div>
              <h3 className="font-semibold text-white mb-2">{s.title}</h3>
              <p className="text-sm text-gray-400">{s.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── CTA ── */}
      <section className="py-16 px-6 text-center border-t border-gray-800">
        <div className="max-w-xl mx-auto">
          <div className="text-4xl mb-4">🌾</div>
          <h2 className="text-3xl font-bold text-white mb-3">Start Farming Smarter Today</h2>
          <p className="text-gray-400 mb-8">Free for all Indian farmers. No technical knowledge required.</p>
          <Link to="/register"
            className="inline-flex items-center gap-2 bg-primary-600 hover:bg-primary-500 text-white font-semibold px-10 py-3.5 rounded-xl transition-all">
            Create Free Account <ArrowRight size={16} />
          </Link>
          <p className="text-xs text-gray-600 mt-4">IBM SkillsBuild AICTE 2026 • Powered by IBM Granite 4.0 & watsonx.ai</p>
        </div>
      </section>

      {/* ── Footer ── */}
      <footer className="border-t border-gray-800 py-8 px-6 text-center">
        <div className="flex items-center justify-center gap-2 mb-2">
          <Leaf size={14} className="text-primary-400" />
          <span className="text-sm font-semibold text-white">KrishiMitra AI</span>
        </div>
        <p className="text-xs text-gray-600">कृषिमित्र AI — Empowering every Indian farmer with AI-driven wisdom 🌾</p>
        <p className="text-xs text-gray-700 mt-1">IBM SkillsBuild AICTE 2026 Competition • MIT License</p>
      </footer>
    </div>
  )
}
