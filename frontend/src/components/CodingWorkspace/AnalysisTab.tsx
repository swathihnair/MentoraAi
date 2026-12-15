import { useState, useEffect } from 'react'
import { Briefcase, TrendingUp, AlertCircle, Loader, ChevronDown, ChevronUp, Award } from 'lucide-react'
import codingApi from '../../services/codingApi'

interface AnalysisTabProps {
  connected: boolean
  leetcodeUsername?: string
}

export default function AnalysisTab({ connected, leetcodeUsername }: AnalysisTabProps) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [recommendation, setRecommendation] = useState<any>(null)
  const [expandedSection, setExpandedSection] = useState<string | null>(null)

  // Load recommendation when component mounts or connected changes
  useEffect(() => {
    if (connected && leetcodeUsername) {
      loadRecommendation()
    }
  }, [connected, leetcodeUsername])

  const loadRecommendation = async () => {
    setLoading(true)
    setError('')

    try {
      // Now using authenticated endpoint with actual username
      const result = await codingApi.getCareerRecommendation(leetcodeUsername)
      // The result structure is: { status, username, data: { ... } }
      setRecommendation(result.data || result)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load career recommendation')
    } finally {
      setLoading(false)
    }
  }

  if (!connected) {
    return (
      <div className="comic-panel p-12 bg-cobalt/10 border-3 border-dashed border-cobalt text-center">
        <Briefcase size={64} className="mx-auto mb-4 text-cobalt" />
        <p className="font-comic text-2xl mb-2">Career Analysis</p>
        <p className="text-ink-light text-sm">Connect your LeetCode account to see personalized career insights</p>
      </div>
    )
  }

  if (loading) {
    return (
      <div className="comic-panel p-12 text-center">
        <Loader size={48} className="mx-auto animate-spin text-cobalt mb-4" />
        <p className="font-comic text-lg">Analyzing your coding profile...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="comic-panel p-6 bg-tomato/10 border-2 border-tomato">
        <div className="flex items-center gap-2">
          <AlertCircle size={24} className="text-tomato" />
          <p className="font-comic text-sm text-tomato">{error}</p>
        </div>
      </div>
    )
  }

  if (!recommendation) {
    return (
      <div className="comic-panel p-12 bg-cobalt/10 border-3 border-dashed border-cobalt text-center">
        <p className="font-comic text-lg">No analysis available yet</p>
        <p className="text-ink-light text-sm mt-2">Click "Reload" to fetch your analysis</p>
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

  return (
    <div className="space-y-4">
      {/* Profile Summary */}
      <div className="comic-panel p-6 border-3 border-cobalt bg-cobalt/5">
        <h3 className="font-comic text-2xl mb-4 flex items-center gap-2">
          <Award size={28} className="text-cobalt" />
          Your Profile Analysis
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
          <div className="bg-blue-100 p-4 rounded border-2 border-cobalt">
            <p className="text-xs text-ink-light font-bold mb-1">SKILL LEVEL</p>
            <p className="font-comic text-2xl text-cobalt">{recommendation.skill_assessment?.level}</p>
          </div>
          <div className="bg-green-100 p-4 rounded border-2 border-teal">
            <p className="text-xs text-ink-light font-bold mb-1">PROBLEMS SOLVED</p>
            <p className="font-comic text-2xl text-teal">{recommendation.profile_summary?.total_problems_solved}</p>
          </div>
          <div className="bg-yellow-100 p-4 rounded border-2 border-mustard">
            <p className="text-xs text-ink-light font-bold mb-1">ACCEPTANCE RATE</p>
            <p className="font-comic text-2xl text-mustard">{recommendation.profile_summary?.acceptance_rate?.toFixed(1)}%</p>
          </div>
          <div className="bg-purple-100 p-4 rounded border-2 border-purple-600">
            <p className="text-xs text-ink-light font-bold mb-1">NEXT LEVEL</p>
            <p className="font-comic text-sm text-purple-600">{recommendation.learning_roadmap?.target_level}</p>
          </div>
        </div>
      </div>

      {/* Skill Assessment */}
      <ExpandableSection title="📊 Skill Assessment">
        <div className="space-y-3">
          <div>
            <div className="flex justify-between mb-2">
              <span className="text-sm font-bold">Skill Score</span>
              <span className="text-sm font-bold">{recommendation.skill_assessment?.skill_score || 0}</span>
            </div>
            <div className="w-full bg-gray-300 h-3 rounded overflow-hidden">
              <div
                className="bg-green-600 h-3"
                style={{ width: `${Math.min((recommendation.skill_assessment?.skill_score || 0) / 10, 100)}%` }}
              />
            </div>
          </div>

          <div className="grid grid-cols-3 gap-2 mt-4">
            <div className="bg-green-100 p-3 rounded text-center">
              <p className="text-xs text-gray-600">Easy</p>
              <p className="font-bold text-green-700">{recommendation.skill_assessment?.easy_ratio?.toFixed(1)}%</p>
            </div>
            <div className="bg-yellow-100 p-3 rounded text-center">
              <p className="text-xs text-gray-600">Medium</p>
              <p className="font-bold text-yellow-700">{recommendation.skill_assessment?.medium_ratio?.toFixed(1)}%</p>
            </div>
            <div className="bg-red-100 p-3 rounded text-center">
              <p className="text-xs text-gray-600">Hard</p>
              <p className="font-bold text-red-700">{recommendation.skill_assessment?.hard_ratio?.toFixed(1)}%</p>
            </div>
          </div>
        </div>
      </ExpandableSection>

      {/* Career Paths */}
      <ExpandableSection title="💼 Recommended Career Paths">
        <div className="space-y-3">
          {recommendation.recommended_career_paths?.map((path: any, idx: number) => (
            <div key={idx} className="comic-panel p-4 border-2 border-cobalt">
              <div className="flex justify-between items-start mb-2">
                <h4 className="font-comic font-bold text-lg">{path.path}</h4>
                <span className={`text-xs font-bold px-3 py-1 rounded ${
                  path.fit === 'High' ? 'bg-green-200 text-green-800' :
                  path.fit === 'Medium' ? 'bg-yellow-200 text-yellow-800' :
                  'bg-red-200 text-red-800'
                }`}>
                  {path.fit} Fit
                </span>
              </div>
              <p className="text-sm text-ink-light mb-2">{path.requirements}</p>
              <p className="text-xs text-ink-light">⏱️ {path.timeline}</p>
              {path.focus_areas && (
                <p className="text-xs mt-2 text-cobalt font-bold">Focus: {path.focus_areas}</p>
              )}
            </div>
          ))}
        </div>
      </ExpandableSection>

      {/* Learning Roadmap */}
      <ExpandableSection title="🗺️ Learning Roadmap">
        <div className="space-y-3">
          <div className="bg-cobalt/10 p-3 rounded">
            <p className="text-sm"><strong>Target Level:</strong> {recommendation.learning_roadmap?.target_level}</p>
            <p className="text-sm"><strong>Timeline:</strong> {recommendation.learning_roadmap?.estimated_duration}</p>
            <p className="text-sm"><strong>Total Problems:</strong> {recommendation.learning_roadmap?.total_problems_to_solve}</p>
          </div>
          {recommendation.learning_roadmap?.phases?.map((phase: any, idx: number) => (
            <div key={idx} className="comic-panel p-4 border-2 border-teal">
              <div className="flex items-start gap-3 mb-2">
                <div className="w-8 h-8 rounded-full bg-teal text-white flex items-center justify-center font-bold text-sm">
                  {idx + 1}
                </div>
                <div className="flex-1">
                  <h4 className="font-comic font-bold">{phase.name}</h4>
                  <p className="text-xs text-ink-light">{phase.duration}</p>
                </div>
              </div>
              <p className="text-sm text-ink-light mb-2">{phase.description}</p>
              <p className="text-xs"><strong>Target:</strong> {phase.target_problems} problems • {phase.difficulty}</p>
            </div>
          ))}
        </div>
      </ExpandableSection>

      {/* Weak Areas */}
      {recommendation.weak_areas?.length > 0 && (
        <ExpandableSection title="⚠️ Areas for Improvement">
          <div className="space-y-3">
            {recommendation.weak_areas?.map((area: any, idx: number) => (
              <div
                key={idx}
                className={`comic-panel p-4 border-2 ${
                  area.severity === 'High'
                    ? 'border-tomato bg-tomato/5'
                    : 'border-mustard bg-mustard/5'
                }`}
              >
                <div className="flex justify-between items-start mb-2">
                  <h4 className="font-comic font-bold">{area.area}</h4>
                  <span className={`text-xs font-bold px-2 py-1 rounded ${
                    area.severity === 'High'
                      ? 'bg-tomato/20 text-tomato'
                      : 'bg-mustard/20 text-mustard'
                  }`}>
                    {area.severity}
                  </span>
                </div>
                <p className="text-sm text-ink-light mb-2">{area.recommendation}</p>
                <ul className="text-xs text-ink-light space-y-1">
                  {area.action_items?.map((item: string, i: number) => (
                    <li key={i}>✓ {item}</li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </ExpandableSection>
      )}

      {/* Interview Prep */}
      <ExpandableSection title="🎯 FAANG Interview Preparation">
        <div className="space-y-3">
          <div className="bg-cobalt/10 p-3 rounded">
            <p className="text-sm"><strong>Readiness Level:</strong> {recommendation.faang_interview_prep?.current_readiness}</p>
            <p className="text-sm"><strong>Timeline to Ready:</strong> {recommendation.faang_interview_prep?.estimated_timeline}</p>
          </div>
          <div className="comic-panel p-4 border-2 border-cobalt">
            <h4 className="font-comic font-bold mb-3">Week-by-Week Plan</h4>
            <div className="space-y-2">
              {recommendation.faang_interview_prep?.week_by_week_plan?.map((week: any, idx: number) => (
                <div key={idx} className="pb-2 border-b border-cobalt/20 last:border-b-0">
                  <p className="text-sm font-bold">{week.week}: {week.focus}</p>
                  <p className="text-xs text-ink-light">{week.problems} problems • {week.difficulty}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </ExpandableSection>
    </div>
  )
}
