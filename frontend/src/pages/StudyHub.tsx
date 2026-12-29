import { useState, useEffect, useRef } from 'react'
import {
  GraduationCap, Upload, Search, BookOpen, Zap, HelpCircle,
  Trash2, RefreshCw, FileText, Youtube, ExternalLink, Loader2,
  CheckCircle, XCircle, Clock, Plus, ArrowLeft, Star, AlertCircle,
  Image as ImageIcon,
} from 'lucide-react'
import api from '@/services/api'

// ─── Types ───────────────────────────────────────────────────────────────────

interface Resource {
  id: string
  title: string
  resource_type: string
  subject?: string
  topic?: string
  file_size?: number
  processing_status: 'pending' | 'processing' | 'completed' | 'failed'
  error_message?: string
  summary?: string
  created_at: string
  chunk_count: number
}

interface Flashcard {
  id: string
  front: string
  back: string
  difficulty?: string
}

interface QuizQuestion {
  id: string
  question_text: string
  options: string[]
  correct_answer: string
  explanation?: string
  points: number
}

interface Quiz {
  id: string
  title: string
  difficulty?: string
  time_limit_minutes?: number
  questions: QuizQuestion[]
}

interface Recommendation {
  type: string
  title: string
  description?: string
  url: string
  platform?: string
  why?: string
  thumbnail?: string
}

type Tab = 'resources' | 'search' | 'recommendations'
type StudyTool = 'summary' | 'flashcards' | 'quiz' | null

const ACCEPTED = '.pdf,.docx,.pptx,.png,.jpg,.jpeg,.bmp,.tiff,.tif,.webp,.gif'
const IMAGE_TYPES = new Set(['png', 'jpg', 'jpeg', 'bmp', 'tiff', 'tif', 'webp', 'gif'])

// ─── Helpers ─────────────────────────────────────────────────────────────────

function formatBytes(bytes?: number) {
  if (!bytes) return ''
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

function StatusBadge({ status }: { status: Resource['processing_status'] }) {
  const map = {
    pending:    { icon: Clock,       color: 'text-yellow-600 bg-yellow-50 border-yellow-200', label: 'Pending'    },
    processing: { icon: Loader2,     color: 'text-blue-600 bg-blue-50 border-blue-200',       label: 'Processing' },
    completed:  { icon: CheckCircle, color: 'text-green-600 bg-green-50 border-green-200',    label: 'Ready'      },
    failed:     { icon: XCircle,     color: 'text-red-600 bg-red-50 border-red-200',          label: 'Failed'     },
  }
  const { icon: Icon, color, label } = map[status] ?? map.pending
  return (
    <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full border text-xs font-medium ${color}`}>
      <Icon size={12} className={status === 'processing' ? 'animate-spin' : ''} />
      {label}
    </span>
  )
}

// ─── Upload Panel ─────────────────────────────────────────────────────────────

function FileIcon({ type }: { type: string }) {
  if (IMAGE_TYPES.has(type)) return <ImageIcon size={36} className="mx-auto text-purple-500" />
  if (type === 'pdf') return <FileText size={36} className="mx-auto text-red-500" />
  if (type === 'pptx') return <FileText size={36} className="mx-auto text-orange-500" />
  return <FileText size={36} className="mx-auto text-cobalt" />
}

function UploadPanel({ onUploaded }: { onUploaded: () => void }) {
  const fileRef = useRef<HTMLInputElement>(null)
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const [title, setTitle] = useState('')
  const [subject, setSubject] = useState('')
  const [topic, setTopic] = useState('')
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')

  const pickFile = (f: File) => {
    setFile(f)
    setTitle(f.name.replace(/\.[^.]+$/, ''))
    const ext = f.name.split('.').pop()?.toLowerCase() ?? ''
    if (IMAGE_TYPES.has(ext)) {
      setPreview(URL.createObjectURL(f))
    } else {
      setPreview(null)
    }
  }

  // Revoke object URLs whenever the preview changes and on unmount.
  useEffect(() => () => { if (preview) URL.revokeObjectURL(preview) }, [preview])

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    const f = e.dataTransfer.files[0]
    if (f) pickFile(f)
  }

  const handleFile = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0]
    if (f) pickFile(f)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!file || !title.trim()) return
    setError(''); setUploading(true)
    try {
      const fd = new FormData()
      fd.append('file', file)
      fd.append('title', title.trim())
      fd.append('subject', subject.trim())
      fd.append('topic', topic.trim())
      await api.uploadResource(fd)
      setFile(null); setPreview(null); setTitle(''); setSubject(''); setTopic('')
      onUploaded()
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Upload failed. Try again.')
    } finally { setUploading(false) }
  }

  const ext = file?.name.split('.').pop()?.toLowerCase() ?? ''

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div
        onDrop={handleDrop} onDragOver={(e) => e.preventDefault()}
        onClick={() => fileRef.current?.click()}
        className="border-3 border-dashed border-ink rounded-xl p-6 text-center cursor-pointer hover:bg-paper-dark transition-colors"
      >
        <input ref={fileRef} type="file" accept={ACCEPTED} className="hidden" onChange={handleFile} />
        {file ? (
          <div className="space-y-2">
            {preview
              ? <img src={preview} alt="preview" className="max-h-32 mx-auto rounded-lg border border-ink object-contain" />
              : <FileIcon type={ext} />
            }
            <p className="font-semibold text-sm">{file.name}</p>
            <p className="text-xs text-ink-light">{formatBytes(file.size)}</p>
          </div>
        ) : (
          <div className="space-y-2">
            <Upload size={36} className="mx-auto text-ink-light" />
            <p className="font-semibold">Drop your file here or click to browse</p>
            <p className="text-sm text-ink-light">PDF · DOCX · PPTX · PNG · JPG · BMP · TIFF · WEBP · GIF — max 50 MB</p>
          </div>
        )}
      </div>
      <input type="text" placeholder="Title *" value={title} onChange={(e) => setTitle(e.target.value)} required
        className="w-full px-4 py-2.5 border-2 border-ink rounded-lg bg-paper focus:outline-none focus:border-cobalt" />
      <div className="grid grid-cols-2 gap-3">
        <input type="text" placeholder="Subject (e.g. Physics)" value={subject} onChange={(e) => setSubject(e.target.value)}
          className="px-4 py-2.5 border-2 border-ink rounded-lg bg-paper focus:outline-none focus:border-cobalt" />
        <input type="text" placeholder="Topic (e.g. Thermodynamics)" value={topic} onChange={(e) => setTopic(e.target.value)}
          className="px-4 py-2.5 border-2 border-ink rounded-lg bg-paper focus:outline-none focus:border-cobalt" />
      </div>
      {error && <p className="text-red-600 text-sm flex items-center gap-1"><AlertCircle size={14} /> {error}</p>}
      <button type="submit" disabled={!file || !title.trim() || uploading}
        className="w-full py-3 bg-cobalt text-white font-bold rounded-lg border-2 border-ink shadow-[4px_4px_0px_#1a1a2e] hover:-translate-y-0.5 transition-transform disabled:opacity-50 flex items-center justify-center gap-2">
        {uploading ? <><Loader2 size={18} className="animate-spin" /> Uploading &amp; Processing…</> : <><Upload size={18} /> Upload &amp; Process</>}
      </button>
    </form>
  )
}

// ─── Resource Card ────────────────────────────────────────────────────────────

function ResourceCard({ resource, onDelete, onReprocess, onSelect }: {
  resource: Resource
  onDelete: (id: string) => void
  onReprocess: (id: string) => void
  onSelect: (r: Resource) => void
}) {
  const typeColors: Record<string, string> = {
    pdf:  'bg-red-100 text-red-700 border-red-200',
    docx: 'bg-blue-100 text-blue-700 border-blue-200',
    pptx: 'bg-orange-100 text-orange-700 border-orange-200',
    png:  'bg-purple-100 text-purple-700 border-purple-200',
    jpg:  'bg-purple-100 text-purple-700 border-purple-200',
    jpeg: 'bg-purple-100 text-purple-700 border-purple-200',
    bmp:  'bg-purple-100 text-purple-700 border-purple-200',
    tiff: 'bg-purple-100 text-purple-700 border-purple-200',
    tif:  'bg-purple-100 text-purple-700 border-purple-200',
    webp: 'bg-purple-100 text-purple-700 border-purple-200',
    gif:  'bg-purple-100 text-purple-700 border-purple-200',
  }
  return (
    <div className="bg-white border-2 border-ink rounded-xl p-4 shadow-[3px_3px_0px_#1a1a2e] hover:shadow-[5px_5px_0px_#1a1a2e] transition-shadow">
      <div className="flex items-start justify-between gap-2">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1 flex-wrap">
            <span className={`text-xs font-bold px-2 py-0.5 rounded border uppercase ${typeColors[resource.resource_type] ?? 'bg-gray-100 text-gray-700 border-gray-200'}`}>
              {IMAGE_TYPES.has(resource.resource_type) ? '🖼 ' : ''}{resource.resource_type}
            </span>
            <StatusBadge status={resource.processing_status} />
          </div>
          <h3 className="font-bold truncate">{resource.title}</h3>
          <p className="text-xs text-gray-500 mt-0.5">
            {[resource.subject, resource.topic].filter(Boolean).join(' › ')}
            {resource.chunk_count > 0 && ` · ${resource.chunk_count} chunks`}
            {resource.file_size ? ` · ${formatBytes(resource.file_size)}` : ''}
          </p>
          {resource.processing_status === 'failed' && resource.error_message && (
            <p className="text-xs text-red-500 mt-1 flex items-center gap-1">
              <AlertCircle size={10} /> {resource.error_message.slice(0, 80)}
            </p>
          )}
        </div>
        <div className="flex items-center gap-1 shrink-0">
          {resource.processing_status === 'failed' && (
            <button onClick={() => onReprocess(resource.id)} title="Retry"
              className="p-1.5 rounded hover:bg-gray-100 text-orange-500"><RefreshCw size={16} /></button>
          )}
          {resource.processing_status === 'completed' && (
            <button onClick={() => onSelect(resource)}
              className="px-3 py-1.5 bg-cobalt text-white text-xs font-bold rounded border border-ink shadow-[2px_2px_0px_#1a1a2e] hover:-translate-y-0.5 transition-transform">
              Open
            </button>
          )}
          <button onClick={() => onDelete(resource.id)} title="Delete"
            className="p-1.5 rounded hover:bg-red-50 text-red-500"><Trash2 size={16} /></button>
        </div>
      </div>
    </div>
  )
}

// ─── Resource Detail ──────────────────────────────────────────────────────────

function ResourceDetail({ resource, onBack }: { resource: Resource; onBack: () => void }) {
  const [activeTool, setActiveTool] = useState<StudyTool>(null)
  const [summary, setSummary] = useState<string | null>(resource.summary || null)
  const [loadingSummary, setLoadingSummary] = useState(false)
  const [flashcards, setFlashcards] = useState<Flashcard[]>([])
  const [loadingFC, setLoadingFC] = useState(false)
  const [flipped, setFlipped] = useState<Record<string, boolean>>({})
  const [quiz, setQuiz] = useState<Quiz | null>(null)
  const [loadingQuiz, setLoadingQuiz] = useState(false)
  const [answers, setAnswers] = useState<Record<string, string>>({})
  const [submitted, setSubmitted] = useState(false)
  const [loadingSubmit, setLoadingSubmit] = useState(false)
  const [fcCount, setFcCount] = useState(10)
  const [qCount, setQCount] = useState(5)
  const [qDiff, setQDiff] = useState('medium')
  const [error, setError] = useState('')

  const loadSummary = async (regen = false) => {
    setLoadingSummary(true); setError('')
    try { const d = await api.getSummary(resource.id, regen); setSummary(d.summary) }
    catch (e: any) { setError(e?.response?.data?.detail || 'Failed to generate summary') }
    finally { setLoadingSummary(false) }
  }

  const loadFlashcards = async () => {
    setLoadingFC(true); setError('')
    try { const d = await api.generateFlashcards(resource.id, fcCount); setFlashcards(d.flashcards) }
    catch (e: any) { setError(e?.response?.data?.detail || 'Failed to generate flashcards') }
    finally { setLoadingFC(false) }
  }

  const loadExisting = async () => {
    setLoadingFC(true)
    try { setFlashcards(await api.listFlashcards(resource.id)) }
    catch (e: any) { setError(e?.response?.data?.detail || 'Failed to load flashcards') }
    finally { setLoadingFC(false) }
  }

  const loadQuiz = async () => {
    setLoadingQuiz(true); setError(''); setSubmitted(false); setAnswers({})
    try { setQuiz(await api.generateQuiz(resource.id, qCount, qDiff)) }
    catch (e: any) { setError(e?.response?.data?.detail || 'Failed to generate quiz') }
    finally { setLoadingQuiz(false) }
  }

  const selectTool = (t: StudyTool) => {
    setActiveTool(activeTool === t ? null : t)
    setError('')
    if (t === 'flashcards') loadExisting()
  }

  const handleFlashcardFlip = (fc: Flashcard) => {
    const isNowFlipped = !flipped[fc.id]
    setFlipped(p => ({ ...p, [fc.id]: isNowFlipped }))
    if (isNowFlipped) {
      api.reviewFlashcard(fc.id, true).catch((e: any) => {
        setError(e?.response?.data?.detail || 'Failed to save flashcard review')
      })
    }
  }

  const handleQuizSubmit = async () => {
    if (!quiz) return
    setLoadingSubmit(true)
    setError('')
    try {
      await api.submitQuizAttempt(quiz.id, answers)
      setSubmitted(true)
    } catch (e: any) {
      setError(e?.response?.data?.detail || 'Failed to save quiz attempt')
    } finally {
      setLoadingSubmit(false)
    }
  }

  const score = quiz ? quiz.questions.filter(q => answers[q.id] === q.correct_answer).length : 0
  const diffColor: Record<string, string> = { easy: 'text-green-600 bg-green-50', medium: 'text-yellow-600 bg-yellow-50', hard: 'text-red-600 bg-red-50' }

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="bg-white border-2 border-ink rounded-xl p-4 flex items-center gap-3 shadow-[3px_3px_0px_#1a1a2e]">
        <button onClick={onBack} className="p-2 hover:bg-gray-100 rounded-lg"><ArrowLeft size={20} /></button>
        <div className="flex-1">
          <h2 className="font-bold text-lg">{resource.title}</h2>
          <p className="text-sm text-gray-500">{[resource.subject, resource.topic].filter(Boolean).join(' › ')} · {resource.chunk_count} chunks indexed</p>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border-2 border-red-200 rounded-lg p-3 text-red-700 text-sm flex items-center gap-2">
          <AlertCircle size={16} /> {error}
        </div>
      )}

      {/* Tool Buttons */}
      <div className="grid grid-cols-3 gap-3">
        {([
          { id: 'summary' as StudyTool,    icon: BookOpen,   label: 'Summary',    active: 'bg-teal-500 text-white'   },
          { id: 'flashcards' as StudyTool, icon: Zap,        label: 'Flashcards', active: 'bg-yellow-400 text-ink'   },
          { id: 'quiz' as StudyTool,       icon: HelpCircle, label: 'Quiz',       active: 'bg-cobalt text-white'     },
        ] as const).map(({ id, icon: Icon, label, active }) => (
          <button key={id} onClick={() => selectTool(id)}
            className={`flex flex-col items-center gap-2 py-4 rounded-xl border-2 border-ink font-bold text-sm transition-all shadow-[3px_3px_0px_#1a1a2e] hover:-translate-y-0.5
              ${activeTool === id ? active : 'bg-white hover:bg-gray-50'}`}>
            <Icon size={22} />{label}
          </button>
        ))}
      </div>

      {/* Summary */}
      {activeTool === 'summary' && (
        <div className="bg-white border-2 border-ink rounded-xl p-5 shadow-[3px_3px_0px_#1a1a2e] space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-lg flex items-center gap-2"><BookOpen size={18} /> AI Summary</h3>
            <div className="flex gap-2">
              {!summary && !loadingSummary && (
                <button onClick={() => loadSummary(false)}
                  className="text-xs px-3 py-1.5 bg-cobalt text-white border-2 border-ink rounded-lg flex items-center gap-1">
                  <Zap size={12} /> Generate
                </button>
              )}
              {summary && (
                <button onClick={() => loadSummary(true)} disabled={loadingSummary}
                  className="text-xs px-3 py-1.5 border-2 border-ink rounded-lg hover:bg-gray-50 flex items-center gap-1">
                  <RefreshCw size={12} className={loadingSummary ? 'animate-spin' : ''} /> Regenerate
                </button>
              )}
            </div>
          </div>
          {loadingSummary && <div className="flex items-center gap-2 text-gray-500 text-sm py-4"><Loader2 size={18} className="animate-spin" /> Generating summary…</div>}
          {summary && !loadingSummary && (
            <div className="text-sm leading-relaxed whitespace-pre-wrap bg-gray-50 rounded-lg p-4">{summary}</div>
          )}
        </div>
      )}

      {/* Flashcards */}
      {activeTool === 'flashcards' && (
        <div className="bg-white border-2 border-ink rounded-xl p-5 shadow-[3px_3px_0px_#1a1a2e] space-y-4">
          <div className="flex items-center justify-between flex-wrap gap-2">
            <h3 className="font-bold text-lg flex items-center gap-2"><Zap size={18} /> Flashcards</h3>
            <div className="flex items-center gap-2">
              <select value={fcCount} onChange={(e) => setFcCount(Number(e.target.value))}
                className="border-2 border-ink rounded px-2 py-1 text-sm bg-white">
                {[5,10,15,20].map(n => <option key={n} value={n}>{n} cards</option>)}
              </select>
              <button onClick={loadFlashcards} disabled={loadingFC}
                className="px-3 py-1.5 bg-yellow-400 text-ink font-bold text-sm border-2 border-ink rounded-lg flex items-center gap-1 hover:-translate-y-0.5 transition-transform disabled:opacity-50">
                {loadingFC ? <Loader2 size={14} className="animate-spin" /> : <Plus size={14} />} Generate
              </button>
            </div>
          </div>
          {loadingFC && <div className="flex items-center gap-2 text-gray-500 text-sm py-4"><Loader2 size={18} className="animate-spin" /> Generating flashcards…</div>}
          {flashcards.length > 0 && (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {flashcards.map((fc) => (
                <div key={fc.id} onClick={() => handleFlashcardFlip(fc)}
                  className="cursor-pointer border-2 border-ink rounded-xl p-4 min-h-[100px] flex flex-col justify-between hover:shadow-[4px_4px_0px_#1a1a2e] transition-shadow"
                  style={{ background: flipped[fc.id] ? '#dbeafe' : '#fff' }}>
                  <p className="text-sm font-medium leading-relaxed">{flipped[fc.id] ? fc.back : fc.front}</p>
                  <div className="flex items-center justify-between mt-2">
                    <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${diffColor[fc.difficulty ?? 'medium'] ?? ''}`}>{fc.difficulty ?? 'medium'}</span>
                    <span className="text-xs text-gray-400">{flipped[fc.id] ? '← back' : 'tap to flip →'}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
          {!loadingFC && flashcards.length === 0 && (
            <p className="text-gray-400 text-sm text-center py-4">No flashcards yet — click Generate.</p>
          )}
        </div>
      )}

      {/* Quiz */}
      {activeTool === 'quiz' && (
        <div className="bg-white border-2 border-ink rounded-xl p-5 shadow-[3px_3px_0px_#1a1a2e] space-y-4">
          <div className="flex items-center justify-between flex-wrap gap-2">
            <h3 className="font-bold text-lg flex items-center gap-2"><HelpCircle size={18} /> Quiz</h3>
            <div className="flex items-center gap-2 flex-wrap">
              <select value={qCount} onChange={(e) => setQCount(Number(e.target.value))}
                className="border-2 border-ink rounded px-2 py-1 text-sm bg-white">
                {[3,5,8,10].map(n => <option key={n} value={n}>{n} Qs</option>)}
              </select>
              <select value={qDiff} onChange={(e) => setQDiff(e.target.value)}
                className="border-2 border-ink rounded px-2 py-1 text-sm bg-white">
                <option value="easy">Easy</option><option value="medium">Medium</option><option value="hard">Hard</option>
              </select>
              <button onClick={loadQuiz} disabled={loadingQuiz}
                className="px-3 py-1.5 bg-cobalt text-white font-bold text-sm border-2 border-ink rounded-lg flex items-center gap-1 hover:-translate-y-0.5 transition-transform disabled:opacity-50">
                {loadingQuiz ? <Loader2 size={14} className="animate-spin" /> : <HelpCircle size={14} />} Generate
              </button>
            </div>
          </div>
          {loadingQuiz && <div className="flex items-center gap-2 text-gray-500 text-sm py-4"><Loader2 size={18} className="animate-spin" /> Generating quiz…</div>}
          {quiz && !loadingQuiz && (
            <div className="space-y-4">
              {submitted && (
                <div className="bg-cobalt text-white rounded-xl p-4 text-center">
                  <p className="text-2xl font-bold">{score} / {quiz.questions.length}</p>
                  <p className="text-sm opacity-80">{score === quiz.questions.length ? '🎉 Perfect!' : score >= quiz.questions.length * 0.7 ? '👍 Great job!' : '📚 Keep studying!'}</p>
                </div>
              )}
              {quiz.questions.map((q, qi) => (
                <div key={q.id} className="border-2 border-ink rounded-xl p-4 space-y-2">
                  <p className="font-semibold text-sm">{qi + 1}. {q.question_text}</p>
                  <div className="space-y-1.5">
                    {q.options.map((opt) => {
                      let cls = 'border-2 border-ink rounded-lg px-3 py-2 text-sm text-left w-full transition-colors '
                      if (submitted) {
                        if (opt === q.correct_answer) cls += 'bg-green-100 border-green-400 font-semibold'
                        else if (opt === answers[q.id]) cls += 'bg-red-100 border-red-400'
                        else cls += 'bg-white opacity-60'
                      } else {
                        cls += answers[q.id] === opt ? 'bg-cobalt text-white border-cobalt' : 'bg-white hover:bg-gray-50 cursor-pointer'
                      }
                      return (
                        <button key={opt} disabled={submitted} onClick={() => setAnswers(p => ({ ...p, [q.id]: opt }))} className={cls}>{opt}</button>
                      )
                    })}
                  </div>
                  {submitted && q.explanation && (
                    <p className="text-xs text-gray-500 bg-gray-50 rounded p-2">💡 {q.explanation}</p>
                  )}
                </div>
              ))}
              {!submitted ? (
                <button onClick={handleQuizSubmit} disabled={loadingSubmit || Object.keys(answers).length < quiz.questions.length}
                  className="w-full py-3 bg-cobalt text-white font-bold rounded-xl border-2 border-ink shadow-[4px_4px_0px_#1a1a2e] hover:-translate-y-0.5 transition-transform disabled:opacity-50">
                  {loadingSubmit ? <span className="flex items-center justify-center gap-2"><Loader2 size={16} className="animate-spin" /> Saving...</span> : 'Submit Quiz'}
                </button>
              ) : (
                <button onClick={loadQuiz}
                  className="w-full py-3 bg-white font-bold rounded-xl border-2 border-ink hover:bg-gray-50 transition-colors flex items-center justify-center gap-2">
                  <RefreshCw size={16} /> New Quiz
                </button>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

// ─── RAG Search ───────────────────────────────────────────────────────────────

function RAGSearchPanel({ resources }: { resources: Resource[] }) {
  const [question, setQuestion] = useState('')
  const [resourceId, setResourceId] = useState('')
  const [includeWeb, setIncludeWeb] = useState(true)
  const [result, setResult] = useState<{ answer: string; sources: any[]; web_results: any[] } | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const ready = resources.filter(r => r.processing_status === 'completed')

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!question.trim()) return
    setLoading(true); setError(''); setResult(null)
    try {
      const data = await api.ragSearch(question.trim(), resourceId || undefined, includeWeb)
      setResult(data)
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Search failed. Try again.')
    } finally { setLoading(false) }
  }

  return (
    <div className="space-y-4">
      <div className="bg-white border-2 border-ink rounded-xl p-5 shadow-[3px_3px_0px_#1a1a2e]">
        <h2 className="font-bold text-lg mb-1 flex items-center gap-2"><Search size={20} /> Search</h2>
        <p className="text-sm text-gray-500 mb-4">Search all your uploaded materials and the internet, or choose one document.</p>
        <form onSubmit={handleSearch} className="space-y-3">
          <textarea value={question} onChange={(e) => setQuestion(e.target.value)} rows={3}
            placeholder="Ask anything — searches your documents + the web…"
            className="w-full px-4 py-3 border-2 border-ink rounded-xl bg-white focus:outline-none focus:border-cobalt resize-none text-sm" />
          <div className="flex gap-3 flex-wrap items-center">
            <select value={resourceId} onChange={(e) => setResourceId(e.target.value)}
              className="flex-1 min-w-0 border-2 border-ink rounded-lg px-3 py-2 text-sm bg-white focus:outline-none focus:border-cobalt">
              <option value="">All documents</option>
              {ready.map(r => <option key={r.id} value={r.id}>{r.title}</option>)}
            </select>
            <label className="flex items-center gap-1.5 text-sm font-medium cursor-pointer select-none whitespace-nowrap">
              <input type="checkbox" checked={includeWeb} onChange={e => setIncludeWeb(e.target.checked)}
                className="w-4 h-4 accent-cobalt" />
              🌐 Web search
            </label>
            <button type="submit" disabled={!question.trim() || loading}
              className="px-5 py-2 bg-cobalt text-white font-bold rounded-lg border-2 border-ink shadow-[3px_3px_0px_#1a1a2e] hover:-translate-y-0.5 transition-transform disabled:opacity-50 flex items-center gap-2">
              {loading ? <Loader2 size={16} className="animate-spin" /> : <Search size={16} />} Search
            </button>
          </div>
        </form>
      </div>

      {error && <div className="bg-red-50 border-2 border-red-200 rounded-lg p-3 text-red-700 text-sm flex items-center gap-2"><AlertCircle size={16} /> {error}</div>}

      {loading && (
        <div className="bg-white border-2 border-ink rounded-xl p-6 shadow-[3px_3px_0px_#1a1a2e] flex items-center gap-3 text-gray-500">
          <Loader2 size={20} className="animate-spin text-cobalt" />
          <span>Searching documents{includeWeb ? ' and web' : ''}…</span>
        </div>
      )}

      {result && (
        <div className="space-y-3">
          {/* AI Answer */}
          <div className="bg-white border-2 border-ink rounded-xl p-5 shadow-[3px_3px_0px_#1a1a2e]">
            <h3 className="font-bold mb-3 flex items-center gap-2">
              <BookOpen size={16} className="text-cobalt" /> Search overview
            </h3>
            <div className="text-sm leading-relaxed whitespace-pre-wrap">{result.answer}</div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {/* Document Sources */}
            {result.sources.length > 0 && (
              <div className="bg-white border-2 border-ink rounded-xl p-4 shadow-[3px_3px_0px_#1a1a2e]">
                <h3 className="font-bold mb-3 text-sm flex items-center gap-2">
                  <FileText size={14} className="text-blue-500" /> From Your Documents
                </h3>
                <div className="space-y-2">
                  {result.sources.map((s: any, i: number) => (
                    <div key={i} className="bg-gray-50 rounded-lg p-3 text-xs space-y-1">
                      <div className="flex items-center justify-between">
                        <span className="font-semibold truncate">{s.title}</span>
                        <span className="text-gray-400 ml-2 shrink-0">{(s.relevance * 100).toFixed(0)}% match</span>
                      </div>
                      <p className="text-gray-500 leading-relaxed line-clamp-3">{s.excerpt}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Web Results */}
            {result.web_results && result.web_results.length > 0 && (
              <div className="bg-white border-2 border-ink rounded-xl p-4 shadow-[3px_3px_0px_#1a1a2e]">
                <h3 className="font-bold mb-3 text-sm flex items-center gap-2">
                  <ExternalLink size={14} className="text-green-500" /> From the Internet
                </h3>
                <div className="space-y-2">
                  {result.web_results.map((r: any, i: number) => (
                    <a key={i} href={r.url} target="_blank" rel="noopener noreferrer"
                      className="block bg-gray-50 rounded-lg p-3 text-xs hover:bg-blue-50 transition-colors group">
                      <div className="flex items-start justify-between gap-1">
                        <p className="font-semibold group-hover:text-cobalt transition-colors line-clamp-1">{r.title}</p>
                        <ExternalLink size={10} className="text-gray-300 shrink-0 mt-0.5" />
                      </div>
                      <p className="text-gray-400 mt-0.5 text-xs">{r.source}</p>
                      <p className="text-gray-500 leading-relaxed mt-1 line-clamp-2">{r.snippet}</p>
                    </a>
                  ))}
                </div>
              </div>
            )}
          </div>

          {includeWeb && (!result.web_results || result.web_results.length === 0) && (
            <div className="bg-blue-50 border-2 border-blue-200 rounded-lg p-3 text-blue-700 text-sm">
              No internet results were returned. Internet search may be unavailable; your uploaded-material results are shown separately.
            </div>
          )}

          {!includeWeb && result.sources.length === 0 && (!result.web_results || result.web_results.length === 0) && (
            <div className="bg-yellow-50 border-2 border-yellow-200 rounded-lg p-3 text-yellow-700 text-sm">
              No results found. Try uploading documents or rephrasing your question.
            </div>
          )}
        </div>
      )}

      {ready.length === 0 && !result && (
        <div className="bg-white border-2 border-ink rounded-xl p-8 text-center text-gray-400 shadow-[3px_3px_0px_#1a1a2e]">
          <FileText size={36} className="mx-auto mb-2 opacity-30" />
          <p className="font-medium">No documents uploaded yet</p>
          <p className="text-sm mt-1">You can still search — web results will be shown</p>
        </div>
      )}
    </div>
  )
}

// ─── Recommendations ──────────────────────────────────────────────────────────

function RecommendationsPanel() {
  const [topic, setTopic] = useState('')
  const [subject, setSubject] = useState('')
  const [types, setTypes] = useState({ youtube: true, course: true, book: true })
  const [results, setResults] = useState<Recommendation[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const hasSelectedType = Object.values(types).some(Boolean)

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!topic.trim()) return
    setLoading(true); setError(''); setResults([])
    const typeStr = Object.entries(types).filter(([, v]) => v).map(([k]) => k).join(',')
    try { setResults((await api.getRecommendations(topic.trim(), subject.trim(), typeStr)).recommendations || []) }
    catch (err: any) { setError(err?.response?.data?.detail || 'Failed to fetch recommendations.') }
    finally { setLoading(false) }
  }

  const typeIcon: Record<string, React.ReactNode> = {
    youtube: <Youtube size={14} className="text-red-500" />,
    course:  <Star size={14} className="text-yellow-500" />,
    book:    <BookOpen size={14} className="text-blue-500" />,
  }

  return (
    <div className="space-y-4">
      <div className="bg-white border-2 border-ink rounded-xl p-5 shadow-[3px_3px_0px_#1a1a2e]">
        <h2 className="font-bold text-lg mb-4 flex items-center gap-2"><Star size={20} /> Resource Recommendations</h2>
        <form onSubmit={handleSearch} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <input type="text" value={topic} onChange={(e) => setTopic(e.target.value)} placeholder="Topic * (e.g. Machine Learning)" required
              className="px-4 py-2.5 border-2 border-ink rounded-lg bg-white focus:outline-none focus:border-cobalt" />
            <input type="text" value={subject} onChange={(e) => setSubject(e.target.value)} placeholder="Subject (optional)"
              className="px-4 py-2.5 border-2 border-ink rounded-lg bg-white focus:outline-none focus:border-cobalt" />
          </div>
          <div className="flex items-center gap-4 flex-wrap">
            {(['youtube', 'course', 'book'] as const).map(t => (
              <label key={t} className="flex items-center gap-1.5 cursor-pointer select-none text-sm font-medium capitalize">
                <input type="checkbox" checked={types[t]} onChange={(e) => setTypes(p => ({ ...p, [t]: e.target.checked }))} className="w-4 h-4 accent-cobalt" />
                {typeIcon[t]} {t}s
              </label>
            ))}
            <button type="submit" disabled={!topic.trim() || !hasSelectedType || loading}
              className="ml-auto px-5 py-2 bg-cobalt text-white font-bold rounded-lg border-2 border-ink shadow-[3px_3px_0px_#1a1a2e] hover:-translate-y-0.5 transition-transform disabled:opacity-50 flex items-center gap-2">
              {loading ? <Loader2 size={16} className="animate-spin" /> : <Search size={16} />} Find Resources
            </button>
          </div>
        </form>
      </div>
      {error && <div className="bg-red-50 border-2 border-red-200 rounded-lg p-3 text-red-700 text-sm flex items-center gap-2"><AlertCircle size={16} /> {error}</div>}
      {results.length > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {results.map((rec, i) => (
            <a key={i} href={rec.url} target="_blank" rel="noopener noreferrer"
              className="bg-white border-2 border-ink rounded-xl p-4 shadow-[3px_3px_0px_#1a1a2e] hover:shadow-[5px_5px_0px_#1a1a2e] transition-shadow block group">
              <div className="flex items-start gap-3">
                {rec.thumbnail
                  ? <img src={rec.thumbnail} alt="" className="w-20 h-14 object-cover rounded border border-ink shrink-0" />
                  : <div className="w-20 h-14 bg-gray-100 rounded border border-ink flex items-center justify-center shrink-0">{typeIcon[rec.type]}</div>
                }
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-1.5 mb-1">
                    <span className="text-xs font-bold uppercase text-gray-400">{rec.platform || rec.type}</span>
                    {typeIcon[rec.type]}
                  </div>
                  <p className="font-semibold text-sm line-clamp-2 group-hover:text-cobalt transition-colors">{rec.title}</p>
                  {rec.why && <p className="text-xs text-gray-400 mt-1 line-clamp-2">{rec.why}</p>}
                </div>
                <ExternalLink size={14} className="text-gray-300 shrink-0 mt-1" />
              </div>
            </a>
          ))}
        </div>
      )}
    </div>
  )
}

// ─── Main Page ────────────────────────────────────────────────────────────────

export default function StudyHub() {
  const [tab, setTab] = useState<Tab>('resources')
  const [resources, setResources] = useState<Resource[]>([])
  const [loadingResources, setLoadingResources] = useState(true)
  const [showUpload, setShowUpload] = useState(false)
  const [selected, setSelected] = useState<Resource | null>(null)
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null)
  const needsPollingRef = useRef(false)
  const [pageError, setPageError] = useState('')

  const fetchResources = async () => {
    try {
      const loaded: Resource[] = await api.listResources()
      setResources(loaded)
      needsPollingRef.current = loaded.some(
        r => r.processing_status === 'pending' || r.processing_status === 'processing'
      )
      setPageError('')
    } catch (e: any) {
      setPageError(e?.response?.data?.detail || 'Could not load your materials. Check your connection and sign-in.')
    }
    finally { setLoadingResources(false) }
  }

  useEffect(() => {
    void fetchResources()
    pollRef.current = setInterval(() => {
      if (needsPollingRef.current) void fetchResources()
    }, 4000)
    return () => { if (pollRef.current) clearInterval(pollRef.current) }
  }, [])

  const handleDelete = async (id: string) => {
    if (!confirm('Delete this resource?')) return
    try {
      await api.deleteResource(id)
      setResources(p => p.filter(r => r.id !== id))
      if (selected?.id === id) setSelected(null)
    } catch (e: any) {
      setPageError(e?.response?.data?.detail || 'Failed to delete this material.')
    }
  }

  const handleReprocess = async (id: string) => {
    try {
      await api.processResource(id)
      await fetchResources()
    } catch (e: any) {
      setPageError(e?.response?.data?.detail || 'Failed to reprocess this material.')
    }
  }

  const tabs: { id: Tab; label: string; icon: React.ReactNode }[] = [
    { id: 'resources',       label: 'My Materials', icon: <FileText size={16} /> },
    { id: 'search',          label: 'Search',       icon: <Search size={16} />   },
    { id: 'recommendations', label: 'Discover',     icon: <Star size={16} />     },
  ]

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* Page Header */}
      <div className="bg-white border-2 border-ink rounded-xl p-6 shadow-[4px_4px_0px_#1a1a2e] flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="text-4xl font-black mb-1 flex items-center gap-3">
            <GraduationCap size={40} className="text-teal-500" /> Study Hub
          </h1>
          <p className="text-gray-500">Upload documents · Search with AI · Generate study tools</p>
        </div>
        <button onClick={() => { setShowUpload(!showUpload); setTab('resources') }}
          className="flex items-center gap-2 px-5 py-3 bg-cobalt text-white font-bold rounded-xl border-2 border-ink shadow-[4px_4px_0px_#1a1a2e] hover:-translate-y-0.5 transition-transform">
          <Plus size={18} /> Upload Material
        </button>
      </div>

      {pageError && (
        <div role="alert" className="bg-red-50 border-2 border-red-200 rounded-lg p-3 text-red-700 text-sm flex items-center gap-2">
          <AlertCircle size={16} /> {pageError}
        </div>
      )}

      {/* Upload Panel */}
      {showUpload && (
        <div className="bg-white border-2 border-ink rounded-xl p-6 shadow-[4px_4px_0px_#1a1a2e]">
          <h2 className="font-bold text-lg mb-4 flex items-center gap-2"><Upload size={18} /> Upload New Material</h2>
          <UploadPanel onUploaded={() => { fetchResources(); setShowUpload(false) }} />
        </div>
      )}

      {/* Tabs */}
      <div className="flex gap-2 border-b-2 border-ink">
        {tabs.map(t => (
          <button key={t.id} onClick={() => { setTab(t.id); setSelected(null) }}
            className={`flex items-center gap-1.5 px-4 py-2.5 font-semibold text-sm rounded-t-lg border-2 border-b-0 border-ink transition-colors
              ${tab === t.id ? 'bg-cobalt text-white' : 'bg-white hover:bg-gray-50'}`}>
            {t.icon} {t.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {tab === 'resources' && (
        selected ? (
          <ResourceDetail resource={selected} onBack={() => setSelected(null)} />
        ) : (
          <div className="space-y-3">
            {loadingResources && (
              <div className="flex items-center justify-center py-12 text-gray-400 gap-2">
                <Loader2 size={24} className="animate-spin" /> Loading materials…
              </div>
            )}
            {!loadingResources && resources.length === 0 && !pageError && (
              <div className="bg-white border-2 border-ink rounded-xl p-12 text-center shadow-[4px_4px_0px_#1a1a2e] space-y-3">
                <GraduationCap size={48} className="mx-auto opacity-20" />
                <p className="text-lg font-semibold text-gray-400">No materials yet</p>
                <p className="text-sm text-gray-400">Upload a PDF, DOCX, or PPTX to get started</p>
                <button onClick={() => setShowUpload(true)}
                  className="mt-2 px-5 py-2.5 bg-cobalt text-white font-bold rounded-xl border-2 border-ink shadow-[3px_3px_0px_#1a1a2e] hover:-translate-y-0.5 transition-transform inline-flex items-center gap-2">
                  <Upload size={16} /> Upload Material
                </button>
              </div>
            )}
            {resources.map(r => (
              <ResourceCard key={r.id} resource={r} onDelete={handleDelete} onReprocess={handleReprocess} onSelect={setSelected} />
            ))}
          </div>
        )
      )}
      {tab === 'search' && <RAGSearchPanel resources={resources} />}
      {tab === 'recommendations' && <RecommendationsPanel />}
    </div>
  )
}
