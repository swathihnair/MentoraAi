import { useState, useEffect, useRef, useCallback } from 'react'
import {
  BookOpen, Send, Plus, Trash2, ThumbsUp, ThumbsDown,
  ChevronRight, Brain, AlertTriangle, RefreshCw, X,
  MessageSquare, Lightbulb, ChevronDown, ChevronUp,
} from 'lucide-react'
import api from '../services/api'

// ── Types ─────────────────────────────────────────────────────────────────────

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  created_at: string
  was_helpful?: boolean | null
}

interface Conversation {
  id: string
  title: string
  subject?: string
  topic?: string
  created_at: string
  updated_at: string
  message_count: number
}

interface WeakTopic {
  topic: string
  subject?: string
  occurrence_count: number
  last_occurred: string
}

interface RevisionSuggestion {
  topic: string
  suggestion: string
  priority: 'high' | 'medium' | 'low'
}

interface LearningMemory {
  weak_topics: WeakTopic[]
  revision_suggestions: RevisionSuggestion[]
  total_questions_asked: number
  topics_mastered: number
}

// ── Lightweight markdown renderer (no deps) ───────────────────────────────────

function md(text: string): string {
  return text
    .replace(/```[\w]*\n?([\s\S]*?)```/g,
      '<pre class="bg-ink text-paper rounded-lg p-3 my-2 overflow-x-auto text-sm font-mono whitespace-pre-wrap"><code>$1</code></pre>')
    .replace(/`([^`]+)`/g,
      '<code class="bg-paper-dark border border-ink/20 rounded px-1 text-sm font-mono">$1</code>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/^### (.+)$/gm, '<h3 class="font-bold text-base mt-3 mb-1">$1</h3>')
    .replace(/^## (.+)$/gm, '<h2 class="font-bold text-lg mt-3 mb-1">$1</h2>')
    .replace(/^\|(.+)\|$/gm, row => {
      if (row.includes('---')) return ''
      const cells = row.split('|').filter(c => c.trim())
      return `<tr>${cells.map(c => `<td class="border border-ink/20 px-2 py-1 text-sm">${c.trim()}</td>`).join('')}</tr>`
    })
    .replace(/^[-•] (.+)$/gm, '<li class="ml-4 list-disc">$1</li>')
    .replace(/^\d+\. (.+)$/gm, '<li class="ml-4 list-decimal">$1</li>')
    .replace(/(<li[^>]*>[\s\S]*?<\/li>\n?)+/g, m => `<ul class="my-2 space-y-1">${m}</ul>`)
    .replace(/\n\n/g, '</p><p class="mb-2">')
    .replace(/\n/g, '<br/>')
}

// ── Typing indicator ──────────────────────────────────────────────────────────

function TypingIndicator() {
  return (
    <div className="flex gap-3 items-start">
      <div className="w-8 h-8 rounded-full bg-cobalt border-2 border-ink flex items-center justify-center flex-shrink-0">
        <Brain size={14} className="text-white" />
      </div>
      <div className="speech-bubble max-w-xs">
        <div className="flex gap-1 items-center h-5">
          {[0, 1, 2].map(i => (
            <span key={i} className="w-2 h-2 rounded-full bg-cobalt animate-bounce"
              style={{ animationDelay: `${i * 150}ms` }} />
          ))}
        </div>
      </div>
    </div>
  )
}

// ── Main page ─────────────────────────────────────────────────────────────────

export default function AITutor() {
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [activeConvoId, setActiveConvoId] = useState<string | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [subject, setSubject] = useState('')
  const [topic, setTopic] = useState('')
  const [isTyping, setIsTyping] = useState(false)
  const [loadingConvos, setLoadingConvos] = useState(true)
  const [loadingMsgs, setLoadingMsgs] = useState(false)
  const [memory, setMemory] = useState<LearningMemory | null>(null)
  const [showMemory, setShowMemory] = useState(false)
  const [showSidebar, setShowSidebar] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const bottomRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isTyping])

  const loadConversations = useCallback(async () => {
    try {
      setLoadingConvos(true)
      setConversations(await api.listConversations())
    } catch {
      setError('Could not load conversations.')
    } finally {
      setLoadingConvos(false)
    }
  }, [])

  const loadMemory = useCallback(async () => {
    try { setMemory(await api.getLearningMemory()) } catch { /* non-critical */ }
  }, [])

  useEffect(() => { loadConversations() }, [loadConversations])
  useEffect(() => { loadMemory() }, [loadMemory])

  const openConversation = async (id: string) => {
    setActiveConvoId(id)
    setLoadingMsgs(true)
    setError(null)
    try {
      const data = await api.getConversation(id)
      setMessages(data.messages)
      setSubject(data.subject ?? '')
      setTopic(data.topic ?? '')
    } catch {
      setError('Could not load conversation.')
    } finally {
      setLoadingMsgs(false)
    }
  }

  const startNew = () => {
    setActiveConvoId(null)
    setMessages([])
    setInput('')
    setSubject('')
    setTopic('')
    setError(null)
  }

  const deleteConvo = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation()
    try {
      await api.deleteConversation(id)
      if (activeConvoId === id) startNew()
      setConversations(prev => prev.filter(c => c.id !== id))
    } catch {
      setError('Could not delete.')
    }
  }

  const sendMessage = async () => {
    const text = input.trim()
    if (!text || isTyping) return
    setInput('')
    setError(null)

    const tempId = `temp-${Date.now()}`
    setMessages(prev => [...prev, {
      id: tempId, role: 'user', content: text,
      created_at: new Date().toISOString(),
    }])
    setIsTyping(true)

    try {
      const res = await api.sendChat({
        message: text,
        conversation_id: activeConvoId,
        subject: subject || null,
        topic: topic || null,
      })
      setMessages(prev => [
        ...prev.filter(m => m.id !== tempId),
        res.user_message,
        res.assistant_message,
      ])
      if (!activeConvoId || !conversations.find(c => c.id === res.conversation_id)) {
        setActiveConvoId(res.conversation_id)
        await loadConversations()
      } else {
        setActiveConvoId(res.conversation_id)
        setConversations(prev =>
          prev.map(c => c.id === res.conversation_id
            ? { ...c, message_count: c.message_count + 2, updated_at: new Date().toISOString() }
            : c
          ).sort((a, b) => new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime())
        )
      }
      if (res.weak_topics_updated?.length) loadMemory()
    } catch (err: any) {
      setError(err?.response?.data?.detail ?? 'Failed to send. Is the backend running?')
      setMessages(prev => prev.filter(m => m.id !== tempId))
    } finally {
      setIsTyping(false)
      inputRef.current?.focus()
    }
  }

  const handleKey = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage() }
  }

  const giveFeedback = async (msgId: string, helpful: boolean) => {
    try {
      await api.messageFeedback(msgId, { was_helpful: helpful })
      setMessages(prev => prev.map(m => m.id === msgId ? { ...m, was_helpful: helpful } : m))
    } catch { /* non-critical */ }
  }

  const dismissTopic = async (t: string) => {
    try {
      await api.dismissWeakTopic(t)
      setMemory(prev => prev ? {
        ...prev,
        weak_topics: prev.weak_topics.filter(w => w.topic !== t),
        revision_suggestions: prev.revision_suggestions.filter(
          s => s.topic.toLowerCase() !== t.toLowerCase()),
      } : prev)
    } catch { /* non-critical */ }
  }

  const quickPrompts = [
    'Explain dynamic programming with an example',
    'Difference between TCP and UDP',
    'How does a binary search tree work?',
    'Explain the OSI model layers',
    'What are SOLID principles?',
    'Give me a practice question on linked lists',
  ]

  const highPriorityTopics = memory?.revision_suggestions.filter(s => s.priority === 'high') ?? []

  return (
    <div className="flex h-[calc(100vh-5rem)] overflow-hidden">

      {/* ── Sidebar ── */}
      <aside className={`${showSidebar ? 'w-72' : 'w-0'} flex-shrink-0 overflow-hidden transition-all duration-200 flex flex-col border-r-3 border-ink bg-paper`}>
        <div className="p-3 border-b-3 border-ink">
          <button onClick={startNew} className="btn-comic w-full flex items-center justify-center gap-2 py-2">
            <Plus size={16} /> New Chat
          </button>
        </div>

        <div className="flex-1 overflow-y-auto">
          {loadingConvos ? (
            <div className="p-4 text-center text-sm text-ink-light">Loading…</div>
          ) : conversations.length === 0 ? (
            <div className="p-4 text-center text-ink-light text-sm">
              <MessageSquare size={24} className="mx-auto mb-2 opacity-40" />
              No conversations yet.
            </div>
          ) : conversations.map(c => (
            <div key={c.id} onClick={() => openConversation(c.id)}
              className={`group flex items-start gap-2 p-3 cursor-pointer border-b-2 border-ink/10 hover:bg-paper-dark transition-colors ${activeConvoId === c.id ? 'bg-cobalt/10 border-l-4 border-l-cobalt' : ''}`}>
              <MessageSquare size={14} className="mt-0.5 flex-shrink-0 text-ink-light" />
              <div className="flex-1 min-w-0">
                <p className="text-sm font-bold truncate">{c.title}</p>
                {c.subject && <p className="text-xs text-cobalt truncate">{c.subject}</p>}
                <p className="text-xs text-ink-light">{c.message_count} msgs</p>
              </div>
              <button onClick={e => deleteConvo(c.id, e)}
                className="opacity-0 group-hover:opacity-100 p-1 hover:text-tomato transition-all">
                <Trash2 size={12} />
              </button>
            </div>
          ))}
        </div>

        {/* Learning Memory panel */}
        <div className="border-t-3 border-ink">
          <button onClick={() => setShowMemory(!showMemory)}
            className="w-full flex items-center justify-between p-3 hover:bg-paper-dark transition-colors">
            <span className="flex items-center gap-2 text-sm font-bold">
              <Brain size={16} className="text-mustard" /> Learning Memory
              {memory && memory.weak_topics.length > 0 && (
                <span className="bg-tomato text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
                  {memory.weak_topics.length}
                </span>
              )}
            </span>
            {showMemory ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          </button>

          {showMemory && memory && (
            <div className="p-3 bg-paper-dark border-t-2 border-ink/20 max-h-56 overflow-y-auto space-y-2">
              <div className="flex gap-3 text-xs text-ink-light">
                <span>📚 {memory.total_questions_asked} questions</span>
                <span>✅ {memory.topics_mastered} mastered</span>
              </div>
              {memory.weak_topics.length > 0 ? (
                <>
                  <p className="text-xs font-bold text-tomato flex items-center gap-1">
                    <AlertTriangle size={12} /> Weak Topics
                  </p>
                  {memory.weak_topics.map(w => (
                    <div key={w.topic} className="flex items-center justify-between bg-paper rounded border-2 border-ink/20 px-2 py-1">
                      <span className="text-xs font-bold">{w.topic}</span>
                      <button onClick={() => dismissTopic(w.topic)} className="text-ink-light hover:text-tomato">
                        <X size={10} />
                      </button>
                    </div>
                  ))}
                </>
              ) : (
                <p className="text-xs text-teal font-bold">✨ No weak topics!</p>
              )}
            </div>
          )}
        </div>
      </aside>

      {/* ── Chat area ── */}
      <main className="flex-1 flex flex-col min-w-0 bg-paper">

        {/* Header */}
        <div className="flex items-center gap-3 p-4 border-b-3 border-ink">
          <button onClick={() => setShowSidebar(!showSidebar)}
            className="p-2 hover:bg-paper-dark rounded border-2 border-ink">
            <ChevronRight size={16} className={`transition-transform ${showSidebar ? 'rotate-180' : ''}`} />
          </button>
          <BookOpen size={24} className="text-cobalt" />
          <div className="flex-1">
            <h1 className="font-comic text-2xl leading-none">AI Tutor</h1>
            <p className="text-xs text-ink-light">Personalised, syllabus-aware learning assistant</p>
          </div>
          <div className="hidden md:flex items-center gap-2">
            <input value={subject} onChange={e => setSubject(e.target.value)}
              placeholder="Subject (e.g. DBMS)"
              className="text-sm border-2 border-ink rounded px-2 py-1 bg-paper-dark w-36 focus:outline-none focus:border-cobalt" />
            <input value={topic} onChange={e => setTopic(e.target.value)}
              placeholder="Topic (optional)"
              className="text-sm border-2 border-ink rounded px-2 py-1 bg-paper-dark w-32 focus:outline-none focus:border-cobalt" />
          </div>
        </div>

        {/* Error bar */}
        {error && (
          <div className="mx-4 mt-3 flex items-center gap-2 bg-tomato/10 border-2 border-tomato rounded-lg px-4 py-2 text-sm text-tomato">
            <AlertTriangle size={16} />
            <span className="flex-1">{error}</span>
            <button onClick={() => setError(null)}><X size={14} /></button>
          </div>
        )}

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-5">
          {!loadingMsgs && messages.length === 0 && (
            <div className="flex flex-col items-center justify-center h-full py-12 text-center">
              <div className="comic-panel p-8 max-w-lg w-full">
                <Brain size={48} className="text-cobalt mx-auto mb-4" />
                <h2 className="font-comic text-3xl mb-2">Ask Me Anything!</h2>
                <p className="text-ink-light mb-6">
                  I'm your personal AI tutor — syllabus-aware, adaptive, and always learning your weak spots.
                </p>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  {quickPrompts.map(p => (
                    <button key={p} onClick={() => { setInput(p); inputRef.current?.focus() }}
                      className="text-left text-sm p-3 rounded-lg border-2 border-ink hover:bg-cobalt/10 hover:border-cobalt transition-colors">
                      <Lightbulb size={12} className="inline mr-1 text-mustard" />
                      {p}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}

          {loadingMsgs && (
            <div className="flex justify-center py-12">
              <RefreshCw size={24} className="text-cobalt animate-spin" />
            </div>
          )}

          {messages.map(msg => (
            <div key={msg.id} className={`flex gap-3 items-start ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
              <div className={`w-8 h-8 rounded-full border-2 border-ink flex items-center justify-center flex-shrink-0 font-bold text-xs ${msg.role === 'user' ? 'bg-mustard text-ink' : 'bg-cobalt text-white'}`}>
                {msg.role === 'user' ? 'U' : <Brain size={14} />}
              </div>
              <div className={`max-w-[75%] flex flex-col gap-1 ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
                <div className={`rounded-2xl px-4 py-3 border-2 border-ink shadow-comic-sm ${msg.role === 'user' ? 'bg-cobalt text-white rounded-tr-sm' : 'bg-paper rounded-tl-sm'}`}>
                  {msg.role === 'assistant' ? (
                    <div className="prose prose-sm max-w-none text-ink leading-relaxed"
                      dangerouslySetInnerHTML={{ __html: `<p class="mb-2">${md(msg.content)}</p>` }} />
                  ) : (
                    <p className="whitespace-pre-wrap text-sm">{msg.content}</p>
                  )}
                </div>
                {msg.role === 'assistant' && !msg.id.startsWith('temp') && (
                  <div className="flex items-center gap-2 px-1">
                    <span className="text-xs text-ink-light">Helpful?</span>
                    <button onClick={() => giveFeedback(msg.id, true)}
                      className={`p-1 rounded transition-colors ${msg.was_helpful === true ? 'text-teal' : 'text-ink-light hover:text-teal'}`}>
                      <ThumbsUp size={14} />
                    </button>
                    <button onClick={() => giveFeedback(msg.id, false)}
                      className={`p-1 rounded transition-colors ${msg.was_helpful === false ? 'text-tomato' : 'text-ink-light hover:text-tomato'}`}>
                      <ThumbsDown size={14} />
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))}

          {isTyping && <TypingIndicator />}
          <div ref={bottomRef} />
        </div>

        {/* Weak-topic revision strip */}
        {highPriorityTopics.length > 0 && (
          <div className="border-t-2 border-ink/20 bg-tomato/5 px-4 py-2 flex items-center gap-3 overflow-x-auto">
            <span className="text-xs font-bold text-tomato flex-shrink-0 flex items-center gap-1">
              <AlertTriangle size={12} /> Revise:
            </span>
            {highPriorityTopics.slice(0, 3).map(s => (
              <button key={s.topic}
                onClick={() => setInput(`Can you help me revise ${s.topic}?`)}
                className="flex-shrink-0 text-xs bg-paper border-2 border-tomato text-tomato rounded-full px-3 py-1 hover:bg-tomato hover:text-white transition-colors">
                {s.topic}
              </button>
            ))}
          </div>
        )}

        {/* Input */}
        <div className="p-4 border-t-3 border-ink bg-paper">
          <div className="flex gap-3 items-end">
            <div className="flex-1">
              <textarea ref={inputRef} value={input}
                onChange={e => setInput(e.target.value)}
                onKeyDown={handleKey}
                placeholder="Ask a question… (Enter to send, Shift+Enter for new line)"
                rows={1} disabled={isTyping}
                className="input-comic w-full resize-none min-h-[48px] max-h-32 py-3 leading-relaxed"
                style={{ height: 'auto' }}
                onInput={e => {
                  const el = e.currentTarget
                  el.style.height = 'auto'
                  el.style.height = `${Math.min(el.scrollHeight, 128)}px`
                }} />
            </div>
            <button onClick={sendMessage} disabled={!input.trim() || isTyping}
              className="btn-comic p-3 flex-shrink-0 disabled:opacity-40 disabled:cursor-not-allowed">
              <Send size={20} />
            </button>
          </div>
          <p className="text-xs text-ink-light mt-1 text-center">
            {isTyping ? '🤔 Mentora is thinking…' : 'Enter to send · Shift+Enter for new line'}
          </p>
        </div>
      </main>
    </div>
  )
}
