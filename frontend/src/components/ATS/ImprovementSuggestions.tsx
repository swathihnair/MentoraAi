import { useEffect, useState, useRef } from 'react'
import { Lightbulb, Check, X } from 'lucide-react'
import api from '../../services/api'

interface Suggestion {
  id: string
  section: string
  priority: 'high' | 'medium' | 'low'
  original_text?: string
  suggested_text: string
  reasoning: string
  is_accepted: boolean
}

interface ImprovementSuggestionsProps {
  analysisId: string
  suggestions?: any[]
  onReady: () => void
  onError: (error: string) => void
  onLoading: (loading: boolean) => void
  onBack: () => void
}

export default function ImprovementSuggestions({
  analysisId,
  suggestions: initialSuggestions,
  onReady,
  onError,
  onLoading,
  onBack
}: ImprovementSuggestionsProps) {
  const [suggestions, setSuggestions] = useState<Suggestion[]>([])
  const [loading, setLoading] = useState(true)
  const [acceptedCount, setAcceptedCount] = useState(0)
  const hasRun = useRef(false)
  const isRunning = useRef(false)

  useEffect(() => {
    // Guard: Prevent double execution
    if (hasRun.current || isRunning.current) {
      console.log('[Suggestions] Skipping duplicate fetch')
      return
    }
    
    hasRun.current = true
    isRunning.current = true
    console.log('[Suggestions] Fetching suggestions for analysisId:', analysisId)

    const fetchSuggestions = async () => {
      try {
        // DON'T call onLoading(true) - causes unmount loop
        
        console.log('[Suggestions] Generating suggestions...')
        // First generate suggestions
        const generateRes = await api.client.post(`/ats/suggestions/${analysisId}`)
        console.log('[Suggestions] Generate response:', generateRes.data)
        
        console.log('[Suggestions] Fetching suggestions...')
        // Then fetch them
        const getRes = await api.client.get(`/ats/suggestions/${analysisId}`)
        console.log('[Suggestions] Fetched:', getRes.data)
        
        setSuggestions(getRes.data)
        onError('')
        setLoading(false)
      } catch (error) {
        console.error('[Suggestions] Error:', error)
        const message = error instanceof Error ? error.message : 'Failed to load suggestions'
        onError(message)
        setLoading(false)
      } finally {
        isRunning.current = false
      }
    }

    fetchSuggestions()
    
    return () => {
      console.log('[Suggestions] Component unmounting')
    }
  }, []) // Empty deps: run ONLY on mount

  const handleAcceptSuggestion = async (suggestionId: string) => {
    try {
      await api.client.patch(`/ats/suggestions/${suggestionId}`, {
        is_accepted: true
      })
      
      setSuggestions(suggestions.map(s =>
        s.id === suggestionId ? { ...s, is_accepted: true } : s
      ))
      setAcceptedCount(acceptedCount + 1)
    } catch (error) {
      onError('Failed to accept suggestion')
    }
  }

  const handleRejectSuggestion = async (suggestionId: string) => {
    try {
      await api.client.patch(`/ats/suggestions/${suggestionId}`, {
        is_accepted: false
      })
      
      setSuggestions(suggestions.map(s =>
        s.id === suggestionId ? { ...s, is_accepted: false } : s
      ))
    } catch (error) {
      onError('Failed to reject suggestion')
    }
  }

  if (loading) {
    return (
      <div className="comic-panel p-8 text-center">
        <div className="animate-spin h-12 w-12 border-4 border-cobalt border-t-transparent rounded-full mx-auto mb-3"></div>
        <p className="font-comic text-lg text-cobalt">Generating AI suggestions...</p>
      </div>
    )
  }

  const getSectionIcon = (section: string) => {
    const icons: Record<string, string> = {
      professional_summary: '📝',
      technical_skills: '💻',
      experience: '💼',
      education: '🎓',
      achievements: '🏆',
      grammar: '✍️',
      keywords: '🔑'
    }
    return icons[section] || '💡'
  }

  const getPriorityColor = (priority: string) => {
    return priority === 'high' ? 'border-tomato bg-red-50' : priority === 'medium' ? 'border-mustard bg-yellow-50' : 'border-teal bg-blue-50'
  }

  const toTitleCase = (str: string) => {
    return str.replace(/_/g, ' ').replace(/\w\S*/g, (txt) => {
      return txt.charAt(0).toUpperCase() + txt.substr(1).toLowerCase()
    })
  }

  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h2 className="font-comic text-2xl mb-2">Step 4: AI-Powered Suggestions</h2>
        <p className="text-ink-light">Review and accept suggestions to improve your resume</p>
        <p className="text-sm text-teal mt-2">✓ {acceptedCount} suggestions accepted</p>
      </div>

      {/* Suggestions */}
      <div className="space-y-4">
        {suggestions.length === 0 ? (
          <div className="comic-panel p-8 text-center">
            <p className="font-comic text-lg text-ink-light">No suggestions available. Your resume looks great!</p>
          </div>
        ) : (
          suggestions.map((suggestion) => (
            <div
              key={suggestion.id}
              className={`comic-panel p-6 border-2 border-l-4 ${getPriorityColor(suggestion.priority)}`}
            >
              <div className="flex items-start justify-between mb-3">
                <div>
                  <p className="font-comic text-lg flex items-center gap-2">
                    {getSectionIcon(suggestion.section)}
                    {toTitleCase(suggestion.section)}
                  </p>
                  <span className={`text-xs px-2 py-1 rounded font-bold mt-1 inline-block ${
                    suggestion.priority === 'high' ? 'bg-red-200 text-red-800' :
                    suggestion.priority === 'medium' ? 'bg-yellow-200 text-yellow-800' :
                    'bg-blue-200 text-blue-800'
                  }`}>
                    {suggestion.priority.toUpperCase()} PRIORITY
                  </span>
                </div>
                <div className="flex gap-2">
                  {!suggestion.is_accepted && (
                    <>
                      <button
                        onClick={() => handleAcceptSuggestion(suggestion.id)}
                        className="p-2 bg-green-500 text-white rounded hover:bg-green-600 transition-all"
                      >
                        <Check size={18} />
                      </button>
                      <button
                        onClick={() => handleRejectSuggestion(suggestion.id)}
                        className="p-2 bg-gray-400 text-white rounded hover:bg-gray-500 transition-all"
                      >
                        <X size={18} />
                      </button>
                    </>
                  )}
                  {suggestion.is_accepted && (
                    <span className="px-3 py-1 bg-green-500 text-white rounded text-sm font-comic">✓ Accepted</span>
                  )}
                </div>
              </div>

              {/* Reasoning */}
              <p className="text-sm text-ink-light mb-3 italic">💭 {suggestion.reasoning}</p>

              {/* Original */}
              {suggestion.original_text && (
                <div className="mb-3 p-3 bg-white bg-opacity-50 rounded border-l-2 border-ink">
                  <p className="text-xs font-comic text-ink-light mb-1">Original:</p>
                  <p className="text-sm">{suggestion.original_text}</p>
                </div>
              )}

              {/* Suggested */}
              <div className="p-3 bg-white bg-opacity-70 rounded border-l-2 border-teal">
                <p className="text-xs font-comic text-teal mb-1">✨ Suggested:</p>
                <p className="text-sm font-comic">{suggestion.suggested_text}</p>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Buttons */}
      <div className="flex gap-3">
        <button
          onClick={onBack}
          className="px-6 py-3 bg-gray-300 text-ink font-comic rounded hover:shadow-comic transition-all"
        >
          ← Back
        </button>
        <button
          onClick={onReady}
          className="ml-auto px-6 py-3 bg-green-500 text-white font-comic rounded hover:shadow-comic transition-all"
        >
          ✓ Complete Analysis
        </button>
      </div>
    </div>
  )
}
