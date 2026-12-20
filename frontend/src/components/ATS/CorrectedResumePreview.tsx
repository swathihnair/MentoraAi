import { useState } from 'react'
import { Download, FileText } from 'lucide-react'
import api from '../../services/api'

interface CorrectedResumePreviewProps {
  analysisId: string
  onReset: () => void
  onError: (error: string) => void
}

export default function CorrectedResumePreview({
  analysisId,
  onReset,
  onError
}: CorrectedResumePreviewProps) {
  const [downloading, setDownloading] = useState(false)
  const [downloadedFormat, setDownloadedFormat] = useState<'pdf' | 'docx' | null>(null)

  const handleDownload = async (format: 'pdf' | 'docx') => {
    try {
      setDownloading(true)
      
      // Create download link
      const response = await api.client.get(
        `/ats/download/${analysisId}`,
        {
          params: { format },
          responseType: 'blob'
        }
      )

      // Create blob link and download
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `corrected_resume.${format}`)
      document.body.appendChild(link)
      link.click()
      link.parentElement?.removeChild(link)
      
      setDownloadedFormat(format)
    } catch (error) {
      onError(`Download failed: ${error instanceof Error ? error.message : 'Unknown error'}`)
    } finally {
      setDownloading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h2 className="font-comic text-2xl mb-2">Step 6: Download Your Resume</h2>
        <p className="text-ink-light">Your optimized resume is ready for download</p>
      </div>

      {/* Resume Preview */}
      <div className="comic-panel p-8 bg-paper-light space-y-4">
        <div className="text-center">
          <FileText size={64} className="mx-auto mb-3 text-cobalt" />
          <p className="font-comic text-2xl font-bold mb-2">Corrected Resume</p>
          <p className="text-ink-light">Your ATS-optimized resume with AI improvements</p>
        </div>

        {/* Preview Content */}
        <div className="border-2 border-ink rounded p-6 bg-white h-96 overflow-y-auto">
          <p className="text-sm text-ink">
            Your corrected resume content preview will appear here...
          </p>
        </div>
      </div>

      {/* Download Options */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {[
          {
            format: 'pdf' as const,
            icon: '📄',
            title: 'PDF Format',
            description: 'Most compatible, great for printing',
            color: 'bg-red-100 border-red-500'
          },
          {
            format: 'docx' as const,
            icon: '📝',
            title: 'DOCX Format',
            description: 'Easy to edit in Word',
            color: 'bg-blue-100 border-cobalt'
          }
        ].map((option) => (
          <button
            key={option.format}
            onClick={() => handleDownload(option.format)}
            disabled={downloading}
            className={`comic-panel p-6 border-2 ${option.color} text-left hover:shadow-comic transition-all disabled:opacity-50`}
          >
            <div className="text-3xl mb-2">{option.icon}</div>
            <p className="font-comic font-bold">{option.title}</p>
            <p className="text-sm text-ink-light mb-3">{option.description}</p>
            <div className="flex items-center gap-2 font-comic">
              <Download size={16} />
              {downloading ? 'Downloading...' : 'Download'}
              {downloadedFormat === option.format && ' ✓'}
            </div>
          </button>
        ))}
      </div>

      {/* Stats */}
      <div className="comic-panel p-6 space-y-3">
        <p className="font-comic text-lg font-bold">📊 Resume Improvements</p>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {[
            { label: 'Keywords', value: '+8' },
            { label: 'Skills', value: '+3' },
            { label: 'Formatting', value: '+5' },
            { label: 'Score Boost', value: '+18%' }
          ].map((stat) => (
            <div key={stat.label} className="text-center p-3 bg-blue-50 rounded border-2 border-cobalt">
              <p className="text-2xl font-bold text-cobalt">{stat.value}</p>
              <p className="text-xs font-comic text-ink-light">{stat.label}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Next Steps */}
      <div className="comic-panel p-6 bg-green-50 border-2 border-green-500 space-y-3">
        <p className="font-comic text-lg font-bold text-green-800">🎯 Next Steps</p>
        <ol className="text-sm text-ink-light space-y-2 list-decimal list-inside">
          <li>Download your optimized resume</li>
          <li>Apply to jobs matching your target role</li>
          <li>Customize the resume for specific job descriptions</li>
          <li>Keep your original resume for reference</li>
        </ol>
      </div>

      {/* Buttons */}
      <div className="flex gap-3">
        <button
          onClick={onReset}
          className="px-6 py-3 bg-gray-300 text-ink font-comic rounded hover:shadow-comic transition-all"
        >
          ← Analyze Another Resume
        </button>
        <button
          onClick={() => alert('Feature coming soon!')}
          className="ml-auto px-6 py-3 bg-cobalt text-paper font-comic rounded hover:shadow-comic transition-all"
        >
          Apply Now →
        </button>
      </div>
    </div>
  )
}
