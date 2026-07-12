import { useState, useRef, useEffect, useCallback } from 'react'
import { useTranslation } from 'react-i18next'
import { useAuthStore } from '../store/authStore'
import { chatAPI } from '../services/api'
import {
  Send, Plus, Zap, Bot, User, ChevronDown,
  Copy, ThumbsUp, Loader2, Leaf
} from 'lucide-react'
import { clsx } from 'clsx'
import ReactMarkdown from 'react-markdown'
import toast from 'react-hot-toast'
import { v4 as uuidv4 } from '../utils/uuid.js'
import { getFallbackChatReply } from '../utils/authFallback.mjs'

const SUGGESTIONS = [
  'Which crop should I grow in kharif season?',
  'My rice leaves are turning yellow. What disease is it?',
  'What is the current MSP for wheat 2024-25?',
  'Am I eligible for PM-Kisan scheme?',
  'How much water does my sugarcane need?',
  'Best organic fertilizer for tomato?',
]

function TypingIndicator() {
  return (
    <div className="flex items-end gap-3 chat-msg-enter">
      <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary-700 flex-shrink-0">
        <Leaf size={14} className="text-white" />
      </div>
      <div className="bg-gray-800 border border-gray-700 rounded-2xl rounded-bl-sm px-4 py-3">
        <div className="flex gap-1 items-center">
          <span className="typing-dot" /><span className="typing-dot" /><span className="typing-dot" />
          <span className="text-xs text-gray-500 ml-2">IBM Granite 4.0 thinking...</span>
        </div>
      </div>
    </div>
  )
}

function Message({ msg }) {
  const isUser = msg.role === 'user'
  const copyText = () => { navigator.clipboard.writeText(msg.content); toast.success('Copied!') }

  return (
    <div className={clsx('flex items-end gap-3 chat-msg-enter', isUser && 'flex-row-reverse')}>
      <div className={clsx(
        'flex h-8 w-8 items-center justify-center rounded-full flex-shrink-0',
        isUser ? 'bg-gray-700' : 'bg-primary-700'
      )}>
        {isUser ? <User size={14} className="text-white" /> : <Leaf size={14} className="text-white" />}
      </div>
      <div className={clsx(
        'max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed',
        isUser
          ? 'bg-primary-700/60 border border-primary-600/40 text-white rounded-br-sm'
          : 'bg-gray-800 border border-gray-700 text-gray-100 rounded-bl-sm'
      )}>
        {isUser ? (
          <p>{msg.content}</p>
        ) : (
          <div className="prose prose-invert prose-sm max-w-none">
            <ReactMarkdown>{msg.content}</ReactMarkdown>
          </div>
        )}

        {/* Meta */}
        {!isUser && (
          <div className="flex items-center gap-3 mt-2 pt-2 border-t border-gray-700/50">
            {msg.agent_used && (
              <span className="text-[10px] text-gray-500">🤖 {msg.agent_used}</span>
            )}
            {msg.sources?.length > 0 && (
              <span className="text-[10px] text-gray-500">📚 {msg.sources.slice(0,2).join(', ')}</span>
            )}
            <button onClick={copyText} className="ml-auto text-gray-600 hover:text-gray-400">
              <Copy size={12} />
            </button>
          </div>
        )}

        {/* Follow-up questions */}
        {!isUser && msg.follow_ups?.length > 0 && (
          <div className="mt-3 space-y-1">
            {msg.follow_ups.slice(0,2).map((q, i) => (
              <button key={i}
                className="block text-left text-xs text-primary-400 hover:text-primary-300 border border-primary-800/40 rounded-lg px-2.5 py-1.5 w-full hover:bg-primary-900/20 transition-all">
                💬 {q}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default function ChatPage() {
  const { t } = useTranslation()
  const farmer = useAuthStore(s => s.farmer)
  const [messages, setMessages]   = useState([])
  const [input, setInput]         = useState('')
  const [loading, setLoading]     = useState(false)
  const [sessionId, setSessionId] = useState(() => uuidv4())
  const [multiAgent, setMultiAgent] = useState(false)
  const [language, setLanguage]   = useState(farmer?.preferred_language || 'en')
  const bottomRef = useRef(null)

  const scrollBottom = () => bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  useEffect(scrollBottom, [messages, loading])

  const sendMessage = useCallback(async (text) => {
    const msg = text || input.trim()
    if (!msg || loading) return
    setInput('')

    setMessages(m => [...m, { role: 'user', content: msg, id: Date.now() }])
    setLoading(true)
    try {
      const fn = multiAgent ? chatAPI.sendMultiAgent : chatAPI.send
      const { data } = await fn(msg, sessionId, language)
      setMessages(m => [...m, {
        role: 'assistant',
        content: data.message,
        agent_used: data.agent_used,
        sources: data.sources,
        follow_ups: data.follow_up_questions,
        confidence: data.confidence,
        id: Date.now() + 1,
      }])
    } catch (err) {
      setMessages(m => [...m, {
        role: 'assistant',
        content: getFallbackChatReply(msg),
        agent_used: 'fallback',
        sources: ['Local fallback advice'],
        follow_ups: ['Ask about crop disease', 'Ask about weather advisory'],
        confidence: 0.7,
        id: Date.now() + 1,
      }])
    } finally {
      setLoading(false)
    }
  }, [input, loading, sessionId, language, multiAgent])

  const newChat = () => {
    setMessages([])
    setSessionId(uuidv4())
  }

  const handleKey = e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage() }
  }

  return (
    <div className="flex flex-col h-[calc(100vh-4rem-2.5rem)] max-h-[860px]">
      {/* Top bar */}
      <div className="flex items-center justify-between pb-4 border-b border-gray-800 mb-4">
        <div>
          <h1 className="text-lg font-bold text-white flex items-center gap-2">
            <Bot size={20} className="text-primary-400" /> {t('chat.title')}
          </h1>
          <p className="text-xs text-gray-500 mt-0.5">{t('chat.subtitle')}</p>
        </div>
        <div className="flex items-center gap-2">
          {/* Language */}
          <select
            value={language}
            onChange={e => setLanguage(e.target.value)}
            className="bg-gray-800 border border-gray-700 text-xs text-gray-300 rounded-lg px-2 py-1.5"
          >
            <option value="en">EN</option>
            <option value="hi">हि</option>
            <option value="od">ଓ</option>
          </select>
          {/* Multi-agent toggle */}
          <button
            onClick={() => setMultiAgent(v => !v)}
            className={clsx('flex items-center gap-1 text-xs px-3 py-1.5 rounded-lg border transition-all',
              multiAgent
                ? 'bg-amber-700/30 border-amber-700/50 text-amber-400'
                : 'bg-gray-800 border-gray-700 text-gray-400 hover:text-white'
            )}
          >
            <Zap size={12} /> Multi-Agent
          </button>
          {/* New chat */}
          <button onClick={newChat} className="btn-ghost text-xs flex items-center gap-1">
            <Plus size={14} /> New
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-4 pr-1">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center gap-6 py-8">
            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-primary-700/30 border border-primary-700/40">
              <Leaf size={28} className="text-primary-400" />
            </div>
            <div>
              <p className="text-gray-300 font-medium">Ask KrishiMitra AI anything about farming</p>
              <p className="text-xs text-gray-600 mt-1">Powered by IBM Granite 4.0 • 13 AI Agents • RAG Knowledge Base</p>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 w-full max-w-lg">
              {SUGGESTIONS.map((s, i) => (
                <button key={i} onClick={() => sendMessage(s)}
                  className="text-left text-xs text-gray-400 hover:text-white bg-gray-900 hover:bg-gray-800 border border-gray-800 hover:border-gray-600 rounded-xl px-3 py-2.5 transition-all">
                  {s}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map(msg => <Message key={msg.id} msg={msg} />)
        )}
        {loading && <TypingIndicator />}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="mt-4 border-t border-gray-800 pt-4">
        <div className="flex items-end gap-2 bg-gray-900 border border-gray-700 rounded-2xl p-2 focus-within:border-primary-600 transition-all">
          <textarea
            rows={1}
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKey}
            placeholder={t('chat.placeholder')}
            className="flex-1 bg-transparent text-sm text-gray-100 placeholder-gray-600 resize-none outline-none px-2 py-1 max-h-32 overflow-y-auto"
          />
          <button
            onClick={() => sendMessage()}
            disabled={!input.trim() || loading}
            className="flex items-center justify-center h-9 w-9 rounded-xl bg-primary-600 hover:bg-primary-500 disabled:opacity-40 disabled:cursor-not-allowed transition-all flex-shrink-0"
          >
            {loading ? <Loader2 size={16} className="animate-spin text-white" /> : <Send size={16} className="text-white" />}
          </button>
        </div>
        <p className="text-[10px] text-gray-700 text-center mt-2">{t('chat.powered_by')}</p>
      </div>
    </div>
  )
}
