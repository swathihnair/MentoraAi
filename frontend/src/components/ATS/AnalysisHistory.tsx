import { useEffect, useState } from 'react'
import { Calendar, TrendingUp, X } from 'lucide-react'
import api from '../../services/api'

interface AnalysisHistoryProps {
  onSelectAnalysis: (data: any) => void
  onClose: () => void
  onError: (error: string) => void
}

interface History {
  analysis_id: string
  target_role: string
  ats_compatibility_score: number
  job_match_score: number
  created_at: string
}

export default function AnalysisHistory({
  onSelectAnalysis,
  onClose,
  onError
}: AnalysisHistoryProps) {
  const [history, setHistory] = useState<History[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const response = await api.client.get('/ats/history')
        setHistory(response.data)
        onError('')
      } catch (error) {
        onError('Failed to load history')
      } finally {
        setLoading(false)
      }
    }

    fetchHistory()
  }, [onError])

  if (loading) {
    return (
      <div className="comic-panel p-8 text-center">
        <div className="animate-spin h-12 w-12 border-4 border-cobalt border-t-transparent rounded-full mx-auto mb-3"></div>
        <p className="font-comic text-lg">Loading history...</p>
      </div>
    )
  }

  return (
    <div className="comic-panel p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="font-comic text-2xl mb-1">📚 Analysis History</h2>
          <p className="text-ink-light">Your previous ATS analyses</p>
        </div>
        <button
          onClick={onClose}
          className="p-2 hover:bg-gray-200 rounded"
        >
          <X size={24} />
        </button>
      </div>

      {history.length === 0 ? (
        <div className="text-center py-8">
          <p className="font-comic text-ink-light">No previous analyses yet</p>
        </div>
      ) : (
        <div className="space-y-3">
          {history.map((item) => (
            <button
              key={item.analysis_id}
              onClick={() => onSelectAnalysis({ analysisId: item.analysis_id })}
              className="w-full text-left comic-panel p-4 border-2 border-ink hover:shadow-comic transition-all hover:border-cobalt"
            >
              <div className="flex items-start justify-between mb-2">
                <div>
                  <p className="font-comic font-bold text-lg">{item.target_role || 'Untitled Analysis'}</p>
                  <p className="text-sm text-ink-light flex items-center gap-2">
                    <Calendar size={14} />
                    {new Date(item.created_at).toLocaleDateString()}
                  </p>
                </div>
                <div className="text-right">
                  <div className="flex items-center gap-1 justify-end mb-1">
                    <TrendingUp size={16} className="text-teal" />
                    <span className="font-bold text-teal">{Math.round(item.ats_compatibility_score)}%</span>
                  </div>
                  <p className="text-xs text-ink-light">ATS Score</p>
                </div>
              </div>
              <div className="flex gap-3">
                <div className="flex-1">
                  <p className="text-xs text-ink-light">ATS Compatibility</p>
                  <div className="w-full bg-gray-200 h-2 rounded mt-1">
                    <div
                      className="bg-teal h-full rounded"
                      style={{ width: `${item.ats_compatibility_score}%` }}
                    />
                  </div>
                </div>
                <div className="flex-1">
                  <p className="text-xs text-ink-light">Job Match</p>
                  <div className="w-full bg-gray-200 h-2 rounded mt-1">
                    <div
                      className="bg-cobalt h-full rounded"
                      style={{ width: `${item.job_match_score}%` }}
                    />
                  </div>
                </div>
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
