import { useState, useEffect, useRef } from 'react'
import {
  GraduationCap, Upload, Search, BookOpen, Zap, HelpCircle,
  Trash2, RefreshCw, FileText, Youtube, ExternalLink, Loader2,
  CheckCircle, XCircle, Clock, Plus, ArrowLeft, Star, AlertCircle,
  Download, Image as ImageIcon, X, ArrowRight,
} from 'lucide-react'
import type { PPTXViewer as PPTXViewerInstance } from 'pptxviewjs'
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
  file_modified_at?: string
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

interface AdaptiveTopic {
  resource_id: string
  title: string
  resource_title: string
  status: 'mastered' | 'learning' | 'weak'
  overall_accuracy: number | null
  card_accuracy: number | null
  quiz_average: number | null
  flashcard_count: number
  due_cards: number
  quiz_attempts: number
  recommendation: { type: 'cards' | 'quiz'; label: string }
}

interface AdaptiveDashboardData {
  summary: {
    total_topics: number
    mastered: number
    learning: number
    weak: number
    due_cards: number
    quiz_attempts: number
  }
  topics: AdaptiveTopic[]
  recommended_next: AdaptiveTopic[]
}

type StudyTool = 'summary' | 'flashcards' | 'quiz' | null
type StudyHubTab = 'dashboard' | 'recommendations' | 'materials'

const ACCEPTED = '.pdf,.docx,.pptx,.png,.jpg,.jpeg,.bmp,.tiff,.tif,.webp,.gif,.txt,.md,.json,.csv,.log,.xml,.html,.css,.sql,.yaml,.yml,.toml,.ini,.py,.js,.jsx,.ts,.tsx,.java,.c,.h,.cpp,.hpp,.cs,.go,.rs,.rb,.php,.sh,.bat,.ps1'
const IMAGE_TYPES = new Set(['png', 'jpg', 'jpeg', 'bmp', 'tiff', 'tif', 'webp', 'gif'])

// ─── Helpers ─────────────────────────────────────────────────────────────────

function formatBytes(bytes?: number) {
  if (!bytes) return ''
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

function StatusBadge({ status }: { status: Resource['processing_status'] }) {
  const map = {
    pending:    { icon: Clock,       color: 'text-ink bg-mustard/20 border-mustard', label: 'Pending'    },
    processing: { icon: Loader2,     color: 'text-cobalt bg-cobalt/10 border-cobalt',       label: 'Processing' },
    completed:  { icon: CheckCircle, color: 'text-teal bg-teal/10 border-teal',    label: 'Ready'      },
    failed:     { icon: XCircle,     color: 'text-tomato bg-tomato/10 border-tomato',          label: 'Failed'     },
  }
  const { icon: Icon, color, label } = map[status] ?? map.pending
  return (
    <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full border text-xs font-medium ${color}`}>
      <Icon size={12} className={status === 'processing' ? 'animate-spin' : ''} />
      {label}
    </span>
  )
}

function SummaryContent({ summary }: { summary: string }) {
  const lines = summary.split('\n')
  return (
    <div className="space-y-2 text-sm leading-relaxed">
      {lines.map((line, index) => {
        const trimmed = line.trim()
        if (!trimmed) return null
        if (trimmed.startsWith('# ')) {
          return <h4 key={index} className="text-lg font-bold text-ink mt-1">{trimmed.slice(2)}</h4>
        }
        if (trimmed.startsWith('## ') || trimmed.startsWith('### ')) {
          const title = trimmed.replace(/^#{2,3}\s*/, '')
          return <h5 key={index} className="font-bold text-cobalt mt-3">{title}</h5>
        }
        if (trimmed.startsWith('- ') || trimmed.startsWith('* ')) {
          return (
            <div key={index} className="flex gap-2 pl-1">
              <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-teal" />
              <p>{trimmed.slice(2)}</p>
            </div>
          )
        }
        return <p key={index}>{trimmed}</p>
      })}
    </div>
  )
}

function parseCsvRows(text: string) {
  const rows: string[][] = []
  let row: string[] = []
  let cell = ''
  let inQuotes = false

  for (let index = 0; index < text.length; index += 1) {
    const character = text[index]
    if (character === '"') {
      if (inQuotes && text[index + 1] === '"') {
        cell += '"'
        index += 1
      } else {
        inQuotes = !inQuotes
      }
    } else if (character === ',' && !inQuotes) {
      row.push(cell)
      cell = ''
    } else if ((character === '\n' || character === '\r') && !inQuotes) {
      if (character === '\r' && text[index + 1] === '\n') index += 1
      row.push(cell)
      if (row.some(value => value.trim())) rows.push(row)
      row = []
      cell = ''
    } else {
      cell += character
    }
  }
  row.push(cell)
  if (row.some(value => value.trim())) rows.push(row)
  return rows
}

function MaterialTextPreview({ resourceType, content }: { resourceType: string; content: string }) {
  const type = resourceType.toLowerCase()

  if (type === 'csv') {
    const rows = parseCsvRows(content)
    const headers = rows[0] || []
    return (
      <div className="max-h-[75vh] overflow-auto">
        <table className="min-w-full border-collapse text-left text-sm">
          <thead className="sticky top-0 bg-paper-dark">
            <tr>{headers.map((header, index) => (
              <th key={index} className="border-b-2 border-ink px-3 py-2 font-bold">{header || `Column ${index + 1}`}</th>
            ))}</tr>
          </thead>
          <tbody>
            {rows.slice(1).map((cells, rowIndex) => (
              <tr key={rowIndex} className={rowIndex % 2 ? 'bg-gray-50' : 'bg-white'}>
                {headers.map((_, columnIndex) => (
                  <td key={columnIndex} className="border-b border-gray-200 px-3 py-2 align-top">
                    {cells[columnIndex] || ''}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    )
  }

  if (type === 'pptx') {
    const slides = content.split(/(?=\[Slide\s+\d+\])/i).filter(slide => slide.trim())
    return (
      <div className="max-h-[75vh] space-y-4 overflow-auto bg-gray-100 p-4 sm:p-6">
        {slides.map((slide, index) => {
          const match = slide.match(/^\[Slide\s+(\d+)\]/i)
          const title = match ? `Slide ${match[1]}` : `Slide ${index + 1}`
          const body = slide.replace(/^\[Slide\s+\d+\]\s*/i, '').trim()
          return (
            <article key={index} className="mx-auto min-h-48 max-w-4xl rounded-lg border-2 border-gray-200 bg-white p-6 shadow-sm sm:p-8">
              <p className="mb-4 text-xs font-bold uppercase tracking-wide text-cobalt">{title}</p>
              <div className="space-y-3 whitespace-pre-wrap text-sm leading-relaxed">{body}</div>
            </article>
          )
        })}
      </div>
    )
  }

  if (type === 'md' || type === 'markdown') {
    return (
      <div className="max-h-[75vh] space-y-2 overflow-auto bg-gray-100 p-4 sm:p-6">
        <article className="mx-auto max-w-4xl space-y-3 rounded-lg border-2 border-gray-200 bg-white p-6 shadow-sm sm:p-8">
          {content.split(/\r?\n/).map((line, index) => {
            const heading = line.match(/^(#{1,6})\s+(.+)$/)
            if (heading) {
              const level = Math.min(heading[1].length, 4)
              const className = level === 1 ? 'text-2xl' : level === 2 ? 'text-xl' : 'text-lg'
              return <h4 key={index} className={`${className} font-bold`}>{heading[2]}</h4>
            }
            if (/^\s*[-*]\s+/.test(line)) {
              return <p key={index} className="flex gap-2 pl-2 text-sm"><span>•</span><span>{line.replace(/^\s*[-*]\s+/, '')}</span></p>
            }
            if (!line.trim()) return <div key={index} className="h-1" />
            return <p key={index} className="whitespace-pre-wrap text-sm leading-relaxed">{line}</p>
          })}
        </article>
      </div>
    )
  }

  let displayText = content
  if (type === 'json') {
    try { displayText = JSON.stringify(JSON.parse(content), null, 2) } catch { /* Keep malformed JSON readable as uploaded. */ }
  }

  const codeTypes = new Set(['json', 'xml', 'html', 'css', 'sql', 'yaml', 'yml', 'toml', 'ini', 'py', 'js', 'jsx', 'ts', 'tsx', 'java', 'c', 'h', 'cpp', 'hpp', 'cs', 'go', 'rs', 'rb', 'php', 'sh', 'bat', 'ps1'])
  if (codeTypes.has(type)) {
    return (
      <pre className="max-h-[75vh] min-h-64 overflow-auto whitespace-pre-wrap break-words bg-[#1e1e2e] p-5 text-sm leading-relaxed text-[#e6e6f0]">
        {displayText}
      </pre>
    )
  }

  return (
    <article className="mx-auto max-h-[75vh] min-h-64 max-w-4xl overflow-auto whitespace-pre-wrap bg-gray-100 p-4 text-sm leading-relaxed sm:p-8">
      <div className="min-h-full rounded-lg border-2 border-gray-200 bg-white p-6 shadow-sm sm:p-10">{displayText}</div>
    </article>
  )
}

// ─── Upload Panel ─────────────────────────────────────────────────────────────

function FileIcon({ type }: { type: string }) {
  if (IMAGE_TYPES.has(type)) return <ImageIcon size={36} className="mx-auto text-teal" />
  if (type === 'pdf') return <FileText size={36} className="mx-auto text-tomato" />
  if (type === 'pptx') return <FileText size={36} className="mx-auto text-mustard" />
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
        className="rounded-xl border-2 border-dashed border-ink bg-paper-dark p-6 text-center cursor-pointer transition-colors hover:bg-cobalt/10"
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
            <p className="text-sm text-ink-light">Documents · images · text · code files — max 50 MB</p>
          </div>
        )}
      </div>
      <input type="text" placeholder="Title *" value={title} onChange={(e) => setTitle(e.target.value)} required
        className="w-full rounded-lg border-2 border-ink bg-paper px-4 py-2.5 focus:border-cobalt focus:outline-none" />
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <input type="text" placeholder="Subject (e.g. Physics)" value={subject} onChange={(e) => setSubject(e.target.value)}
          className="rounded-lg border-2 border-ink bg-paper px-4 py-2.5 focus:border-cobalt focus:outline-none" />
        <input type="text" placeholder="Topic (e.g. Thermodynamics)" value={topic} onChange={(e) => setTopic(e.target.value)}
          className="rounded-lg border-2 border-ink bg-paper px-4 py-2.5 focus:border-cobalt focus:outline-none" />
      </div>
      {error && <p className="text-tomato text-sm flex items-center gap-1"><AlertCircle size={14} /> {error}</p>}
      <button type="submit" disabled={!file || !title.trim() || uploading}
        className="btn-comic w-full inline-flex items-center justify-center gap-2 disabled:cursor-not-allowed">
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
    pdf:  'bg-tomato/10 text-tomato border-tomato',
    docx: 'bg-cobalt/10 text-cobalt border-cobalt',
    pptx: 'bg-mustard/20 text-ink border-mustard',
    png:  'bg-teal/10 text-teal border-teal',
    jpg:  'bg-teal/10 text-teal border-teal',
    jpeg: 'bg-teal/10 text-teal border-teal',
    bmp:  'bg-teal/10 text-teal border-teal',
    tiff: 'bg-teal/10 text-teal border-teal',
    tif:  'bg-teal/10 text-teal border-teal',
    webp: 'bg-teal/10 text-teal border-teal',
    gif:  'bg-teal/10 text-teal border-teal',
  }
  return (
    <div className="comic-panel-sm rounded-xl p-4 transition-shadow hover:shadow-comic">
      <div className="flex items-start justify-between gap-2">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1 flex-wrap">
            <span className={`text-xs font-bold px-2 py-0.5 rounded border uppercase ${typeColors[resource.resource_type] ?? 'bg-paper-dark text-ink-light border-ink'}`}>
              {IMAGE_TYPES.has(resource.resource_type) ? '🖼 ' : ''}{resource.resource_type}
            </span>
            <StatusBadge status={resource.processing_status} />
          </div>
          <h3 className="font-bold truncate">{resource.title}</h3>
          <p className="text-xs text-ink-light mt-0.5">
            {[resource.subject, resource.topic].filter(Boolean).join(' › ')}
            {resource.chunk_count > 0 && ` · ${resource.chunk_count} chunks`}
            {resource.file_size ? ` · ${formatBytes(resource.file_size)}` : ''}
          </p>
          {(resource.file_modified_at || resource.created_at) && (
            <p className="mt-1 text-xs text-ink-light">
              Modified {new Date(resource.file_modified_at || resource.created_at).toLocaleDateString()}
            </p>
          )}
          {resource.processing_status === 'failed' && resource.error_message && (
            <p className="text-xs text-tomato mt-1 flex items-center gap-1">
              <AlertCircle size={10} /> {resource.error_message.slice(0, 80)}
            </p>
          )}
        </div>
        <div className="flex items-center gap-1 shrink-0">
          {resource.processing_status === 'failed' && (
            <button onClick={() => onReprocess(resource.id)} title="Retry"
              className="p-1.5 rounded hover:bg-mustard/20 text-ink"><RefreshCw size={16} /></button>
          )}
          {resource.processing_status === 'completed' && (
            <button onClick={() => onSelect(resource)}
              className="btn-comic-sm px-3 py-1.5 text-xs">
              Open
            </button>
          )}
          <button onClick={() => onDelete(resource.id)} title="Delete"
            className="p-1.5 rounded hover:bg-tomato/10 text-tomato"><Trash2 size={16} /></button>
        </div>
      </div>
    </div>
  )
}

// ─── Adaptive Learning Dashboard ──────────────────────────────────────────────

function AdaptiveDashboard({ data, onOpenTopic, onRefresh }: {
  data: AdaptiveDashboardData
  onOpenTopic: (topic: AdaptiveTopic) => void
  onRefresh: () => void
}) {
  const statusStyles = {
    mastered: 'border-green-400 bg-green-50 text-green-700',
    learning: 'border-cobalt/40 bg-cobalt/5 text-cobalt',
    weak: 'border-red-400 bg-red-50 text-red-700',
  }

  return (
    <section aria-labelledby="adaptive-heading" className="comic-panel space-y-4 p-4 sm:p-5">
      <div className="flex items-center justify-between gap-3">
        <div>
          <h2 id="adaptive-heading" className="font-comic text-2xl">Adaptive Learning</h2>
          <p className="mt-1 text-sm text-ink-light">Your progress and next best study action.</p>
        </div>
        <button type="button" onClick={onRefresh} title="Refresh dashboard"
          className="inline-flex h-10 w-10 items-center justify-center rounded-lg border-2 border-ink bg-white hover:bg-paper-dark">
          <RefreshCw size={17} />
        </button>
      </div>

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {[
          { label: 'Mastered', value: data.summary.mastered, icon: Star, style: 'bg-green-50 text-green-700 border-green-400' },
          { label: 'Learning', value: data.summary.learning, icon: BookOpen, style: 'bg-cobalt/5 text-cobalt border-cobalt/40' },
          { label: 'Weak', value: data.summary.weak, icon: AlertCircle, style: 'bg-red-50 text-red-700 border-red-400' },
          { label: 'Due cards', value: data.summary.due_cards, icon: Clock, style: 'bg-mustard/20 text-ink border-mustard' },
        ].map(({ label, value, icon: Icon, style }) => (
          <div key={label} className={`rounded-xl border-2 p-3 ${style}`}>
            <div className="flex items-center justify-between">
              <Icon size={18} />
              <span className="text-2xl font-black">{value}</span>
            </div>
            <p className="mt-1 text-xs font-bold">{label}</p>
          </div>
        ))}
      </div>

      {data.topics.length === 0 ? (
        <div className="rounded-lg border-2 border-dashed border-ink bg-paper-dark p-5 text-center">
          <p className="font-semibold">No learning progress yet</p>
          <p className="mt-1 text-sm text-ink-light">Generate flashcards or a quiz to unlock topic recommendations.</p>
        </div>
      ) : (
        <div className="grid gap-3 lg:grid-cols-2">
          {data.recommended_next.map(topic => (
            <article key={topic.resource_id} className="rounded-xl border-2 border-ink bg-white p-4">
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="truncate font-bold">{topic.title}</h3>
                    <span className={`rounded-full border px-2 py-0.5 text-xs font-bold capitalize ${statusStyles[topic.status]}`}>
                      {topic.status}
                    </span>
                  </div>
                  <p className="mt-1 truncate text-xs text-ink-light">{topic.resource_title}</p>
                </div>
                {topic.overall_accuracy !== null && (
                  <span className="shrink-0 rounded-lg border-2 border-ink bg-paper-dark px-2 py-1 text-sm font-black">
                    {topic.overall_accuracy}%
                  </span>
                )}
              </div>
              <div className="mt-3 grid grid-cols-3 gap-2 text-center">
                <div className="rounded-lg bg-paper-dark px-2 py-2">
                  <p className="text-sm font-bold">{topic.card_accuracy === null ? '—' : `${topic.card_accuracy}%`}</p>
                  <p className="text-[11px] text-ink-light">Cards</p>
                </div>
                <div className="rounded-lg bg-paper-dark px-2 py-2">
                  <p className="text-sm font-bold">{topic.quiz_average === null ? '—' : `${topic.quiz_average}%`}</p>
                  <p className="text-[11px] text-ink-light">Quiz</p>
                </div>
                <div className="rounded-lg bg-paper-dark px-2 py-2">
                  <p className="text-sm font-bold">{topic.due_cards}</p>
                  <p className="text-[11px] text-ink-light">Due</p>
                </div>
              </div>
              <button type="button" onClick={() => onOpenTopic(topic)}
                className="mt-3 inline-flex w-full items-center justify-center gap-2 rounded-lg border-2 border-ink bg-cobalt px-3 py-2 text-sm font-bold text-white hover:-translate-y-0.5 transition-transform">
                {topic.recommendation.type === 'cards' ? <Zap size={15} /> : <HelpCircle size={15} />}
                {topic.recommendation.label}
              </button>
            </article>
          ))}
        </div>
      )}
    </section>
  )
}

// ─── Resource Detail ──────────────────────────────────────────────────────────

function OfficeDocumentPreview({ file, fileType }: { file: Blob; fileType: 'docx' | 'pptx' }) {
  const containerRef = useRef<HTMLDivElement>(null)
  const styleRef = useRef<HTMLDivElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const pptxViewerRef = useRef<PPTXViewerInstance | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [slideCount, setSlideCount] = useState(0)
  const [slideIndex, setSlideIndex] = useState(0)

  useEffect(() => {
    const container = containerRef.current
    const canvas = canvasRef.current
    if (fileType === 'docx' && !container) return
    if (fileType === 'pptx' && !canvas) return

    let active = true
    let pptxViewer: PPTXViewerInstance | null = null
    setLoading(true)
    setError('')
    setSlideCount(0)
    setSlideIndex(0)
    container?.replaceChildren()

    const renderDocument = async () => {
      try {
        if (fileType === 'docx') {
          const { renderAsync } = await import('docx-preview')
          await renderAsync(file, container!, styleRef.current || container!, { inWrapper: true })
        } else {
          const { PPTXViewer } = await import('pptxviewjs')
          pptxViewer = new PPTXViewer({ canvas, slideSizeMode: 'fit', backgroundColor: '#ffffff' })
          pptxViewerRef.current = pptxViewer
          await pptxViewer.loadFile(await file.arrayBuffer())
          if (!active) return
          await pptxViewer.render()
          if (active) {
            setSlideCount(pptxViewer.getSlideCount())
            setSlideIndex(pptxViewer.getCurrentSlideIndex())
          }
        }
        if (active) setLoading(false)
      } catch (renderError) {
        if (active) {
          const reason = renderError instanceof Error ? ` ${renderError.message}` : ''
          setError(`Could not render this ${fileType.toUpperCase()} file.${reason} Download it to view in an Office-compatible app.`)
          setLoading(false)
        }
      }
    }

    void renderDocument()
    return () => {
      active = false
      pptxViewer?.destroy()
      if (pptxViewerRef.current === pptxViewer) pptxViewerRef.current = null
      container?.replaceChildren()
    }
  }, [file, fileType])

  return (
    <div className="relative max-h-[75vh] min-h-96 overflow-auto bg-gray-100 p-3 sm:p-5">
      <div ref={styleRef} />
      {loading && (
        <div className="absolute inset-0 z-10 flex items-center justify-center gap-2 bg-gray-100/90 text-sm text-ink-light">
          <Loader2 size={20} className="animate-spin text-cobalt" /> Rendering {fileType.toUpperCase()}…
        </div>
      )}
      {error && <p role="alert" className="rounded-lg border-2 border-tomato bg-red-50 p-4 text-sm text-tomato">{error}</p>}
      {fileType === 'docx' ? (
        <div ref={containerRef} className="mx-auto w-full max-w-5xl" />
      ) : (
        <div className="mx-auto w-full max-w-5xl">
          <canvas ref={canvasRef} className="block h-auto w-full bg-white" style={{ aspectRatio: '16 / 9' }} />
          {slideCount > 0 && (
            <div className="flex items-center justify-between border-2 border-t-ink bg-white px-3 py-2 text-sm">
              <button
                type="button"
                disabled={slideIndex <= 0}
                onClick={async () => {
                  await pptxViewerRef.current?.previousSlide()
                  setSlideIndex(pptxViewerRef.current?.getCurrentSlideIndex() ?? 0)
                }}
                className="rounded border-2 border-ink px-3 py-1 font-bold disabled:opacity-40"
              >
                Previous
              </button>
              <span className="font-medium">Slide {slideIndex + 1} of {slideCount}</span>
              <button
                type="button"
                disabled={slideIndex >= slideCount - 1}
                onClick={async () => {
                  await pptxViewerRef.current?.nextSlide()
                  setSlideIndex(pptxViewerRef.current?.getCurrentSlideIndex() ?? 0)
                }}
                className="rounded border-2 border-ink px-3 py-1 font-bold disabled:opacity-40"
              >
                Next
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function ResourceDetail({ resource, onBack, onProgressChange }: {
  resource: Resource
  onBack: () => void
  onProgressChange: () => void
}) {
  const isImageResource = IMAGE_TYPES.has(resource.resource_type.toLowerCase())
  const [fileAction, setFileAction] = useState<'open' | 'download' | null>(null)
  const [previewOpen, setPreviewOpen] = useState(false)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [previewText, setPreviewText] = useState('')
  const [officeFile, setOfficeFile] = useState<Blob | null>(null)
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

  const openOriginalFile = async () => {
    setFileAction('open')
    setError('')
    setPreviewText('')
    setPreviewUrl(null)
    setOfficeFile(null)
    setPreviewOpen(true)
    try {
      await api.recordResourceAccess(resource.id)
      const fileType = resource.resource_type.toLowerCase()
      if (fileType === 'docx' || fileType === 'pptx') {
        const response = await api.getResourceFile(resource.id)
        setOfficeFile(response.data)
      } else if (fileType === 'pdf' || IMAGE_TYPES.has(fileType)) {
        const response = await api.getResourceFile(resource.id)
        const fileUrl = URL.createObjectURL(response.data)
        setPreviewUrl(fileUrl)
      } else {
        const preview = await api.getResourcePreview(resource.id)
        setPreviewText(preview.content)
        setPreviewUrl(null)
      }
    } catch (e: any) {
      setPreviewOpen(false)
      setError(e?.response?.data?.detail || 'Could not open this material.')
    } finally {
      setFileAction(null)
    }
  }

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl)
    }
  }, [previewUrl])

  const downloadOriginalFile = async () => {
    setFileAction('download')
    setError('')
    try {
      const response = await api.getResourceFile(resource.id, true)
      const fileUrl = URL.createObjectURL(response.data)
      const link = document.createElement('a')
      link.href = fileUrl
      link.download = getDownloadFilename(resource)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.setTimeout(() => URL.revokeObjectURL(fileUrl), 60_000)
    } catch (e: any) {
      setError(e?.response?.data?.detail || 'Could not download this material.')
    } finally {
      setFileAction(null)
    }
  }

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
    setFlipped(p => ({ ...p, [fc.id]: !p[fc.id] }))
  }

  const handleFlashcardReview = (fc: Flashcard, wasCorrect: boolean) => {
    api.reviewFlashcard(fc.id, wasCorrect).catch((e: any) => {
      setError(e?.response?.data?.detail || 'Failed to save flashcard review')
    }).finally(onProgressChange)
    setFlipped(p => ({ ...p, [fc.id]: false }))
  }

  const handleQuizSubmit = async () => {
    if (!quiz) return
    setLoadingSubmit(true)
    setError('')
    try {
      await api.submitQuizAttempt(quiz.id, answers)
      setSubmitted(true)
      onProgressChange()
    } catch (e: any) {
      setError(e?.response?.data?.detail || 'Failed to save quiz attempt')
    } finally {
      setLoadingSubmit(false)
    }
  }

  const score = quiz ? quiz.questions.filter(q => answers[q.id] === q.correct_answer).length : 0
  const answeredCount = quiz ? quiz.questions.filter(q => answers[q.id]).length : 0
  const diffColor: Record<string, string> = { easy: 'text-green-600 bg-green-50', medium: 'text-yellow-600 bg-yellow-50', hard: 'text-red-600 bg-red-50' }

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="bg-white border-2 border-ink rounded-xl p-4 flex flex-col gap-3 shadow-[3px_3px_0px_#1a1a2e] sm:flex-row sm:items-center">
        <div className="flex min-w-0 items-center gap-3 flex-1">
          <button onClick={onBack} aria-label="Back to materials" className="p-2 hover:bg-gray-100 rounded-lg"><ArrowLeft size={20} /></button>
          <div className="min-w-0 flex-1">
          <h2 className="font-bold text-lg">{resource.title}</h2>
          <p className="text-sm text-gray-500">{[resource.subject, resource.topic].filter(Boolean).join(' › ')} · {resource.chunk_count} chunks indexed</p>
          </div>
        </div>
        <div className="flex flex-wrap gap-2 sm:shrink-0">
          <button type="button" onClick={() => { void openOriginalFile() }} disabled={fileAction !== null}
            className="inline-flex min-h-10 items-center justify-center gap-2 rounded-lg border-2 border-ink bg-white px-3 py-2 text-sm font-bold hover:bg-cobalt hover:text-white disabled:opacity-60">
            {fileAction === 'open' ? <Loader2 size={16} className="animate-spin" /> : <ExternalLink size={16} />}
            Open in app
          </button>
          <button type="button" onClick={() => { void downloadOriginalFile() }} disabled={fileAction !== null}
            className="inline-flex min-h-10 items-center justify-center gap-2 rounded-lg border-2 border-ink bg-cobalt px-3 py-2 text-sm font-bold text-white hover:bg-cobalt/90 disabled:opacity-60">
            {fileAction === 'download' ? <Loader2 size={16} className="animate-spin" /> : <Download size={16} />}
            Download
          </button>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border-2 border-red-200 rounded-lg p-3 text-red-700 text-sm flex items-center gap-2">
          <AlertCircle size={16} /> {error}
        </div>
      )}

      {IMAGE_TYPES.has(resource.resource_type.toLowerCase()) && resource.chunk_count === 0 && (
        <div className="flex items-start gap-2 rounded-lg border-2 border-mustard bg-mustard/10 p-3 text-sm text-ink">
          <ImageIcon size={17} className="mt-0.5 shrink-0" />
          <p>This image is available to view and download. No readable text was detected, so text-based search and study tools may not be available for it.</p>
        </div>
      )}

      {previewOpen && (
        <section aria-label={`Preview of ${resource.title}`} className="overflow-hidden rounded-xl border-2 border-ink bg-white shadow-[3px_3px_0px_#1a1a2e]">
          <div className="flex items-center justify-between gap-3 border-b-2 border-ink bg-paper-dark px-4 py-3">
            <div className="min-w-0">
              <h3 className="truncate font-bold">{resource.title}</h3>
              <p className="text-xs text-ink-light">
                {resource.resource_type.toUpperCase()} preview
                {['docx', 'pptx'].includes(resource.resource_type.toLowerCase())
                  ? ' · original Office layout'
                  : resource.resource_type.toLowerCase() !== 'pdf' && !IMAGE_TYPES.has(resource.resource_type.toLowerCase())
                  ? ' · extracted text view'
                  : ''}
              </p>
            </div>
            <button type="button" onClick={() => {
              setPreviewOpen(false)
              setPreviewUrl(null)
              setOfficeFile(null)
            }}
              className="rounded-lg border-2 border-ink bg-white px-3 py-1.5 text-sm font-bold hover:bg-paper">
              Close preview
            </button>
          </div>
          {fileAction === 'open' ? (
            <div className="flex min-h-64 items-center justify-center gap-2 text-sm text-ink-light">
              <Loader2 size={20} className="animate-spin text-cobalt" /> Loading material preview…
            </div>
          ) : previewUrl && resource.resource_type.toLowerCase() === 'pdf' ? (
            <iframe title={`${resource.title} PDF preview`} src={previewUrl} className="h-[75vh] min-h-[480px] w-full" />
          ) : previewUrl && IMAGE_TYPES.has(resource.resource_type.toLowerCase()) ? (
            <div className="flex max-h-[75vh] min-h-64 items-center justify-center overflow-auto bg-gray-100 p-4">
              <img src={previewUrl} alt={resource.title} className="max-h-[70vh] max-w-full object-contain" />
            </div>
          ) : officeFile && ['docx', 'pptx'].includes(resource.resource_type.toLowerCase()) ? (
            <OfficeDocumentPreview
              file={officeFile}
              fileType={resource.resource_type.toLowerCase() === 'docx' ? 'docx' : 'pptx'}
            />
          ) : previewText ? (
            <MaterialTextPreview resourceType={resource.resource_type} content={previewText} />
          ) : null}
        </section>
      )}

      {isImageResource ? (
        <div className="rounded-xl border-2 border-ink bg-paper-dark p-4 text-sm text-ink-light">
          Image materials are available for visual review. Summary, flashcard, and quiz tools are hidden for images.
        </div>
      ) : (
        <>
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
        </>
      )}

      {/* Summary */}
      {!isImageResource && activeTool === 'summary' && (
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
            <div className="bg-gray-50 rounded-lg p-4"><SummaryContent summary={summary} /></div>
          )}
        </div>
      )}

      {/* Flashcards */}
      {!isImageResource && activeTool === 'flashcards' && (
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
                    {flipped[fc.id] ? (
                      <div className="flex gap-1" onClick={(e) => e.stopPropagation()}>
                        <button onClick={() => handleFlashcardReview(fc, false)}
                          className="text-xs px-2 py-1 rounded border border-red-300 text-red-700 bg-red-50">Again</button>
                        <button onClick={() => handleFlashcardReview(fc, true)}
                          className="text-xs px-2 py-1 rounded border border-green-300 text-green-700 bg-green-50">Know</button>
                      </div>
                    ) : (
                      <span className="text-xs text-gray-400">tap to flip →</span>
                    )}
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
      {!isImageResource && activeTool === 'quiz' && (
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
              {!submitted && (
                <div className="rounded-lg border border-gray-200 bg-gray-50 px-3 py-2">
                  <div className="mb-1.5 flex items-center justify-between text-xs font-medium text-ink-light">
                    <span>Progress</span>
                    <span>{answeredCount} of {quiz.questions.length} answered</span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-gray-200">
                    <div
                      className="h-full rounded-full bg-cobalt transition-all duration-300"
                      style={{ width: `${(answeredCount / quiz.questions.length) * 100}%` }}
                    />
                  </div>
                </div>
              )}
              {submitted && (
                <div className="rounded-xl border-2 border-cobalt bg-cobalt/5 p-5 text-center">
                  <p className="text-sm font-bold uppercase tracking-wide text-cobalt">Quiz result</p>
                  <p className="mt-1 text-3xl font-black text-ink">{score} / {quiz.questions.length}</p>
                  <div className="mx-auto mt-3 h-2 max-w-sm overflow-hidden rounded-full bg-gray-200">
                    <div className="h-full rounded-full bg-cobalt" style={{ width: `${(score / quiz.questions.length) * 100}%` }} />
                  </div>
                </div>
              )}
              {quiz.questions.map((q, qi) => (
                <div key={q.id} className="overflow-hidden rounded-xl border-2 border-ink bg-white">
                  <div className="flex items-start gap-3 border-b border-gray-200 bg-gray-50 px-4 py-3">
                    <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-cobalt text-xs font-bold text-white">{qi + 1}</span>
                    <p className="pt-0.5 font-semibold text-sm leading-relaxed">{q.question_text}</p>
                  </div>
                  <div className="grid gap-2 p-3 sm:grid-cols-2">
                    {q.options.map((opt, oi) => {
                      let cls = 'flex items-center gap-3 rounded-lg border-2 px-3 py-3 text-sm text-left w-full transition-all '
                      if (submitted) {
                        if (opt === q.correct_answer) cls += 'bg-green-50 border-green-500 text-green-900 font-semibold'
                        else if (opt === answers[q.id]) cls += 'bg-red-50 border-red-400 text-red-900'
                        else cls += 'bg-white border-gray-200 opacity-60'
                      } else {
                        cls += answers[q.id] === opt
                          ? 'bg-cobalt/10 border-cobalt text-ink shadow-[2px_2px_0px_#1a1a2e]'
                          : 'bg-white border-gray-300 hover:border-cobalt hover:bg-cobalt/5 cursor-pointer'
                      }
                      return (
                        <button key={opt} disabled={submitted} onClick={() => setAnswers(p => ({ ...p, [q.id]: opt }))} className={cls}>
                          <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md border border-current text-xs font-bold">
                            {String.fromCharCode(65 + oi)}
                          </span>
                          <span>{opt}</span>
                        </button>
                      )
                    })}
                  </div>
                  {submitted && q.explanation && (
                    <p className="mx-3 mb-3 rounded-lg border border-cobalt/20 bg-cobalt/5 px-3 py-2 text-xs text-ink-light">
                      <strong className="text-cobalt">Why:</strong> {q.explanation}
                    </p>
                  )}
                </div>
              ))}
              {!submitted ? (
                <button onClick={handleQuizSubmit} disabled={loadingSubmit || Object.keys(answers).length < quiz.questions.length}
                  className="w-full py-3 bg-cobalt text-white font-bold rounded-xl border-2 border-ink shadow-[4px_4px_0px_#1a1a2e] hover:-translate-y-0.5 transition-transform disabled:opacity-50">
                  {loadingSubmit
                    ? <span className="flex items-center justify-center gap-2"><Loader2 size={16} className="animate-spin" /> Checking answers...</span>
                    : `Submit ${quiz.questions.length}-Question Quiz`}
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

interface SearchFile {
  id: string
  title: string
  resource_type: string
  file_size?: number
  modified_at?: string | null
  score: number
  snippet: string
  highlights: { start: number; end: number }[]
}

function getDownloadFilename(file: Pick<Resource, 'title' | 'resource_type'>) {
  const extension = `.${file.resource_type.replace(/^\./, '')}`
  const title = file.title.trim()
    .replace(/[<>:"/\\|?*\x00-\x1f]/g, '_')
    .replace(/[. ]+$/, '')
  return title.toLowerCase().endsWith(extension.toLowerCase())
    ? title
    : `${title || 'study-material'}${extension}`
}

interface SearchFacet {
  value: string
  count: number
}

function getRecommendationTopic(query: string) {
  return query
    .replace(/\b(?:filetype|tag|after|before):(?:"(?:[^"\\]|\\.)*"|[^\s]+)/gi, ' ')
    .replace(/"/g, '')
    .replace(/\s+/g, ' ')
    .trim()
}

function HighlightedSnippet({ text, highlights }: {
  text: string
  highlights: SearchFile['highlights']
}) {
  const parts: React.ReactNode[] = []
  let cursor = 0
  highlights.forEach(({ start, end }, index) => {
    if (start < cursor || end > text.length || start >= end) return
    if (start > cursor) parts.push(text.slice(cursor, start))
    parts.push(<mark key={`match-${index}`} className="rounded bg-yellow-200 px-0.5">{text.slice(start, end)}</mark>)
    cursor = end
  })
  if (cursor < text.length) parts.push(text.slice(cursor))
  return <>{parts}</>
}

function RAGSearchPanel({ resources, question, onQuestionChange, onLoadingChange, onOpenFile, onDownloadFile }: {
  resources: Resource[]
  question: string
  onQuestionChange: (value: string) => void
  onLoadingChange: (loading: boolean) => void
  onOpenFile: (file: SearchFile) => void
  onDownloadFile: (file: SearchFile) => void
}) {
  const [result, setResult] = useState<{
    files: SearchFile[]
    facets: { filetypes: SearchFacet[]; tags: SearchFacet[] }
    corrections: { from: string; to: string }[]
  } | null>(null)
  const [suggestions, setSuggestions] = useState<string[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const ready = resources.filter(r => r.processing_status === 'completed')
  const prefix = question.trim().split(/\s+/).pop() ?? ''

  useEffect(() => {
    if (prefix.length < 2) {
      setSuggestions([])
      return
    }

    let active = true
    const timer = window.setTimeout(() => {
      api.ragSearchSuggestions(prefix)
        .then(data => { if (active) setSuggestions(data.suggestions || []) })
        .catch((err: any) => {
          if (active) setError(err?.response?.data?.detail || 'Search suggestions are unavailable.')
        })
    }, 200)

    return () => {
      active = false
      window.clearTimeout(timer)
    }
  }, [prefix])

  const addFilter = (filter: string) => {
    onQuestionChange(`${question.trim()} ${filter}`.trim())
  }

  const handleSearch = async () => {
    if (!question.trim()) return
    setLoading(true); onLoadingChange(true); setError(''); setResult(null)
    try {
      const data = await api.ragSearch(question.trim())
      setResult(data)
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Search failed. Try again.')
    } finally {
      setLoading(false)
      onLoadingChange(false)
    }
  }

  return (
    <div className="space-y-4">
      <form onSubmit={(event) => { event.preventDefault(); void handleSearch() }} className="space-y-2">
        <label htmlFor="materials-search" className="sr-only">Search your materials</label>
        <div className="flex items-center gap-2">
          <div className="relative min-w-0 flex-1">
            <Search size={17} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-ink-light" />
            <input
              id="materials-search"
              type="search"
              value={question}
              onChange={(event) => onQuestionChange(event.target.value)}
              placeholder="Search inside your materials…"
              className="min-h-11 w-full rounded-lg border-2 border-ink bg-white py-2 pl-10 pr-3 text-sm focus:border-cobalt focus:outline-none"
            />
          </div>
          <button type="submit" disabled={!question.trim() || loading}
            className="btn-comic-sm inline-flex min-h-11 shrink-0 items-center gap-2 px-4 disabled:cursor-not-allowed disabled:opacity-60">
            {loading ? <Loader2 size={16} className="animate-spin" /> : <Search size={16} />}
            <span className="hidden sm:inline">Search</span>
          </button>
        </div>
        {suggestions.length > 0 && (
          <div className="flex flex-wrap gap-2" aria-label="Search suggestions">
            {suggestions.map(suggestion => (
              <button key={suggestion} type="button"
                onClick={() => {
                  onQuestionChange(question.replace(/[^\s]*$/, suggestion))
                  setSuggestions([])
                }}
                className="rounded-full border-2 border-ink bg-paper px-3 py-1 text-xs transition-colors hover:bg-cobalt hover:text-white">
                {suggestion}
              </button>
            ))}
          </div>
        )}
      </form>

      {error && <div className="comic-panel flex items-center gap-2 border-tomato p-3 text-sm text-tomato"><AlertCircle size={16} /> {error}</div>}

      {loading && (
        <div className="comic-panel-sm flex items-center gap-3 p-5 text-sm text-ink-light">
          <Loader2 size={20} className="animate-spin text-cobalt" />
          <span>Searching your files…</span>
        </div>
      )}

      {result && (
        <div className="space-y-3">
          {result.corrections.length > 0 && (
            <p className="rounded-lg border-2 border-cobalt bg-cobalt/10 p-3 text-sm text-cobalt">
              Showing typo-tolerant matches for {result.corrections.map(item => `${item.from} → ${item.to}`).join(', ')}.
            </p>
          )}
          {result.files.length > 0 ? (
            <div className="comic-panel-sm rounded-xl p-4">
              <h3 className="font-bold mb-3 text-sm flex items-center gap-2">
                <FileText size={14} className="text-cobalt" /> Matching Files
              </h3>
              <div className="space-y-2">
                {result.files.map(file => (
                  <div key={file.id} className="rounded-lg border-2 border-ink bg-paper-dark p-3">
                    <div className="flex flex-wrap items-center gap-2">
                      <FileText size={16} className="shrink-0 text-cobalt" />
                      <span className="min-w-0 flex-1 truncate text-sm font-semibold">{file.title}</span>
                      <span className="shrink-0 text-xs uppercase text-ink-light">{file.resource_type}</span>
                      <div className="ml-auto flex shrink-0 gap-2">
                        <button type="button" onClick={() => onOpenFile(file)}
                          className="inline-flex items-center gap-1 rounded border-2 border-ink bg-white px-2.5 py-1.5 text-xs font-semibold transition-colors hover:bg-cobalt hover:text-white">
                          <ExternalLink size={13} /> Open file
                        </button>
                        <button type="button" onClick={() => onDownloadFile(file)}
                          className="inline-flex items-center gap-1 rounded border-2 border-ink bg-white px-2.5 py-1.5 text-xs font-semibold transition-colors hover:bg-cobalt hover:text-white">
                          <Download size={13} /> Download
                        </button>
                      </div>
                    </div>
                    {file.snippet && (
                      <p className="mt-2 text-xs leading-relaxed text-ink-light">
                        <HighlightedSnippet text={file.snippet} highlights={file.highlights} />
                      </p>
                    )}
                    {file.modified_at && (
                      <p className="mt-1 text-[11px] text-ink-light">
                        Modified {new Date(file.modified_at).toLocaleDateString()}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="comic-panel border-mustard bg-mustard/10 p-3 text-sm">
              No results found. Try a broader query or remove a search filter.
            </div>
          )}

          {(result.facets.filetypes.length > 0 || result.facets.tags.length > 0) && (
            <div className="flex flex-wrap gap-2">
              {result.facets.filetypes.map(facet => (
                <button key={`filetype-${facet.value}`} type="button"
                  onClick={() => addFilter(`filetype:${facet.value}`)}
                  className="rounded-full border-2 border-ink bg-white px-3 py-1 text-xs transition-colors hover:bg-cobalt hover:text-white">
                  {facet.value} · {facet.count}
                </button>
              ))}
              {result.facets.tags.map(facet => (
                <button key={`tag-${facet.value}`} type="button"
                  onClick={() => addFilter(`tag:"${facet.value.replace(/"/g, '\\"')}"`)}
                  className="rounded-full border-2 border-ink bg-white px-3 py-1 text-xs transition-colors hover:bg-cobalt hover:text-white">
                  {facet.value} · {facet.count}
                </button>
              ))}
            </div>
          )}
        </div>
      )}

      {ready.length === 0 && !result && (
        <div className="comic-panel p-8 text-center text-ink-light">
          <FileText size={36} className="mx-auto mb-2 opacity-30" />
          <p className="font-medium">No documents uploaded yet</p>
          <p className="text-sm mt-1">Upload study materials to search their content here.</p>
        </div>
      )}
    </div>
  )
}

// ─── Recommendations ──────────────────────────────────────────────────────────

function RecommendationsPanel({ topic, searchTrigger, onLoadingChange }: {
  topic: string
  searchTrigger: number
  onLoadingChange: (loading: boolean) => void
}) {
  const [types, setTypes] = useState({ youtube: true, course: true, book: true, google: true })
  const [results, setResults] = useState<Recommendation[]>([])
  const [error, setError] = useState('')
  const hasSelectedType = Object.values(types).some(Boolean)

  const handleSearch = async () => {
    if (!topic.trim()) return
    if (!hasSelectedType) {
      setError('Select at least one resource type.')
      return
    }
    onLoadingChange(true); setError(''); setResults([])
    const typeStr = Object.entries(types).filter(([, v]) => v).map(([k]) => k).join(',')
    try { setResults((await api.getRecommendations(topic.trim(), '', typeStr)).recommendations || []) }
    catch (err: any) { setError(err?.response?.data?.detail || 'Failed to fetch recommendations.') }
    finally { onLoadingChange(false) }
  }

  const handledTrigger = useRef(searchTrigger)
  useEffect(() => {
    if (handledTrigger.current === searchTrigger) return
    handledTrigger.current = searchTrigger
    void handleSearch()
  }, [searchTrigger, handleSearch])

  const typeIcon: Record<string, React.ReactNode> = {
    youtube: <Youtube size={14} className="text-tomato" />,
    course:  <Star size={14} className="text-mustard" />,
    book:    <BookOpen size={14} className="text-cobalt" />,
    google:  <Search size={14} className="text-teal" />,
  }
  const typeLabel: Record<keyof typeof types, string> = {
    youtube: 'YouTube',
    course: 'Courses',
    book: 'Books',
    google: 'Google',
  }

  return (
    <div className="space-y-4">
      <div className="comic-panel-sm flex flex-col gap-4 bg-gradient-to-r from-cobalt/10 to-teal/10 p-4 sm:flex-row sm:items-center sm:justify-between">
        <p className="min-w-0 text-sm text-ink-light">
          Recommendations for <span className="break-words font-semibold text-ink">{topic || 'Enter a topic above'}</span>
        </p>
        <fieldset className="flex flex-wrap items-center gap-2">
          <legend className="sr-only">Recommendation sources</legend>
            {(['youtube', 'course', 'book', 'google'] as const).map(t => (
              <label key={t} className="inline-flex cursor-pointer select-none items-center gap-1.5 rounded-lg border-2 border-ink bg-paper px-3 py-2 text-sm font-medium transition-colors hover:bg-paper-dark">
                <input type="checkbox" checked={types[t]} onChange={(e) => setTypes(p => ({ ...p, [t]: e.target.checked }))} className="h-4 w-4 accent-cobalt" />
                {typeIcon[t]} <span>{typeLabel[t]}</span>
              </label>
            ))}
        </fieldset>
      </div>
      {error && <div className="comic-panel flex items-center gap-2 border-tomato p-3 text-sm text-tomato"><AlertCircle size={16} /> {error}</div>}
      {results.length > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {results.map((rec, i) => (
            <a key={i} href={rec.url} target="_blank" rel="noopener noreferrer"
              className="comic-panel-sm group block rounded-xl p-4 transition-shadow hover:shadow-comic">
              <div className="flex items-start gap-3">
                {rec.thumbnail
                  ? <img src={rec.thumbnail} alt="" className="w-20 h-14 object-cover rounded border border-ink shrink-0" />
                  : <div className="flex h-14 w-20 shrink-0 items-center justify-center rounded-lg border-2 border-ink bg-paper-dark">{typeIcon[rec.type]}</div>
                }
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-1.5 mb-1">
                    <span className="text-xs font-bold uppercase text-ink-light">{rec.platform || rec.type}</span>
                    {typeIcon[rec.type]}
                  </div>
                  <p className="font-semibold text-sm line-clamp-2 group-hover:text-cobalt transition-colors">{rec.title}</p>
                  {rec.why && <p className="mt-1 line-clamp-2 text-xs text-ink-light">{rec.why}</p>}
                </div>
                <ExternalLink size={14} className="mt-1 shrink-0 text-ink-light" />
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
  const [activeTab, setActiveTab] = useState<StudyHubTab>('dashboard')
  const [searchQuery, setSearchQuery] = useState('')
  const [recommendationQuery, setRecommendationQuery] = useState('')
  const [resources, setResources] = useState<Resource[]>([])
  const [loadingResources, setLoadingResources] = useState(true)
  const [resourceLoadError, setResourceLoadError] = useState('')
  const [showUpload, setShowUpload] = useState(false)
  const [selected, setSelected] = useState<Resource | null>(null)
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null)
  const needsPollingRef = useRef(false)
  const [pageError, setPageError] = useState('')
  const [searchTrigger, setSearchTrigger] = useState(0)
  const [searchLoading, setSearchLoading] = useState(false)
  const [adaptiveData, setAdaptiveData] = useState<AdaptiveDashboardData | null>(null)
  const [loadingAdaptive, setLoadingAdaptive] = useState(false)
  const [adaptiveResourceId, setAdaptiveResourceId] = useState('')
  const [materialSort, setMaterialSort] = useState<'modified_desc' | 'modified_asc' | 'name_asc' | 'name_desc'>('modified_desc')
  const [groupBySubject, setGroupBySubject] = useState(true)

  const fetchAdaptiveDashboard = async (resourceId = adaptiveResourceId) => {
    if (!resourceId) {
      setAdaptiveData(null)
      return
    }
    setLoadingAdaptive(true)
    try {
      setAdaptiveData(await api.getAdaptiveDashboard(resourceId))
    } catch (e: any) {
      setPageError(e?.response?.data?.detail || 'Could not load adaptive learning progress.')
    } finally {
      setLoadingAdaptive(false)
    }
  }

  const fetchResources = async () => {
    try {
      const loaded: Resource[] = await api.listResources()
      setResources(loaded)
      needsPollingRef.current = loaded.some(
        r => r.processing_status === 'pending' || r.processing_status === 'processing'
      )
      setPageError('')
      setResourceLoadError('')
    } catch (e: any) {
      const message = e?.response?.data?.detail || 'Could not load your materials. Check your connection and sign-in.'
      setPageError(message)
      setResourceLoadError(message)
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

  const handleOpenAdaptiveTopic = (topic: AdaptiveTopic) => {
    const resource = resources.find(item => item.id === topic.resource_id)
    if (resource) {
      setAdaptiveResourceId(resource.id)
      setActiveTab('materials')
      setSelected(resource)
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

  const handleOpenSearchFile = async (file: SearchFile) => {
    const fileWindow = window.open('', '_blank')
    if (!fileWindow) {
      setPageError('Allow pop-ups to open the file in a new tab.')
      return
    }
    fileWindow.opener = null

    try {
      await api.recordResourceAccess(file.id)
      const response = await api.getResourceFile(file.id)
      const fileUrl = URL.createObjectURL(response.data)
      fileWindow.location.href = fileUrl
      window.setTimeout(() => URL.revokeObjectURL(fileUrl), 300_000)
    } catch (e: any) {
      fileWindow.close()
      setPageError(e?.response?.data?.detail || 'Could not open this file.')
    }
  }

  const handleDownloadSearchFile = async (file: SearchFile) => {
    try {
      const response = await api.getResourceFile(file.id, true)
      const fileUrl = URL.createObjectURL(response.data)
      const link = document.createElement('a')
      link.href = fileUrl
      link.download = getDownloadFilename(file)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.setTimeout(() => URL.revokeObjectURL(fileUrl), 60_000)
    } catch (e: any) {
      setPageError(e?.response?.data?.detail || 'Could not download this file.')
    }
  }

  const handleStudySearch = (event: React.FormEvent) => {
    event.preventDefault()
    if (!recommendationQuery.trim() || searchLoading) return
    setSearchTrigger(trigger => trigger + 1)
  }

  const sortedResources = [...resources].sort((a, b) => {
    if (materialSort.startsWith('name')) {
      const comparison = a.title.localeCompare(b.title, undefined, { sensitivity: 'base', numeric: true })
      return materialSort === 'name_asc' ? comparison : -comparison
    }

    const dateA = new Date(a.file_modified_at || a.created_at).getTime()
    const dateB = new Date(b.file_modified_at || b.created_at).getTime()
    return materialSort === 'modified_desc' ? dateB - dateA : dateA - dateB
  })
  const recentlyUpdatedResources = [...resources]
    .sort((a, b) => new Date(b.file_modified_at || b.created_at).getTime() - new Date(a.file_modified_at || a.created_at).getTime())
    .slice(0, 3)
  const readyResourceCount = resources.filter(resource => resource.processing_status === 'completed').length
  const processingResourceCount = resources.filter(
    resource => resource.processing_status === 'pending' || resource.processing_status === 'processing'
  ).length

  const groupedResources = sortedResources.reduce<Record<string, Resource[]>>((groups, resource) => {
    const subject = resource.subject?.trim() || 'Uncategorized'
    if (!groups[subject]) groups[subject] = []
    groups[subject].push(resource)
    return groups
  }, {})

  const subjectGroups = Object.entries(groupedResources).sort(([subjectA], [subjectB]) =>
    subjectA.localeCompare(subjectB, undefined, { sensitivity: 'base', numeric: true })
  )

  return (
    <div className="mx-auto max-w-6xl space-y-6 pb-8">
      <header className="comic-panel flex flex-col gap-4 bg-gradient-to-r from-cobalt/10 to-teal/10 p-5 sm:flex-row sm:items-center sm:justify-between sm:p-6">
        <div className="flex min-w-0 items-center gap-4">
          <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg border-2 border-ink bg-cobalt text-paper shadow-comic-sm">
            <GraduationCap size={26} />
          </div>
          <div className="min-w-0">
            <h1 className="font-comic text-3xl tracking-wide sm:text-4xl">Study Hub</h1>
            <p className="mt-1 text-sm text-ink-light">Search and organize your study materials.</p>
          </div>
        </div>
        <button type="button" onClick={() => setShowUpload(open => !open)} aria-expanded={showUpload}
          className="btn-comic-sm inline-flex min-h-11 items-center justify-center gap-2">
          {showUpload ? <X size={17} /> : <Upload size={17} />}
          {showUpload ? 'Close upload' : 'Add material'}
        </button>
      </header>

      {pageError && (
        <div role="alert" className="comic-panel flex items-center gap-2 border-tomato p-3 text-sm text-tomato">
          <AlertCircle size={16} /> {pageError}
        </div>
      )}

      {showUpload && (
        <section aria-labelledby="upload-heading" className="comic-panel p-5 sm:p-6">
          <div className="mb-4">
            <h2 id="upload-heading" className="font-comic text-2xl">Upload study material</h2>
            <p className="mt-1 text-sm text-ink-light">Add a document to search it and create study tools.</p>
          </div>
          <UploadPanel onUploaded={() => { void fetchResources(); setShowUpload(false) }} />
        </section>
      )}

      <nav aria-label="Study Hub sections" className="grid grid-cols-1 gap-2 rounded-xl border-2 border-ink bg-paper-dark p-2 sm:grid-cols-3">
        {([
          { id: 'dashboard' as StudyHubTab, icon: Star, label: 'Dashboard' },
          { id: 'recommendations' as StudyHubTab, icon: Youtube, label: 'Recommendations' },
          { id: 'materials' as StudyHubTab, icon: FileText, label: 'My Materials' },
        ]).map(({ id, icon: Icon, label }) => (
          <button type="button" role="tab" aria-selected={activeTab === id}
            key={id}
            onClick={() => setActiveTab(id)}
            className={`inline-flex min-h-11 items-center justify-center gap-2 rounded-lg border-2 px-3 py-2 text-sm font-bold transition-all
              ${activeTab === id
                ? 'border-ink bg-cobalt text-white shadow-comic-sm'
                : 'border-transparent bg-paper text-ink hover:border-ink'}`}>
            <Icon size={17} /> {label}
          </button>
        ))}
      </nav>

      {activeTab === 'dashboard' && !selected && (
        <div className="space-y-4">
          <section className="comic-panel p-4">
            <label htmlFor="adaptive-resource" className="mb-2 block text-sm font-semibold">
              Select material for adaptive learning
            </label>
            <div className="flex flex-col gap-3 sm:flex-row">
              <select
                id="adaptive-resource"
                value={adaptiveResourceId}
                onChange={(event) => {
                  const resourceId = event.target.value
                  setAdaptiveResourceId(resourceId)
                  setAdaptiveData(null)
                  if (resourceId) void fetchAdaptiveDashboard(resourceId)
                }}
                className="flex-1 rounded-lg border-2 border-ink bg-white px-3 py-2.5 text-sm"
              >
                <option value="">Choose a completed study material</option>
                {resources.filter(resource => resource.processing_status === 'completed').map(resource =>
                  <option key={resource.id} value={resource.id}>{resource.title}</option>
                )}
              </select>
              <button
                type="button"
                disabled={!adaptiveResourceId || loadingAdaptive}
                onClick={() => { void fetchAdaptiveDashboard() }}
                className="btn-comic-sm inline-flex min-h-11 items-center justify-center gap-2"
              >
                {loadingAdaptive ? <Loader2 size={17} className="animate-spin" /> : <RefreshCw size={17} />}
                Analyze selected material
              </button>
            </div>
          </section>
          <section aria-label="Study material overview" className="comic-panel space-y-4 p-4 sm:p-5">
            <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h2 className="font-comic text-xl">Your library</h2>
                <p className="text-xs text-ink-light">Overall material counts; adaptive progress below uses only your selected material.</p>
              </div>
              <button
                type="button"
                onClick={() => setActiveTab('materials')}
                className="inline-flex min-h-9 items-center gap-1 self-start text-sm font-bold text-cobalt hover:underline sm:self-auto"
              >
                View all materials <ArrowRight size={15} />
              </button>
            </div>

            <div className="grid grid-cols-3 gap-2">
              {[
                { label: 'Materials', value: resources.length, icon: FileText, color: 'bg-paper-dark' },
                { label: 'Ready', value: readyResourceCount, icon: CheckCircle, color: 'bg-teal/10' },
                { label: 'Processing', value: processingResourceCount, icon: Clock, color: 'bg-mustard/20' },
              ].map(({ label, value, icon: Icon, color }) => (
                <div key={label} className={`flex items-center gap-2 rounded-lg border border-ink/15 px-2.5 py-2 ${color}`}>
                  <Icon size={16} className="shrink-0 text-ink-light" />
                  <div className="min-w-0">
                    <p className="text-lg font-black leading-5">{loadingResources || resourceLoadError ? '—' : value}</p>
                    <p className="truncate text-[11px] text-ink-light">{label}</p>
                  </div>
                </div>
              ))}
            </div>

            <div>
              <h3 className="mb-2 text-sm font-bold">Recently updated</h3>
              {loadingResources ? (
                <p className="rounded-lg bg-paper-dark p-3 text-sm text-ink-light">Loading materials…</p>
              ) : resourceLoadError ? (
                <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg bg-paper-dark p-3 text-sm">
                  <span className="text-ink-light">Could not load recent materials.</span>
                  <button type="button" onClick={() => { void fetchResources() }} className="font-bold text-cobalt hover:underline">
                    Try again
                  </button>
                </div>
              ) : recentlyUpdatedResources.length > 0 ? (
                <div className="grid gap-2 sm:grid-cols-3">
                  {recentlyUpdatedResources.map(resource => (
                    <button
                      type="button"
                      key={resource.id}
                      onClick={() => {
                        setActiveTab('materials')
                        setSelected(resource)
                      }}
                      className="min-w-0 rounded-lg border-2 border-ink/20 bg-paper-dark p-3 text-left transition-colors hover:border-cobalt"
                    >
                      <span className="block truncate text-sm font-bold">{resource.title}</span>
                      <span className="mt-1 block truncate text-xs text-ink-light">
                        {resource.subject || resource.resource_type.toUpperCase()}
                      </span>
                      <span className="mt-2 block">
                        <StatusBadge status={resource.processing_status} />
                      </span>
                    </button>
                  ))}
                </div>
              ) : (
                <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border-2 border-dashed border-ink/30 bg-paper-dark p-3">
                  <p className="text-sm text-ink-light">Add a material to start searching and studying from your own files.</p>
                  <button type="button" onClick={() => setShowUpload(true)} className="font-bold text-cobalt hover:underline">
                    Add material
                  </button>
                </div>
              )}
            </div>
          </section>
          {!adaptiveResourceId ? (
            <div className="comic-panel p-8 text-center text-ink-light">
              Select one study material to generate accurate progress and recommendations.
            </div>
          ) : loadingAdaptive ? (
            <div className="comic-panel flex items-center gap-2 p-5 text-sm text-ink-light">
              <Loader2 size={18} className="animate-spin text-cobalt" /> Loading selected material progress…
            </div>
          ) : adaptiveData ? (
            <AdaptiveDashboard
              data={adaptiveData}
              onOpenTopic={handleOpenAdaptiveTopic}
              onRefresh={() => { void fetchAdaptiveDashboard() }}
            />
          ) : null}
        </div>
      )}

      {activeTab === 'recommendations' && (
      <section aria-label="Learning recommendations" className="comic-panel space-y-5 p-4 sm:p-6">

        <form onSubmit={handleStudySearch} className="flex flex-col gap-3 sm:flex-row sm:items-end">
          <div className="min-w-0 flex-1">
            <label htmlFor="study-search-query" className="mb-2 block text-sm font-semibold">
              Find learning resources
            </label>
            <textarea id="study-search-query" value={recommendationQuery} onChange={event => setRecommendationQuery(event.target.value)}
              rows={2}
              placeholder="e.g. machine learning, thermodynamics, or graph theory"
              className="w-full resize-none rounded-lg border-2 border-ink bg-white px-4 py-3 text-sm transition focus:border-cobalt focus:outline-none" />
          </div>
          <button type="submit" disabled={!recommendationQuery.trim() || searchLoading}
            className="btn-comic-sm inline-flex min-h-12 shrink-0 items-center justify-center gap-2 px-5 py-3 disabled:cursor-not-allowed">
            {searchLoading ? <Loader2 size={17} className="animate-spin" /> : <Search size={17} />}
            Search
          </button>
        </form>

        <div role="tabpanel" aria-label="Resource recommendations">
          <RecommendationsPanel topic={getRecommendationTopic(recommendationQuery)} searchTrigger={searchTrigger}
            onLoadingChange={setSearchLoading} />
        </div>
      </section>
      )}

      {(activeTab === 'materials' || selected) && (
      <section aria-labelledby="study-materials-heading" className="space-y-4">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <h2 id="study-materials-heading" className="font-comic text-2xl">
              {selected ? 'Material Details' : 'My Materials'}
              {!selected && <span className="ml-2 align-middle font-sans text-sm font-medium text-ink-light">({resources.length})</span>}
            </h2>
            {!selected && <p className="mt-1 text-sm text-ink-light">Your uploaded resources and study notes.</p>}
          </div>
          {!selected && resources.length > 0 && (
            <div className="flex flex-wrap items-center gap-2">
              <label className="flex items-center gap-2 text-sm font-semibold">
                <span className="whitespace-nowrap">Sort by</span>
                <select
                  value={materialSort}
                  onChange={(event) => setMaterialSort(event.target.value as typeof materialSort)}
                  className="rounded-lg border-2 border-ink bg-white px-3 py-2 text-sm focus:border-cobalt focus:outline-none"
                >
                  <option value="modified_desc">Date modified: newest</option>
                  <option value="modified_asc">Date modified: oldest</option>
                  <option value="name_asc">Name: A to Z</option>
                  <option value="name_desc">Name: Z to A</option>
                </select>
              </label>
              <label className="inline-flex items-center gap-2 rounded-lg border-2 border-ink bg-white px-3 py-2 text-sm font-semibold">
                <input
                  type="checkbox"
                  checked={groupBySubject}
                  onChange={(event) => setGroupBySubject(event.target.checked)}
                  className="h-4 w-4 accent-cobalt"
                />
                Categorize by subject
              </label>
            </div>
          )}
        </div>

        {!selected && (
          <div className="comic-panel-sm p-3">
            <RAGSearchPanel
              resources={resources}
              question={searchQuery}
              onQuestionChange={setSearchQuery}
              onLoadingChange={setSearchLoading}
              onOpenFile={file => { void handleOpenSearchFile(file) }}
              onDownloadFile={file => { void handleDownloadSearchFile(file) }}
            />
          </div>
        )}

        {selected ? (
          <ResourceDetail
            resource={selected}
            onBack={() => { setSelected(null); void fetchAdaptiveDashboard() }}
            onProgressChange={() => { void fetchAdaptiveDashboard() }}
          />
        ) : (
          <>
            {loadingResources && (
              <div className="flex items-center justify-center gap-2 py-12 text-sm text-ink-light">
                <Loader2 size={20} className="animate-spin text-cobalt" /> Loading materials…
              </div>
            )}
            {!loadingResources && resources.length === 0 && !pageError && (
              <div className="comic-panel space-y-3 border-dashed px-6 py-10 text-center">
                <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full border-2 border-ink bg-teal text-white shadow-comic-sm">
                  <GraduationCap size={24} />
                </div>
                <div>
                  <p className="font-semibold">No materials yet</p>
                  <p className="mt-1 text-sm text-ink-light">Add a file to search its contents and create study tools.</p>
                </div>
                <button onClick={() => setShowUpload(true)}
                  className="btn-comic-sm inline-flex items-center gap-2">
                  <Upload size={16} /> Add your first file
                </button>
              </div>
            )}
            {resources.length > 0 && (
              groupBySubject ? (
                <div className="space-y-5">
                  {subjectGroups.map(([subject, subjectResources]) => (
                    <section key={subject} aria-label={subject} className="space-y-3">
                      <div className="flex items-center gap-3">
                        <h3 className="font-comic text-xl">{subject}</h3>
                        <span className="rounded-full border-2 border-ink bg-paper-dark px-2 py-0.5 text-xs font-bold">
                          {subjectResources.length}
                        </span>
                        <div className="h-0.5 flex-1 bg-ink/20" />
                      </div>
                      <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
                        {subjectResources.map(resource => (
                          <ResourceCard key={resource.id} resource={resource} onDelete={handleDelete}
                            onReprocess={handleReprocess} onSelect={(item) => {
                              setActiveTab('materials')
                              setAdaptiveResourceId(item.id)
                              setSelected(item)
                            }} />
                        ))}
                      </div>
                    </section>
                  ))}
                </div>
              ) : (
                <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
                  {sortedResources.map(resource => (
                    <ResourceCard key={resource.id} resource={resource} onDelete={handleDelete}
                      onReprocess={handleReprocess} onSelect={(item) => {
                        setActiveTab('materials')
                        setAdaptiveResourceId(item.id)
                        setSelected(item)
                      }} />
                  ))}
                </div>
              )
            )}
          </>
        )}
      </section>
      )}
    </div>
  )
}
