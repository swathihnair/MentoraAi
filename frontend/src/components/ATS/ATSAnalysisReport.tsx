import { useEffect, useState, useRef } from 'react'
import { TrendingUp, AlertCircle, CheckCircle } from 'lucide-react'
import ATSScoreCard from './ATSScoreCard'
import MissingKeywords from './MissingKeywords'
import api from '../../services/api'

interface ATSAnalysisReportProps {
  resumePath: string
  jobDescription: string
  targetRole?: string
  onAnalysisComplete: (data: { analysisId: string; suggestions: any[] }) => void
  onError: (error: string) => void
  onLoading: (loading: boolean) => void
  onBack: () => void
}

export default function ATSAnalysisReport({
  resumePath,
  jobDescription,
  targetRole,
  onAnalysisComplete,
  onError,
  onLoading,
  onBack
}: ATSAnalysisReportProps) {
  const [analysis, setAnalysis] = useState<any>(null)
  const [analyzing, setAnalyzing] = useState(true)
  const hasRun = useRef(false)
  const isRunning = useRef(false)

  useEffect(() => {
    // Guard: Prevent double execution in React Strict Mode or any re-renders
    if (hasRun.current || isRunning.current) {
      console.log('[ATS] Skipping duplicate analysis call')
      return
    }
    
    hasRun.current = true
    isRunning.current = true
    console.log('[ATS] Starting analysis...')

    const performAnalysis = async () => {
      try {
        // DON'T call onLoading(true) - it unmounts this component!
        
        console.log('[ATS] Calling API with:', { resumePath, jobDescription, targetRole })
        
        // Call backend API
        const response = await api.client.post('/ats/analyze', {
          resume_path: resumePath,
          job_description: jobDescription,
          target_role: targetRole
        })

        console.log('[ATS] Analysis complete:', response.data)
        
        setAnalysis(response.data)
        onError('')
        setAnalyzing(false)
      } catch (error) {
        console.error('[ATS] Analysis error:', error)
        const message = error instanceof Error ? error.message : 'Analysis failed'
        onError(message)
        setAnalyzing(false)
      } finally {
        isRunning.current = false
      }
    }

    performAnalysis()
    
    // Cleanup function
    return () => {
      console.log('[ATS] Component unmounting')
    }
  }, []) // Empty deps: run ONLY on mount

  if (analyzing) {
    return (
      <div className="comic-panel p-8 text-center">
        <div className="animate-spin h-12 w-12 border-4 border-cobalt border-t-transparent rounded-full mx-auto mb-3"></div>
        <p className="font-comic text-lg text-cobalt">Analyzing your resume...</p>
      </div>
    )
  }

  if (!analysis) {
    return (
      <div className="comic-panel p-8 text-center">
        <p className="font-comic text-lg text-tomato">Analysis failed. Please try again.</p>
      </div>
    )
  }

  const { scores, keyword_match, formatting_issues } = analysis

  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h2 className="font-comic text-2xl mb-2">Step 3: Analysis Results</h2>
        <p className="text-ink-light">Here's how your resume performs against the job description</p>
      </div>

      {/* Main Scores Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <ATSScoreCard
          title="ATS Compatibility"
          score={scores.ats_compatibility_score}
          description="How well your resume is formatted for ATS parsing"
          color="cobalt"
        />
        <ATSScoreCard
          title="Job Match"
          score={scores.job_match_score}
          description="How well you match the job description"
          color="teal"
        />
        <ATSScoreCard
          title="Technical Skills"
          score={scores.technical_skills_match}
          description="Match with required technical skills"
          color="green"
        />
        <ATSScoreCard
          title="Experience"
          score={scores.experience_relevance}
          description="Relevance of your work experience"
          color="purple"
        />
      </div>

      {/* Keywords Section */}
      <MissingKeywords
        foundKeywords={keyword_match.found_keywords}
        missingKeywords={keyword_match.missing_keywords}
        foundSkills={keyword_match.found_skills}
        missingSkills={keyword_match.missing_skills}
      />

      {/* Formatting Issues */}
      {formatting_issues && formatting_issues.length > 0 && (
        <div className="comic-panel p-6 space-y-4">
          <h3 className="font-comic text-xl flex items-center gap-2">
            <AlertCircle className="text-mustard" size={24} />
            Formatting Issues
          </h3>
          <div className="space-y-3">
            {formatting_issues.map((issue: any, idx: number) => (
              <div
                key={idx}
                className={`p-4 border-l-4 ${
                  issue.severity === 'high'
                    ? 'border-tomato bg-red-50'
                    : issue.severity === 'medium'
                    ? 'border-mustard bg-yellow-50'
                    : 'border-teal bg-blue-50'
                }`}
              >
                <p className="font-comic font-bold">{issue.issue}</p>
                <p className="text-sm text-ink-light mt-1">{issue.recommendation}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Buttons */}
      <div className="flex gap-3">
        <button
          onClick={onBack}
          className="px-6 py-3 bg-gray-300 text-ink font-comic rounded hover:shadow-comic transition-all"
        >
          ← Back
        </button>
        <button
          onClick={() => {
            onAnalysisComplete({
              analysisId: analysis.analysis_id,
              suggestions: []
            })
          }}
          className="ml-auto px-6 py-3 bg-cobalt text-paper font-comic rounded hover:shadow-comic transition-all"
        >
          Get AI Suggestions →
        </button>
      </div>
    </div>
  )
}
