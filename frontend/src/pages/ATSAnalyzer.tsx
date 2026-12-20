import { useState } from 'react'
import { FileUp, Zap, CheckCircle, AlertCircle } from 'lucide-react'
import ResumeUpload from '../components/ATS/ResumeUpload'
import JobDescriptionInput from '../components/ATS/JobDescriptionInput'
import ATSAnalysisReport from '../components/ATS/ATSAnalysisReport'
import ImprovementSuggestions from '../components/ATS/ImprovementSuggestions'
import AnalysisHistory from '../components/ATS/AnalysisHistory'
import { useAuth } from '../context/AuthContext'

type StepType = 'upload' | 'jobDescription' | 'analysis' | 'suggestions' | 'history'

interface AnalysisState {
  resumePath?: string
  resumeFileName?: string
  jobDescription?: string
  targetRole?: string
  analysisId?: string
  suggestions?: any[]
}

export default function ATSAnalyzer() {
  const { user } = useAuth()
  const [currentStep, setCurrentStep] = useState<StepType>('upload')
  const [analysisState, setAnalysisState] = useState<AnalysisState>({})
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [showHistory, setShowHistory] = useState(false)
  const [analysisKey, setAnalysisKey] = useState(0)

  console.log('[ATSAnalyzer] Render:', { currentStep, loading, analysisState })

  const handleResumeUpload = (data: { path: string; fileName: string }) => {
    console.log('[ATSAnalyzer] handleResumeUpload:', data)
    setAnalysisState(prev => ({
      ...prev,
      resumePath: data.path,
      resumeFileName: data.fileName
    }))
    setCurrentStep('jobDescription')
    setError('')
  }

  const handleJobDescriptionSubmit = (jd: string, role?: string) => {
    console.log('[ATSAnalyzer] handleJobDescriptionSubmit:', { jd, role })
    setAnalysisState(prev => ({
      ...prev,
      jobDescription: jd,
      targetRole: role
    }))
    setAnalysisKey(prev => prev + 1) // Increment key to force fresh mount
    setCurrentStep('analysis')
    setError('')
  }

  const handleAnalysisComplete = (data: { analysisId: string; suggestions: any[] }) => {
    setAnalysisState(prev => ({
      ...prev,
      analysisId: data.analysisId,
      suggestions: data.suggestions
    }))
    setCurrentStep('suggestions')
    setError('')
  }

  const handleSuggestionsReady = () => {
    // Skip editor, go straight to completion
    alert('Analysis complete! You can now download your report or start a new analysis.')
    // Could optionally reset or show a completion screen
  }

  const handleHistorySelect = (historyData: any) => {
    setAnalysisState(historyData)
    setCurrentStep('suggestions')
    setShowHistory(false)
  }

  const resetAnalysis = () => {
    setAnalysisState({})
    setCurrentStep('upload')
    setError('')
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="comic-panel p-6">
        <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
          <Zap size={40} className="text-cobalt" />
          ATS Resume Analyzer
        </h1>
        <p className="text-ink-light">Optimize your resume for Applicant Tracking Systems and boost your chances</p>
      </div>

      {/* Step Indicators */}
      <div className="flex gap-2 overflow-x-auto pb-2">
        {[
          { step: 'upload', label: 'Upload', icon: '📄' },
          { step: 'jobDescription', label: 'Job Description', icon: '📋' },
          { step: 'analysis', label: 'Analysis', icon: '📊' },
          { step: 'suggestions', label: 'Suggestions', icon: '💡' }
        ].map((item) => (
          <button
            key={item.step}
            onClick={() => currentStep === item.step && setShowHistory(true)}
            className={`comic-panel px-4 py-2 font-comic whitespace-nowrap transition-all ${
              currentStep === item.step
                ? 'bg-cobalt text-paper shadow-comic'
                : currentStep > item.step || (item.step === 'history' && currentStep)
                ? 'bg-teal text-paper'
                : 'bg-gray-200 text-ink'
            }`}
          >
            {item.icon} {item.label}
          </button>
        ))}
        <button
          onClick={() => setShowHistory(!showHistory)}
          className={`comic-panel px-4 py-2 font-comic whitespace-nowrap transition-all ${
            showHistory ? 'bg-mustard text-ink shadow-comic' : 'bg-gray-200 text-ink hover:bg-gray-300'
          }`}
        >
          📚 History
        </button>
      </div>

      {/* Error Message */}
      {error && (
        <div className="comic-panel p-4 bg-red-100 border-2 border-tomato flex gap-3">
          <AlertCircle className="text-tomato flex-shrink-0 mt-1" size={24} />
          <div>
            <p className="font-comic text-red-800 font-bold">Error</p>
            <p className="text-sm text-red-700">{error}</p>
          </div>
        </div>
      )}

      {/* Loading State */}
      {loading && (
        <div className="comic-panel p-8 text-center bg-paper-light">
          <div className="animate-spin h-12 w-12 border-4 border-cobalt border-t-transparent rounded-full mx-auto mb-3"></div>
          <p className="font-comic text-lg text-cobalt">Analyzing...</p>
        </div>
      )}

      {/* Content */}
      {!loading && !showHistory && (
        <div>
          {currentStep === 'upload' && (
            <ResumeUpload
              onUpload={handleResumeUpload}
              onError={setError}
            />
          )}

          {currentStep === 'jobDescription' && analysisState.resumePath && (
            <JobDescriptionInput
              resumeFileName={analysisState.resumeFileName}
              onSubmit={handleJobDescriptionSubmit}
              onBack={() => setCurrentStep('upload')}
            />
          )}

          {currentStep === 'analysis' && analysisState.resumePath && analysisState.jobDescription && (
            <ATSAnalysisReport
              key={`analysis-${analysisKey}`}
              resumePath={analysisState.resumePath}
              jobDescription={analysisState.jobDescription}
              targetRole={analysisState.targetRole}
              onAnalysisComplete={handleAnalysisComplete}
              onError={setError}
              onLoading={setLoading}
              onBack={() => setCurrentStep('jobDescription')}
            />
          )}

          {currentStep === 'suggestions' && analysisState.analysisId && (
            <ImprovementSuggestions
              key={`suggestions-${analysisState.analysisId}`}
              analysisId={analysisState.analysisId}
              suggestions={analysisState.suggestions}
              onReady={handleSuggestionsReady}
              onError={setError}
              onLoading={setLoading}
              onBack={() => setCurrentStep('analysis')}
            />
          )}
        </div>
      )}

      {/* History View */}
      {showHistory && (
        <AnalysisHistory
          onSelectAnalysis={handleHistorySelect}
          onClose={() => setShowHistory(false)}
          onError={setError}
        />
      )}

      {/* Button Group */}
      {!loading && !showHistory && currentStep !== 'upload' && (
        <div className="flex gap-3 justify-between">
          <button
            onClick={() => {
              const steps: StepType[] = ['upload', 'jobDescription', 'analysis', 'suggestions']
              const currentIndex = steps.indexOf(currentStep)
              if (currentIndex > 0) {
                setCurrentStep(steps[currentIndex - 1])
              }
            }}
            className="comic-panel px-6 py-2 font-comic bg-gray-300 text-ink hover:shadow-comic transition-all"
          >
            ← Back
          </button>
          <button
            onClick={resetAnalysis}
            className="comic-panel px-6 py-2 font-comic bg-mustard text-ink hover:shadow-comic transition-all ml-auto"
          >
            Start New Analysis
          </button>
        </div>
      )}
    </div>
  )
}
