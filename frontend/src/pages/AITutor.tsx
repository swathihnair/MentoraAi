import { useState, useEffect, useRef, useCallback } from 'react'
import {
  BookOpen, Send, Plus, Trash2, ChevronLeft, Loader2,
  ThumbsUp, ThumbsDown, Bot, User, AlertCircle, GraduationCap,
  FileText, Lightbulb, Sparkles, Brain, X,
} from 'lucide-react'
import api from '@/services/api'

// ─── Types ───────────────────────────────────────────────────────────────────

interface Conversation {
  id: string
  title: string
  subject?: string
  topic?: string
  created_at: string
  updated_at: string
}

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  context_sources?: { type: string; note?: string }[]
  was_helpful?: boolean | null
  created_at: string
}

interface Resource {
  id: string
  title: string
  processing_status: string
}

interface LearningMemory {
  weak_topics: { topic: string; subject?: string; occurrence_count: number }[]
  revision_suggestions: { topic: string; suggestion: string; priority: string }[]
  total_questions_asked: number
  topics_mastered: number
}

// ─── Markdown-lite renderer (bold, inline code, numbered lists, bullets) ─────

function renderContent(text: string) {
  const lines = text.split('\n')
  const elements: React.ReactNode[] = []
  let i = 0

  while (i < lines.length) {
    const line = lines[i]

    // Code block
    if (line.startsWith('```')) {
      const lang = line.slice(3).trim()
      const codeLines: string[] = []
      i++
      while (i < lines.length && !lines[i].startsWith('```')) {
        codeLines.push(lines[i])
        i++
      }
      elements.push(
        <pre key={i} className="bg-gray-900 text-green-300 rounded-lg p-3 my-2 text-xs overflow-x-auto font-mono leading-relaxed">
          <code>{codeLines.join('\n')}</code>
        </pre>
      )
      i++
      continue
    }

    // Heading
    if (line.startsWith('### ')) {
      elements.push(<h4 key={i} className="font-bold text-sm mt-3 mb-1">{inlineFormat(line.slice(4))}</h4>)
      i++; continue
    }
    if (line.startsWith('## ')) {
      elements.push(<h3 key={i} className="font-bold mt-3 mb-1">{inlineFormat(line.slice(3))}</h3>)
      i++; continue
    }

    // Bullet list
    if (line.match(/^[-*•] /)) {
      const items: string[] = []
      while (i < lines.length && lines[i].match(/^[-*•] /)) {
        items.push(lines[i].replace(/^[-*•] /, ''))
        i++
      }
      elements.push(
        <ul key={i} className="list-disc list-inside space-y-0.5 my-1 text-sm">
          {items.map((item, j) => <li key={j}>{inlineFormat(item)}</li>)}
        </ul>
      )
      continue
    }

    // Numbered list
    if (line.match(/^\d+\. /)) {
      const items: string[] = []
      while (i < lines.length && lines[i].match(/^\d+\. /)) {
        items.push(lines[i].replace(/^\d+\. /, ''))
        i++
      }
      elements.push(
        <ol key={i} className="list-decimal list-inside space-y-0.5 my-1 text-sm">
          {items.map((item, j) => <li key={j}>{inlineFormat(item)}</li>)}
        </ol>
      )
      continue
    }

    // Empty line = paragraph break
    if (line.trim() === '') {
      elements.push(<div key={i} className="h-1.5" />)
      i++; continue
    }

    // Normal paragraph
    elements.push(<p key={i} className="text-sm leading-relaxed">{inlineFormat(line)}</p>)
    i++
  }

  return <>{elements}</>
}

function inlineFormat(text: string): React.ReactNode {
  const parts = text.split(/(`[^`]+`|\*\*[^*]+\*\*)/g)
  return (
    <>
      {parts.map((part, i) => {
        if (part.startsWith('`') && part.endsWith('`'))
          return <code key={i} className="bg-gray-100 text-purple-700 px-1 rounded text-xs font-mono">{part.slice(1, -1)}</code>
        if (part.startsWith('**') && part.endsWith('**'))
          return <strong key={i}>{part.slice(2, -2)}</strong>
        return <span key={i}>{part}</span>
      })}
    </>
  )
}

// ─── Message Bubble ───────────────────────────────────────────────────────────

function MessageBubble({ msg, onFeedback }: {
  msg: Message
  onFeedback: (id: string, helpful: boolean) => void
}) {
  const isUser = msg.role === 'user'
  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
      {/* Avatar */}
      <div className={`shrink-0 w-8 h-8 rounded-full flex items-center justify-center border-2 border-ink shadow-[2px_2px_0px_#1a1a2e]
        ${isUser ? 'bg-cobalt text-white' : 'bg-teal-500 text-white'}`}>
        {isUser ? <User size={16} /> : <Bot size={16} />}
      </div>

      {/* Bubble */}
      <div className={`max-w-[80%] rounded-2xl px-4 py-3 border-2 border-ink shadow-[3px_3px_0px_#1a1a2e]
        ${isUser ? 'bg-cobalt text-white rounded-tr-sm' : 'bg-white rounded-tl-sm'}`}>
        {isUser
          ? <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</p>
          : renderContent(msg.content)
        }

        {/* Sources badge */}
        {!isUser && msg.context_sources && msg.context_sources.length > 0 && (
          <div className="mt-2 flex items-center gap-1 text-xs text-teal-600">
            <FileText size={10} /> Used study material context
          </div>
        )}

        {/* Feedback buttons (assistant only) */}
        {!isUser && (
          <div className="mt-2 flex items-center gap-2 border-t border-gray-100 pt-2">
            <span className="text-xs text-gray-400">Helpful?</span>
            <button
              onClick={() => onFeedback(msg.id, true)}
              className={`p-1 rounded hover:bg-green-50 transition-colors ${msg.was_helpful === true ? 'text-green-500' : 'text-gray-300'}`}
            >
              <ThumbsUp size={12} />
            </button>
            <button
              onClick={() => onFeedback(msg.id, false)}
              className={`p-1 rounded hover:bg-red-50 transition-colors ${msg.was_helpful === false ? 'text-red-500' : 'text-gray-300'}`}
            >
              <ThumbsDown size={12} />
            </button>
          </div>
        )}
      </div>
    </div>
  )
}

// ─── Suggested prompts ────────────────────────────────────────────────────────

const SUGGESTED_PROMPTS = [
  'Explain this concept step by step',
  'Give me a simple example',
  'What are the key points I should remember?',
  'Create a practice question for me',
  'Compare and contrast these two ideas',
  'Why does this work this way?',
]

// ─── Main Page ────────────────────────────────────────────────────────────────

export default function AITutor() {
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [activeConvId, setActiveConvId] = useState<string | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [subject, setSubject] = useState('')
  const [topic, setTopic] = useState('')
  const [resourceId, setResourceId] = useState('')
  const [resources, setResources] = useState<Resource[]>([])
  const [memory, setMemory] = useState<LearningMemory | null>(null)
  const [showMemory, setShowMemory] = useState(false)
  const [sending, setSending] = useState(false)
  const [loadingMsgs, setLoadingMsgs] = useState(false)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [error, setError] = useState('')
  const bottomRef = useRef<HTMLDivElement>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  // Load conversations + resources on mount
  useEffect(() => {
    loadConversations()
    loadResources()
    loadMemory()
  }, [])

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, sending])

  const loadConversations = async () => {
    try {
      const data = await api.listTutorConversations()
      setConversations(data)
    } catch {}
  }

  const loadResources = async () => {
    try {
      const data = await api.listResources()
      setResources(data.filter((r: Resource) => r.processing_status === 'completed'))
    } catch {}
  }

  const loadMemory = async () => {
    try {
      setMemory(await api.getLearningMemory())
    } catch {}
  }

  const dismissWeakTopic = async (topicName: string) => {
    try {
      await api.dismissWeakTopic(topicName)
      await loadMemory()
    } catch {
      setError('Could not update learning memory.')
    }
  }

  const openConversation = async (convId: string) => {
    setActiveConvId(convId)
    setLoadingMsgs(true)
    setError('')
    try {
      const msgs = await api.getTutorConversation(convId)
      setMessages(msgs)
    } catch {
      setError('Failed to load conversation.')
    } finally {
      setLoadingMsgs(false)
    }
  }

  const startNew = () => {
    setActiveConvId(null)
    setMessages([])
    setSubject('')
    setTopic('')
    setResourceId('')
    setError('')
  }

  const handleDelete = async (convId: string, e: React.MouseEvent) => {
    e.stopPropagation()
    if (!confirm('Delete this conversation?')) return
    try {
      await api.deleteTutorConversation(convId)
      setConversations(p => p.filter(c => c.id !== convId))
      if (activeConvId === convId) startNew()
    } catch {}
  }

  const sendMessage = async (text?: string) => {
    const msg = (text ?? input).trim()
    if (!msg || sending) return
    setInput('')
    setError('')
    setSending(true)

    // Optimistic user message
    const tempId = `temp-${Date.now()}`
    const optimistic: Message = {
      id: tempId,
      role: 'user',
      content: msg,
      created_at: new Date().toISOString(),
    }
    setMessages(p => [...p, optimistic])

    try {
      const res = await api.tutorChat({
        message: msg,
        conversation_id: activeConvId ?? undefined,
        subject: subject || undefined,
        topic: topic || undefined,
        resource_id: resourceId || undefined,
      })

      // Replace optimistic with real user msg + add assistant reply
      const userMsg: Message = { id: tempId, role: 'user', content: msg, created_at: new Date().toISOString() }
      const asstMsg: Message = {
        id: res.message_id,
        role: 'assistant',
        content: res.answer,
        context_sources: res.sources_used,
        was_helpful: null,
        created_at: new Date().toISOString(),
      }
      setMessages(p => [...p.filter(m => m.id !== tempId), userMsg, asstMsg])

      // Set / update conversation
      if (!activeConvId) {
        setActiveConvId(res.conversation_id)
        const newConv: Conversation = {
          id: res.conversation_id,
          title: res.conversation_title,
          subject: res.subject,
          topic: res.topic,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
        }
        setConversations(p => [newConv, ...p.filter(c => c.id !== res.conversation_id)])
      } else {
        setConversations(p => p.map(c =>
          c.id === res.conversation_id ? { ...c, updated_at: new Date().toISOString() } : c
        ))
      }
      loadMemory()
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Failed to send message.')
      setMessages(p => p.filter(m => m.id !== tempId))
    } finally {
      setSending(false)
      textareaRef.current?.focus()
    }
  }

  const handleFeedback = async (msgId: string, helpful: boolean) => {
    setMessages(p => p.map(m => m.id === msgId ? { ...m, was_helpful: helpful } : m))
    try {
      await api.submitTutorFeedback(msgId, helpful)
    } catch {}
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const activeConv = conversations.find(c => c.id === activeConvId)

  return (
    <div className="flex h-[calc(100vh-4rem)] max-w-7xl mx-auto border-2 border-ink rounded-2xl overflow-hidden shadow-[6px_6px_0px_#1a1a2e] bg-white">

      {/* ── Sidebar ── */}
      <div className={`${sidebarOpen ? 'w-72' : 'w-0'} flex-shrink-0 transition-all duration-200 overflow-hidden border-r-2 border-ink bg-paper flex flex-col`}>
        {/* Sidebar header */}
        <div className="p-4 border-b-2 border-ink flex items-center justify-between">
          <div className="flex items-center gap-2 font-black text-lg">
            <GraduationCap size={22} className="text-teal-500" /> Tutor
          </div>
          <button
            onClick={startNew}
            className="p-1.5 bg-cobalt text-white rounded-lg border border-ink hover:-translate-y-0.5 transition-transform"
            title="New chat"
          >
            <Plus size={16} />
          </button>
        </div>

        <div className="border-b border-ink/10 p-2">
          <button
            onClick={() => setShowMemory(p => !p)}
            className="w-full flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-semibold hover:bg-white"
          >
            <Brain size={16} className="text-teal-600" />
            Learning memory
            <span className="ml-auto text-xs text-gray-400">
              {memory?.total_questions_asked ?? 0} questions
            </span>
          </button>
          {showMemory && (
            <div className="mt-2 space-y-3 rounded-lg border border-ink/10 bg-white p-3">
              <p className="text-xs font-bold uppercase text-gray-500">Topics to review</p>
              {memory?.weak_topics.length ? memory.weak_topics.map(item => (
                <div key={item.topic} className="flex items-start gap-2 text-xs">
                  <span className="flex-1">{item.topic} · {item.occurrence_count} times</span>
                  <button
                    onClick={() => dismissWeakTopic(item.topic)}
                    title="Dismiss topic"
                    className="text-gray-400 hover:text-red-500"
                  >
                    <X size={13} />
                  </button>
                </div>
              )) : (
                <p className="text-xs text-gray-400">No weak topics recorded yet.</p>
              )}
              {memory?.revision_suggestions.slice(0, 3).map((item, index) => (
                <p key={`${item.topic}-${index}`} className="border-t border-gray-100 pt-2 text-xs text-gray-500">
                  {item.suggestion}
                </p>
              ))}
            </div>
          )}
        </div>

        {/* Conversation list */}
        <div className="flex-1 overflow-y-auto p-2 space-y-1">
          {conversations.length === 0 && (
            <p className="text-center text-xs text-gray-400 py-6">No conversations yet</p>
          )}
          {conversations.map(conv => (
            <button
              key={conv.id}
              onClick={() => openConversation(conv.id)}
              className={`w-full text-left px-3 py-2.5 rounded-lg border transition-all group flex items-start justify-between gap-2
                ${activeConvId === conv.id
                  ? 'bg-cobalt text-white border-cobalt'
                  : 'border-transparent hover:border-ink hover:bg-white'
                }`}
            >
              <div className="flex-1 min-w-0">
                <p className="text-sm font-semibold truncate">{conv.title}</p>
                {conv.subject && (
                  <p className={`text-xs truncate ${activeConvId === conv.id ? 'text-blue-200' : 'text-gray-400'}`}>
                    {[conv.subject, conv.topic].filter(Boolean).join(' › ')}
                  </p>
                )}
              </div>
              <button
                onClick={(e) => handleDelete(conv.id, e)}
                className={`opacity-0 group-hover:opacity-100 p-1 rounded transition-opacity ${activeConvId === conv.id ? 'hover:bg-blue-700' : 'hover:bg-red-50 text-red-400'}`}
              >
                <Trash2 size={12} />
              </button>
            </button>
          ))}
        </div>
      </div>

      {/* ── Main Chat Area ── */}
      <div className="flex-1 flex flex-col min-w-0">

        {/* Chat header */}
        <div className="border-b-2 border-ink px-4 py-3 flex items-center gap-3 bg-white shrink-0">
          <button
            onClick={() => setSidebarOpen(p => !p)}
            className="p-1.5 rounded-lg hover:bg-gray-100 border border-ink"
          >
            <ChevronLeft size={18} className={`transition-transform ${sidebarOpen ? '' : 'rotate-180'}`} />
          </button>

          <div className="flex-1 min-w-0">
            {activeConv ? (
              <>
                <h2 className="font-bold truncate">{activeConv.title}</h2>
                {activeConv.subject && (
                  <p className="text-xs text-gray-400">{[activeConv.subject, activeConv.topic].filter(Boolean).join(' › ')}</p>
                )}
              </>
            ) : (
              <h2 className="font-bold flex items-center gap-2">
                <Sparkles size={16} className="text-teal-500" /> New conversation
              </h2>
            )}
          </div>

          {/* Context controls */}
          <div className="flex items-center gap-2 shrink-0">
            <input
              value={subject}
              onChange={e => setSubject(e.target.value)}
              placeholder="Subject"
              className="hidden sm:block w-28 px-2 py-1 text-xs border-2 border-ink rounded-lg focus:outline-none focus:border-cobalt bg-white"
            />
            <input
              value={topic}
              onChange={e => setTopic(e.target.value)}
              placeholder="Topic"
              className="hidden sm:block w-28 px-2 py-1 text-xs border-2 border-ink rounded-lg focus:outline-none focus:border-cobalt bg-white"
            />
            {resources.length > 0 && (
              <select
                value={resourceId}
                onChange={e => setResourceId(e.target.value)}
                className="hidden md:block text-xs border-2 border-ink rounded-lg px-2 py-1 bg-white focus:outline-none focus:border-cobalt max-w-[140px]"
              >
                <option value="">No document</option>
                {resources.map(r => (
                  <option key={r.id} value={r.id}>{r.title}</option>
                ))}
              </select>
            )}
          </div>
        </div>

        {/* Error bar */}
        {error && (
          <div className="bg-red-50 border-b-2 border-red-200 px-4 py-2 text-red-700 text-sm flex items-center gap-2 shrink-0">
            <AlertCircle size={14} /> {error}
          </div>
        )}

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
          {loadingMsgs && (
            <div className="flex justify-center py-8 text-gray-400 gap-2">
              <Loader2 size={20} className="animate-spin" /> Loading…
            </div>
          )}

          {/* Welcome screen */}
          {!activeConvId && messages.length === 0 && !loadingMsgs && (
            <div className="flex flex-col items-center justify-center h-full text-center space-y-6 py-12">
              <div className="w-20 h-20 bg-teal-500 rounded-full flex items-center justify-center border-4 border-ink shadow-[6px_6px_0px_#1a1a2e]">
                <Bot size={40} className="text-white" />
              </div>
              <div>
                <h2 className="text-2xl font-black mb-1">Mentora AI Tutor</h2>
                <p className="text-gray-500 text-sm max-w-md">
                  Ask me anything about your subjects. I can explain concepts, give examples,
                  create practice questions, and reference your uploaded study materials.
                </p>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 max-w-xl w-full">
                {SUGGESTED_PROMPTS.map(prompt => (
                  <button
                    key={prompt}
                    onClick={() => sendMessage(prompt)}
                    className="text-left text-xs px-3 py-2.5 bg-white border-2 border-ink rounded-xl hover:bg-cobalt hover:text-white transition-colors shadow-[2px_2px_0px_#1a1a2e] font-medium flex items-start gap-1.5"
                  >
                    <Lightbulb size={12} className="shrink-0 mt-0.5" />
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Messages */}
          {messages.map(msg => (
            <MessageBubble key={msg.id} msg={msg} onFeedback={handleFeedback} />
          ))}

          {/* Thinking indicator */}
          {sending && (
            <div className="flex gap-3">
              <div className="w-8 h-8 rounded-full bg-teal-500 border-2 border-ink flex items-center justify-center shadow-[2px_2px_0px_#1a1a2e] shrink-0">
                <Bot size={16} className="text-white" />
              </div>
              <div className="bg-white border-2 border-ink rounded-2xl rounded-tl-sm px-4 py-3 shadow-[3px_3px_0px_#1a1a2e] flex items-center gap-2 text-gray-400 text-sm">
                <Loader2 size={14} className="animate-spin text-teal-500" />
                Thinking…
              </div>
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        {/* Input area */}
        <div className="border-t-2 border-ink p-3 bg-white shrink-0">
          {/* Mobile context controls */}
          <div className="flex gap-2 mb-2 sm:hidden">
            <input value={subject} onChange={e => setSubject(e.target.value)} placeholder="Subject"
              className="flex-1 px-2 py-1 text-xs border-2 border-ink rounded-lg focus:outline-none focus:border-cobalt" />
            <input value={topic} onChange={e => setTopic(e.target.value)} placeholder="Topic"
              className="flex-1 px-2 py-1 text-xs border-2 border-ink rounded-lg focus:outline-none focus:border-cobalt" />
          </div>

          <div className="flex gap-2 items-end">
            <textarea
              ref={textareaRef}
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask anything… (Enter to send, Shift+Enter for new line)"
              rows={2}
              className="flex-1 px-4 py-3 border-2 border-ink rounded-xl bg-white focus:outline-none focus:border-cobalt resize-none text-sm"
            />
            <button
              onClick={() => sendMessage()}
              disabled={!input.trim() || sending}
              className="p-3 bg-cobalt text-white rounded-xl border-2 border-ink shadow-[3px_3px_0px_#1a1a2e] hover:-translate-y-0.5 transition-transform disabled:opacity-40 disabled:translate-y-0 shrink-0"
            >
              {sending ? <Loader2 size={20} className="animate-spin" /> : <Send size={20} />}
            </button>
          </div>
          <p className="text-xs text-gray-400 mt-1 ml-1">
            Powered by Groq · llama-3.3-70b
            {resourceId && <span className="ml-2 text-teal-600">📎 Document context active</span>}
          </p>
        </div>
      </div>
    </div>
  )
}
