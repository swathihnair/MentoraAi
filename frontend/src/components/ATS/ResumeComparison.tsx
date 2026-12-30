import { useState } from 'react'
import { Eye } from 'lucide-react'

interface ResumeComparisonProps {
  analysisId: string
  suggestions?: any[]
  onComplete: () => void
  onError: (error: string) => void
  onBack: () => void
}

export default function ResumeComparison({
  analysisId: _analysisId,
  suggestions: _suggestions,
  onComplete,
  onError: _onError,
  onBack
}: ResumeComparisonProps) {
  const [view, setView] = useState<'split' | 'original' | 'suggested'>('split')

  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h2 className="font-comic text-2xl mb-2">Step 5: Compare & Edit Resume</h2>
        <p className="text-ink-light">Review your original resume alongside suggested improvements</p>
      </div>

      {/* View Switcher */}
      <div className="flex gap-2 border-b-4 border-ink">
        {[
          { id: 'split', label: '👥 Side by Side' },
          { id: 'original', label: '📄 Original' },
          { id: 'suggested', label: '✨ Improved' }
        ].map((v) => (
          <button
            key={v.id}
            onClick={() => setView(v.id as any)}
            className={`px-4 py-3 font-comic text-lg uppercase transition-all ${
              view === v.id
                ? 'bg-cobalt text-paper shadow-comic'
                : 'text-ink hover:bg-paper'
            }`}
          >
            {v.label}
          </button>
        ))}
      </div>

      {/* Content Area */}
      <div className="comic-panel p-6 space-y-4">
        {view === 'split' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="border-2 border-ink rounded p-4">
              <p className="font-comic font-bold mb-3 text-ink">Original Resume</p>
              <div className="text-sm h-96 overflow-y-auto space-y-2">
                <p className="text-ink-light">Your current resume content...</p>
              </div>
            </div>
            <div className="border-2 border-teal rounded p-4">
              <p className="font-comic font-bold mb-3 text-teal">Improved Resume</p>
              <div className="text-sm h-96 overflow-y-auto space-y-2 bg-green-50">
                <p className="text-ink-light">Enhanced with accepted suggestions...</p>
              </div>
            </div>
          </div>
        )}

        {view === 'original' && (
          <div className="border-2 border-ink rounded p-4 h-96 overflow-y-auto">
            <p className="font-comic font-bold mb-3">Original Resume</p>
            <div className="text-sm space-y-2">
              <p className="text-ink-light">Your current resume content display...</p>
            </div>
          </div>
        )}

        {view === 'suggested' && (
          <div className="border-2 border-teal rounded p-4 h-96 overflow-y-auto bg-green-50">
            <p className="font-comic font-bold mb-3 text-teal">Improved Resume</p>
            <div className="text-sm space-y-2">
              <p className="text-ink-light">Merged version with all accepted suggestions...</p>
            </div>
          </div>
        )}
      </div>

      {/* Info */}
      <div className="comic-panel p-4 bg-blue-50 border-2 border-cobalt">
        <p className="font-comic font-bold text-cobalt mb-2">💡 Tips:</p>
        <ul className="text-sm text-ink-light space-y-1">
          <li>• Only accepted suggestions are reflected in the improved version</li>
          <li>• You can still manually edit content in the next step</li>
          <li>• All changes are non-destructive to your original resume</li>
        </ul>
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
          onClick={onComplete}
          className="ml-auto px-6 py-3 bg-cobalt text-paper font-comic rounded hover:shadow-comic transition-all flex items-center gap-2"
        >
          <Eye size={18} />
          Preview Download →
        </button>
      </div>
    </div>
  )
}
