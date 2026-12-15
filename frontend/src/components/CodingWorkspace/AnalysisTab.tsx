import { useState, useEffect } from 'react'
import { Briefcase, TrendingUp, AlertCircle, Loader, ChevronDown, ChevronUp, Award, BookOpen, Zap } from 'lucide-react'
import axios from 'axios'

interface AnalysisTabProps {
  connected: boolean
  leetcodeUsername?: string
}

export default function AnalysisTab({ connected, leetcodeUsername }: AnalysisTabProps) {
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [analysis, setAnalysis] = useState<any>(null)
  const [studyPlan, setStudyPlan] = useState<any>(null)
  const [expandedSection, setExpandedSection] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<'analysis' | 'plan'>('analysis')

  // Load analysis on mount
  useEffect(() => {
    console.log('AnalysisTab mounted. Connected:', connected, 'Username:', leetcodeUsername)
    loadAnalysis()
  }, [])

  const loadAnalysis = async () => {
    setLoading(true)
    setError('')
    console.log('Starting loadAnalysis...')

    try {
      const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
      console.log('Using API URL:', API_URL)

      // Try to get real LeetCode analysis
      console.log('Attempting to load real LeetCode analysis...')
      try {
        // Try with token if available
        const token = localStorage.getItem('token')
        if (token) {
          console.log('Token found, trying authenticated endpoint...')
          const headers = { 'Authorization': `Bearer ${token}` }
          const analysisRes = await axios.get(`${API_URL}/api/v1/leetcode/profile-analysis`, { headers })
          console.log('Real analysis success:', analysisRes.data)
          setAnalysis(analysisRes.data.analysis || analysisRes.data)
          
          try {
            const planRes = await axios.get(`${API_URL}/api/v1/leetcode/study-plan`, { headers })
            console.log('Study plan success:', planRes.data)
            setStudyPlan(planRes.data.study_plan || planRes.data)
          } catch (planErr) {
            console.log('Study plan failed, using default')
            setStudyPlan({
              goal: "Achieve your coding goals",
              total_days: 60,
              phases: [
                { phase: 1, name: "Foundation", duration_days: 15 },
                { phase: 2, name: "Core DSA", duration_days: 15 },
                { phase: 3, name: "Advanced", duration_days: 15 },
                { phase: 4, name: "Interview", duration_days: 15 }
              ]
            })
          }
          return
        }
      } catch (authErr: any) {
        console.log('Authenticated endpoint failed:', authErr.message)
      }

      // Fallback to demo if auth fails
      console.log('Falling back to public demo endpoint...')
      const demoRes = await axios.get(`${API_URL}/api/v1/leetcode/profile-analysis-demo`)
      console.log('Demo analysis loaded:', demoRes.data)
      setAnalysis(demoRes.data.analysis || demoRes.data)

      setStudyPlan({
        goal: "Achieve your coding goals",
        total_days: 60,
        phases: [
          { phase: 1, name: "Foundation", duration_days: 15 },
          { phase: 2, name: "Core DSA", duration_days: 15 },
          { phase: 3, name: "Advanced", duration_days: 15 },
          { phase: 4, name: "Interview", duration_days: 15 }
        ]
      })

    } catch (err: any) {
      console.error('Fatal error:', err.message)
      setError(err.message || 'Failed to load analysis')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="comic-panel p-12 text-center">
        <Loader size={48} className="mx-auto animate-spin text-cobalt mb-4" />
        <p className="font-comic text-lg">🤖 Loading your analysis...</p>
        <p className="text-ink-light text-sm mt-2">Just a moment</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="comic-panel p-6 bg-tomato/10 border-2 border-tomato">
        <div className="flex items-center gap-2 mb-4">
          <AlertCircle size={24} className="text-tomato" />
          <p className="font-comic text-sm text-tomato">{error}</p>
        </div>
        <button
          onClick={loadAnalysis}
          className="px-4 py-2 bg-tomato text-white rounded font-comic hover:bg-tomato/80"
        >
          🔄 Retry
        </button>
      </div>
    )
  }

  if (!analysis) {
    return (
      <div className="comic-panel p-12 text-center">
        <p className="font-comic text-lg">No analysis available</p>
        <button
          onClick={loadAnalysis}
          className="mt-4 px-4 py-2 bg-cobalt text-white rounded font-comic"
        >
          Load Analysis
        </button>
      </div>
    )
  }

  const ExpandableSection = ({ title, children }: any) => (
    <div className="comic-panel border-2 border-cobalt">
      <button
        onClick={() => setExpandedSection(expandedSection === title ? null : title)}
        className="w-full p-4 flex items-center justify-between hover:bg-cobalt/5 transition-colors"
      >
        <h3 className="font-comic text-lg">{title}</h3>
        {expandedSection === title ? <ChevronUp size={24} /> : <ChevronDown size={24} />}
      </button>
      {expandedSection === title && <div className="p-4 border-t-2 border-cobalt/20">{children}</div>}
    </div>
  )

  if (activeTab === 'analysis' && analysis) {
    return (
      <div className="space-y-4">
        {/* Tab Selector */}
        <div className="flex gap-2 border-b-2 border-cobalt">
          <button
            onClick={() => setActiveTab('analysis')}
            className={`px-4 py-2 font-comic flex items-center gap-2 ${
              activeTab === 'analysis'
                ? 'border-b-4 border-cobalt text-cobalt font-bold'
                : 'text-ink-light hover:text-ink'
            }`}
          >
            <Briefcase size={20} /> Analysis
          </button>
          <button
            onClick={() => setActiveTab('plan')}
            className={`px-4 py-2 font-comic flex items-center gap-2 ${
              activeTab === 'plan'
                ? 'border-b-4 border-teal text-teal font-bold'
                : 'text-ink-light hover:text-ink'
            }`}
          >
            <BookOpen size={20} /> Study Plan
          </button>
        </div>

        {/* Profile Analysis */}
        <div className="comic-panel p-6 border-3 border-cobalt bg-cobalt/5">
          <h3 className="font-comic text-2xl mb-4 flex items-center gap-2">
            <Zap size={28} className="text-cobalt" />
            🤖 AI Analysis - {analysis.skill_level || 'Analysis'}
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <div className="bg-blue-100 p-4 rounded border-2 border-cobalt">
              <p className="text-xs text-ink-light font-bold mb-1">SKILL LEVEL</p>
              <p className="font-comic text-2xl text-cobalt">{analysis.skill_level || 'N/A'}</p>
              <p className="text-xs text-ink-light mt-1">Score: {analysis.skill_score || 0}/100</p>
            </div>
            <div className="bg-green-100 p-4 rounded border-2 border-teal">
              <p className="text-xs text-ink-light font-bold mb-1">NEXT GOAL</p>
              <p className="font-comic text-sm text-teal">{analysis.next_career_level || 'N/A'}</p>
              <p className="text-xs text-ink-light mt-1">~{analysis.estimated_days_to_goal || 0} days</p>
            </div>
            <div className="bg-yellow-100 p-4 rounded border-2 border-mustard">
              <p className="text-xs text-ink-light font-bold mb-1">PROBLEMS</p>
              <p className="font-comic text-2xl text-mustard">{analysis.total_problems_to_solve || 0}</p>
            </div>
            <div className="bg-purple-100 p-4 rounded border-2 border-purple-600">
              <p className="text-xs text-ink-light font-bold mb-1">DAILY TARGET</p>
              <p className="font-comic text-2xl text-purple-600">{analysis.daily_problem_target || 0}</p>
              <p className="text-xs text-ink-light mt-1">problems/day</p>
            </div>
          </div>
        </div>

        {/* Strengths */}
        {analysis.strengths && analysis.strengths.length > 0 && (
          <ExpandableSection title="✅ Your Strengths">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {analysis.strengths.map((strength: string, idx: number) => (
                <div key={idx} className="bg-green-100 p-3 rounded border-l-4 border-green-600">
                  <p className="font-comic font-bold text-green-800">✓ {strength}</p>
                </div>
              ))}
            </div>
          </ExpandableSection>
        )}

        {/* Weak Areas */}
        {analysis.weak_areas && analysis.weak_areas.length > 0 && (
          <ExpandableSection title="⚠️ Areas to Improve">
            <div className="space-y-3">
              {analysis.weak_areas.map((area: any, idx: number) => (
                <div key={idx} className={`comic-panel p-4 border-2 ${
                  area.severity === 'High' ? 'border-tomato bg-tomato/5' :
                  area.severity === 'Medium' ? 'border-mustard bg-mustard/5' :
                  'border-teal bg-teal/5'
                }`}>
                  <div className="flex justify-between items-start mb-2">
                    <h4 className="font-comic font-bold">{area.topic || 'Topic'}</h4>
                    <span className={`text-xs font-bold px-2 py-1 rounded ${
                      area.severity === 'High' ? 'bg-tomato/20 text-tomato' :
                      area.severity === 'Medium' ? 'bg-mustard/20 text-mustard' :
                      'bg-teal/20 text-teal'
                    }`}>
                      {area.severity || 'Medium'}
                    </span>
                  </div>
                  <p className="text-sm text-ink-light mb-2">{area.reason || 'Area needs improvement'}</p>
                </div>
              ))}
            </div>
          </ExpandableSection>
        )}
      </div>
    )
  }

  if (activeTab === 'plan' && studyPlan) {
    return (
      <div className="space-y-4">
        {/* Tab Selector */}
        <div className="flex gap-2 border-b-2 border-cobalt">
          <button
            onClick={() => setActiveTab('analysis')}
            className={`px-4 py-2 font-comic flex items-center gap-2 ${
              activeTab === 'analysis'
                ? 'border-b-4 border-cobalt text-cobalt font-bold'
                : 'text-ink-light hover:text-ink'
            }`}
          >
            <Briefcase size={20} /> Analysis
          </button>
          <button
            onClick={() => setActiveTab('plan')}
            className={`px-4 py-2 font-comic flex items-center gap-2 ${
              activeTab === 'plan'
                ? 'border-b-4 border-teal text-teal font-bold'
                : 'text-ink-light hover:text-ink'
            }`}
          >
            <BookOpen size={20} /> Study Plan
          </button>
        </div>

        {/* Study Plan Header */}
        <div className="comic-panel p-6 border-3 border-teal bg-teal/5">
          <h3 className="font-comic text-2xl mb-4">
            🤖 {studyPlan.total_days || 60}-Day Study Plan
          </h3>
          <p className="text-ink-light">{studyPlan.goal || 'Personalized learning roadmap'}</p>
        </div>

        {/* Phases */}
        {studyPlan.phases && studyPlan.phases.length > 0 && (
          <div className="comic-panel p-6 border-2 border-teal">
            <h4 className="font-comic text-lg mb-4">📚 Learning Phases</h4>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
              {studyPlan.phases.map((phase: any, idx: number) => (
                <div key={idx} className="bg-white p-4 rounded border-2 border-teal">
                  <div className="w-8 h-8 rounded-full bg-teal text-white flex items-center justify-center font-bold text-sm mb-2">
                    {phase.phase || idx + 1}
                  </div>
                  <p className="font-comic font-bold text-sm">{phase.name || `Phase ${idx + 1}`}</p>
                  <p className="text-xs text-ink-light mt-2">{phase.duration_days || 15} days</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    )
  }

  return (
    <div className="comic-panel p-12 text-center">
      <p className="font-comic text-lg">Analysis Tab</p>
    </div>
  )
}
