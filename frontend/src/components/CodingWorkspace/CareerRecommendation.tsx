import { useState } from 'react'
import { Briefcase, TrendingUp, AlertCircle, Loader, ChevronDown, ChevronUp } from 'lucide-react'
import codingApi from '../../services/codingApi'

interface CareerRecommendationProps {
  connected: boolean
}

export default function CareerRecommendation({ connected }: CareerRecommendationProps) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [recommendation, setRecommendation] = useState<any>(null)
  const [expandedSection, setExpandedSection] = useState<string | null>(null)

  const handleGenerateRecommendation = async () => {
    if (!connected) {
      setError('Please connect your LeetCode account first')
      return
    }

    setLoading(true)
    setError('')

    try {
      const result = await codingApi.getCareerRecommendation()
      setRecommendation(result.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate career recommendation')
    } finally {
      setLoading(false)
    }
  }

  if (!connected) {
    return (
      <div className="comic-panel p-6 bg-cobalt/10 border-3 border-dashed border-cobalt text-center">
        <Briefcase size={48} className="mx-auto mb-4 text-cobalt" />
        <p className="font-comic text-lg mb-2">Career Recommendation</p>
        <p className="text-ink-light text-sm">Connect your LeetCode account to get personalized career insights</p>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {error && (
        <div className="comic-panel p-4 bg-tomato/10 border-2 border-tomato">
          <div className="flex items-center gap-2">
            <AlertCircle size={20} className="text-tomato" />
            <p className="font-comic text-sm text-tomato">{error}</p>
          </div>
        </div>
      )}

      {!recommendation ? (
        <button
          onClick={handleGenerateRecommendation}
          disabled={loading}
          className="w-full btn-comic flex items-center justify-center gap-2 disabled:opacity-50"
        >
          {loading ? (
            <>
              <Loader size={20} className="animate-spin" />
              Generating Recommendation...
            </>
          ) : (
            <>
              <Briefcase size={20} />
              Generate Career Recommendation
            </>
          )}
        </button>
      ) : (
        <div className="space-y-4">
          {/* Profile Summary */}
          <div className="comic-panel p-6 border-3 border-cobalt">
            <h3 className="font-comic text-2xl mb-4 flex items-center gap-2">
              <TrendingUp size={28} className="text-cobalt" />
              Your Profile
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              <div className="bg-cobalt/10 p-3 rounded">
                <p className="text-xs text-ink-light">Total Problems Solved</p>
                <p className="font-bold text-2xl text-cobalt">{recommendation.profile_summary?.total_problems_solved}</p>
              </div>
              <div className="bg-teal/10 p-3 rounded">
                <p className="text-xs text-ink-light">Skill Level</p>
                <p className="font-bold text-2xl text-teal">{recommendation.skill_assessment?.level}</p>
              </div>
              <div className="bg-mustard/10 p-3 rounded">
                <p className="text-xs text-ink-light">Acceptance Rate</p>
                <p className="font-bold text-2xl text-mustard">{recommendation.profile_summary?.acceptance_rate?.toFixed(1)}%</p>
              </div>
            </div>
          </div>

          {/* Skill Assessment */}
          <ExpandableSection
            title="Skill Assessment"
            expanded={expandedSection === 'skill'}
            onToggle={() => setExpandedSection(expandedSection === 'skill' ? null : 'skill')}
          >
            <div className="space-y-3">
              <div className="bg-green-100 p-3 rounded">
                <p className="text-sm font-bold">Easy Problems: {recommendation.skill_assessment?.easy_ratio}%</p>
                <div className="w-full bg-gray-200 h-2 rounded mt-1">
                  <div
                    className="bg-green-600 h-2 rounded"
                    style={{ width: `${recommendation.skill_assessment?.easy_ratio}%` }}
                  />
                </div>
              </div>
              <div className="bg-yellow-100 p-3 rounded">
                <p className="text-sm font-bold">Medium Problems: {recommendation.skill_assessment?.medium_ratio}%</p>
                <div className="w-full bg-gray-200 h-2 rounded mt-1">
                  <div
                    className="bg-yellow-600 h-2 rounded"
                    style={{ width: `${recommendation.skill_assessment?.medium_ratio}%` }}
                  />
                </div>
              </div>
              <div className="bg-red-100 p-3 rounded">
                <p className="text-sm font-bold">Hard Problems: {recommendation.skill_assessment?.hard_ratio}%</p>
                <div className="w-full bg-gray-200 h-2 rounded mt-1">
                  <div
                    className="bg-red-600 h-2 rounded"
                    style={{ width: `${recommendation.skill_assessment?.hard_ratio}%` }}
                  />
                </div>
              </div>
            </div>
          </ExpandableSection>

          {/* Recommended Career Paths */}
          <ExpandableSection
            title="Recommended Career Paths"
            expanded={expandedSection === 'careers'}
            onToggle={() => setExpandedSection(expandedSection === 'careers' ? null : 'careers')}
          >
            <div className="space-y-3">
              {recommendation.recommended_career_paths?.map((path: any, idx: number) => (
                <div key={idx} className="comic-panel p-4 border-2 border-cobalt">
                  <div className="flex justify-between items-start mb-2">
                    <h4 className="font-comic font-bold text-lg">{path.path}</h4>
                    <span className={`text-xs font-bold px-2 py-1 rounded ${
                      path.fit === 'High' ? 'bg-green-200 text-green-800' :
                      path.fit === 'Medium' ? 'bg-yellow-200 text-yellow-800' :
                      'bg-red-200 text-red-800'
                    }`}>
                      {path.fit} Fit
                    </span>
                  </div>
                  <p className="text-sm text-ink-light mb-2">{path.requirements}</p>
                  <p className="text-xs text-ink-light">⏱️ {path.timeline}</p>
                </div>
              ))}
            </div>
          </ExpandableSection>

          {/* Learning Roadmap */}
          <ExpandableSection
            title="Learning Roadmap"
            expanded={expandedSection === 'roadmap'}
            onToggle={() => setExpandedSection(expandedSection === 'roadmap' ? null : 'roadmap')}
          >
            <div className="space-y-3">
              <div className="bg-cobalt/10 p-3 rounded mb-3">
                <p className="text-sm"><strong>Target Level:</strong> {recommendation.learning_roadmap?.target_level}</p>
                <p className="text-sm"><strong>Timeline:</strong> {recommendation.learning_roadmap?.estimated_duration}</p>
                <p className="text-sm"><strong>Problems to Solve:</strong> {recommendation.learning_roadmap?.total_problems_to_solve}</p>
              </div>
              {recommendation.learning_roadmap?.phases?.map((phase: any, idx: number) => (
                <div key={idx} className="comic-panel p-4 border-2 border-teal">
                  <div className="flex items-start gap-3 mb-2">
                    <div className="w-8 h-8 rounded-full bg-teal text-white flex items-center justify-center font-bold text-sm">
                      {phase.phase}
                    </div>
                    <div>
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
            <ExpandableSection
              title="Areas for Improvement"
              expanded={expandedSection === 'weak'}
              onToggle={() => setExpandedSection(expandedSection === 'weak' ? null : 'weak')}
            >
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
          <ExpandableSection
            title="FAANG Interview Preparation"
            expanded={expandedSection === 'interview'}
            onToggle={() => setExpandedSection(expandedSection === 'interview' ? null : 'interview')}
          >
            <div className="space-y-3">
              <div className="bg-cobalt/10 p-3 rounded mb-3">
                <p className="text-sm"><strong>Readiness:</strong> {recommendation.faang_interview_prep?.current_readiness}</p>
                <p className="text-sm"><strong>Timeline to Ready:</strong> {recommendation.faang_interview_prep?.estimated_timeline}</p>
              </div>
              <div className="comic-panel p-4 border-2 border-cobalt">
                <h4 className="font-comic font-bold mb-2">Week-by-Week Plan</h4>
                {recommendation.faang_interview_prep?.week_by_week_plan?.map((week: any, idx: number) => (
                  <div key={idx} className="mb-2 pb-2 border-b border-cobalt/20 last:border-b-0">
                    <p className="text-sm font-bold">{week.week}: {week.focus}</p>
                    <p className="text-xs text-ink-light">{week.problems} problems • {week.difficulty}</p>
                  </div>
                ))}
              </div>
              <div className="comic-panel p-4 border-2 border-teal">
                <h4 className="font-comic font-bold mb-2">Must-Solve Problems</h4>
                <div className="flex flex-wrap gap-1">
                  {recommendation.faang_interview_prep?.must_solve_problems?.slice(0, 10).map((problem: string, idx: number) => (
                    <span key={idx} className="text-xs bg-teal/20 text-teal px-2 py-1 rounded">
                      {problem}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </ExpandableSection>

          {/* Next Actions */}
          <div className="comic-panel p-6 border-3 border-mustard">
            <h3 className="font-comic text-xl mb-3 flex items-center gap-2">
              🎯 Next Actions
            </h3>
            <ul className="space-y-2">
              {recommendation.next_actions?.map((action: string, idx: number) => (
                <li key={idx} className="text-sm flex items-start gap-2">
                  <span className="text-mustard font-bold">→</span>
                  <span>{action}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Generate Again Button */}
          <button
            onClick={handleGenerateRecommendation}
            disabled={loading}
            className="w-full btn-comic-sm disabled:opacity-50"
          >
            {loading ? 'Regenerating...' : 'Regenerate Recommendation'}
          </button>
        </div>
      )}
    </div>
  )
}

interface ExpandableSectionProps {
  title: string
  expanded: boolean
  onToggle: () => void
  children: React.ReactNode
}

function ExpandableSection({ title, expanded, onToggle, children }: ExpandableSectionProps) {
  return (
    <div className="comic-panel border-3 border-cobalt">
      <button
        onClick={onToggle}
        className="w-full p-4 flex items-center justify-between hover:bg-cobalt/5 transition-colors"
      >
        <h3 className="font-comic text-lg">{title}</h3>
        {expanded ? <ChevronUp size={24} /> : <ChevronDown size={24} />}
      </button>
      {expanded && <div className="p-4 border-t-2 border-cobalt/20">{children}</div>}
    </div>
  )
}
