import { useState, useEffect } from 'react'
import { Code, TrendingUp, Target, BookOpen, Calendar, Award, RefreshCw, AlertCircle, CheckCircle } from 'lucide-react'
import api from '@/services/api'

interface LeetCodeProfile {
  leetcode_username: string
  profile_url: string
  ranking?: number
  reputation?: number
  sync_status: string
  last_synced_at?: string
}

interface LeetCodeStats {
  total_solved: number
  easy_solved: number
  medium_solved: number
  hard_solved: number
  contest_rating?: number
  contest_ranking?: number
  contests_attended: number
}

interface TopicStat {
  topic_name: string
  solved_count: number
  easy_count: number
  medium_count: number
  hard_count: number
  assessment_status?: string
  assessment_reason?: string
}

interface Assessment {
  overall_summary: string
  coding_level: string
  placement_readiness: string
  strengths: Array<{ name: string; solved: number; reason: string }>
  weaknesses: Array<{ name: string; solved: number; reason: string }>
  recommendations: Array<{ type: string; priority: string; title: string; description: string }>
  consistency_score: number
  difficulty_balance_score: number
  topic_coverage_score: number
  created_at: string
}

export default function LeetCodeAnalysis() {
  const [loading, setLoading] = useState(true)
  const [syncing, setSyncing] = useState(false)
  const [analyzing, setAnalyzing] = useState(false)
  const [connecting, setConnecting] = useState(false)
  const [error, setError] = useState('')
  const [connectUsername, setConnectUsername] = useState('')
  const [activeTab, setActiveTab] = useState<'overview' | 'assessment' | 'roadmap'>('overview')
  
  const [profile, setProfile] = useState<LeetCodeProfile | null>(null)
  const [statistics, setStatistics] = useState<LeetCodeStats | null>(null)
  const [topics, setTopics] = useState<TopicStat[]>([])
  const [assessment, setAssessment] = useState<Assessment | null>(null)
  const [hasRoadmap, setHasRoadmap] = useState(false)
  const [roadmap, setRoadmap] = useState<any>(null)

  useEffect(() => {
    fetchCompleteData()
  }, [])

  const fetchCompleteData = async () => {
    try {
      setLoading(true)
      setError('')
      
      const response = await api.client.get('/leetcode/summary')
      
      if (response.data.connected) {
        setProfile(response.data.profile)
        setStatistics(response.data.statistics)
        setTopics(response.data.topics || [])
        setAssessment(response.data.assessment)
        setHasRoadmap(response.data.has_roadmap || false)
        
        // Fetch roadmap if exists
        if (response.data.has_roadmap) {
          try {
            const roadmapResponse = await api.client.get('/leetcode/roadmap')
            setRoadmap(roadmapResponse.data)
          } catch (err) {
            console.log('No roadmap found')
          }
        }
      }
    } catch (err: any) {
      console.error('Error fetching LeetCode data:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleConnect = async () => {
    try {
      setConnecting(true)
      setError('')
      
      await api.client.post('/leetcode/connect', {
        username: connectUsername
      })
      
      setTimeout(async () => {
        await fetchCompleteData()
        setConnecting(false)
      }, 2000)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to connect profile. Please check the username.')
      setConnecting(false)
    }
  }

  const handleSync = async () => {
    try {
      setSyncing(true)
      setError('')
      
      await api.client.post('/leetcode/sync')
      
      setTimeout(async () => {
        await fetchCompleteData()
        setSyncing(false)
      }, 3000)
    } catch (err: any) {
      setError('Failed to sync profile')
      setSyncing(false)
    }
  }

  const handleAnalyze = async () => {
    try {
      setAnalyzing(true)
      setError('')
      
      const response = await api.client.post('/leetcode/analyze')
      setAssessment(response.data)
      setActiveTab('assessment')
    } catch (err: any) {
      setError('Failed to analyze profile. Please sync first.')
    } finally {
      setAnalyzing(false)
    }
  }

  const handleGenerateRoadmap = async () => {
    try {
      setError('')
      
      const response = await api.client.post('/leetcode/roadmap/generate')
      setHasRoadmap(true)
      setRoadmap(response.data)
      setActiveTab('roadmap')
    } catch (err: any) {
      setError('Failed to generate roadmap. Please run analysis first.')
    }
  }

  const handleProblemToggle = async (problemId: string, completed: boolean) => {
    try {
      await api.client.patch('/leetcode/roadmap/progress', {
        problem_id: problemId,
        completed: completed
      })
      
      const roadmapResponse = await api.client.get('/leetcode/roadmap')
      setRoadmap(roadmapResponse.data)
    } catch (err: any) {
      console.error('Failed to update progress:', err)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin h-12 w-12 border-4 border-cobalt border-t-transparent rounded-full mx-auto mb-4"></div>
          <p className="font-comic text-lg text-cobalt">Loading LeetCode data...</p>
        </div>
      </div>
    )
  }

  if (!profile) {
    return (
      <div className="max-w-4xl mx-auto p-6">
        <div className="comic-panel p-8">
          <Code size={64} className="mx-auto mb-4 text-ink-light" />
          <h2 className="font-comic text-3xl mb-4 text-center">No LeetCode Profile Connected</h2>
          <p className="text-ink-light mb-6 text-center">
            Connect your LeetCode profile to get personalized coding insights and roadmap.
          </p>

          <div className="max-w-md mx-auto space-y-4">
            <div>
              <label className="block font-medium mb-2">LeetCode Username</label>
              <input
                type="text"
                value={connectUsername}
                onChange={(e) => setConnectUsername(e.target.value)}
                className="w-full px-4 py-3 border-2 border-ink rounded-lg font-comic"
                placeholder="e.g., tourist, Errichto"
              />
              <p className="text-sm text-ink-light mt-2">
                Enter your public LeetCode username (not email)
              </p>
            </div>

            {error && (
              <div className="p-4 bg-red-100 border-2 border-tomato rounded-lg">
                <p className="text-tomato font-medium">{error}</p>
              </div>
            )}

            <button
              onClick={handleConnect}
              disabled={connecting || !connectUsername}
              className="w-full btn-comic text-lg py-4"
            >
              {connecting ? 'Connecting...' : 'Connect Profile'}
            </button>

            <div className="p-4 bg-blue-50 border-l-4 border-cobalt rounded">
              <p className="text-sm font-medium mb-2">💡 Test with public profiles:</p>
              <ul className="text-sm space-y-1 text-ink-light">
                <li>• <button onClick={() => setConnectUsername('tourist')} className="text-cobalt hover:underline">tourist</button> - Top competitive programmer</li>
                <li>• <button onClick={() => setConnectUsername('Errichto')} className="text-cobalt hover:underline">Errichto</button> - Popular educator</li>
                <li>• <button onClick={() => setConnectUsername('neal_wu')} className="text-cobalt hover:underline">neal_wu</button> - Google engineer</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    )
  }

  const getDifficultyPercentage = (solved: number, total: number) => {
    if (!total) return 0
    return Math.round((solved / total) * 100)
  }

  const getReadinessColor = (readiness: string) => {
    switch (readiness) {
      case 'well_prepared': return 'bg-green-500'
      case 'ready': return 'bg-teal'
      case 'partially_ready': return 'bg-mustard'
      default: return 'bg-tomato'
    }
  }

  const getReadinessText = (readiness: string) => {
    switch (readiness) {
      case 'well_prepared': return 'Well Prepared'
      case 'ready': return 'Ready'
      case 'partially_ready': return 'Partially Ready'
      default: return 'Needs Preparation'
    }
  }

  return (
    <div className="max-w-7xl mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="comic-panel p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
              <Code size={40} className="text-cobalt" />
              LeetCode Profile Analyzer
            </h1>
            <p className="text-ink-light">
              Connected: <span className="font-bold">{profile.leetcode_username}</span>
            </p>
            {profile.last_synced_at && (
              <p className="text-sm text-ink-light">
                Last synced: {new Date(profile.last_synced_at).toLocaleString()}
              </p>
            )}
          </div>
          <button
            onClick={handleSync}
            disabled={syncing}
            className="btn-comic flex items-center gap-2"
          >
            <RefreshCw size={20} className={syncing ? 'animate-spin' : ''} />
            {syncing ? 'Syncing...' : 'Sync Profile'}
          </button>
        </div>
      </div>

      {error && (
        <div className="comic-panel p-4 bg-red-100 border-2 border-tomato flex gap-3">
          <AlertCircle className="text-tomato flex-shrink-0 mt-1" size={24} />
          <p className="text-tomato font-medium">{error}</p>
        </div>
      )}

      {/* Tab Navigation */}
      <div className="flex gap-2 border-b-4 border-ink overflow-x-auto">
        <button
          onClick={() => setActiveTab('overview')}
          className={`px-6 py-3 font-comic text-lg uppercase transition-all whitespace-nowrap ${
            activeTab === 'overview'
              ? 'bg-cobalt text-paper shadow-comic'
              : 'text-ink hover:bg-paper'
          }`}
        >
          📊 Overview
        </button>
        <button
          onClick={() => setActiveTab('assessment')}
          disabled={!assessment}
          className={`px-6 py-3 font-comic text-lg uppercase transition-all whitespace-nowrap ${
            activeTab === 'assessment'
              ? 'bg-cobalt text-paper shadow-comic'
              : assessment ? 'text-ink hover:bg-paper' : 'text-ink-light cursor-not-allowed'
          }`}
        >
          🎯 Assessment {assessment && '✓'}
        </button>
        <button
          onClick={() => setActiveTab('roadmap')}
          disabled={!hasRoadmap}
          className={`px-6 py-3 font-comic text-lg uppercase transition-all whitespace-nowrap ${
            activeTab === 'roadmap'
              ? 'bg-cobalt text-paper shadow-comic'
              : hasRoadmap ? 'text-ink hover:bg-paper' : 'text-ink-light cursor-not-allowed'
          }`}
        >
          🗺️ Roadmap {hasRoadmap && '✓'}
        </button>
      </div>

      {/* Overview Tab */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          {/* Statistics */}
          {statistics && (
            <>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                <div className="comic-panel p-6 bg-gradient-to-br from-green-50 to-green-100">
                  <p className="text-sm text-ink-light mb-1">Total Solved</p>
                  <p className="font-comic text-4xl text-green-600">{statistics.total_solved}</p>
                </div>
                
                <div className="comic-panel p-6 bg-gradient-to-br from-blue-50 to-blue-100">
                  <p className="text-sm text-ink-light mb-1">Easy</p>
                  <p className="font-comic text-4xl text-blue-600">{statistics.easy_solved}</p>
                </div>
                
                <div className="comic-panel p-6 bg-gradient-to-br from-yellow-50 to-yellow-100">
                  <p className="text-sm text-ink-light mb-1">Medium</p>
                  <p className="font-comic text-4xl text-yellow-600">{statistics.medium_solved}</p>
                </div>
                
                <div className="comic-panel p-6 bg-gradient-to-br from-red-50 to-red-100">
                  <p className="text-sm text-ink-light mb-1">Hard</p>
                  <p className="font-comic text-4xl text-red-600">{statistics.hard_solved}</p>
                </div>
              </div>

              {/* Difficulty Distribution */}
              <div className="comic-panel p-6">
                <h2 className="font-comic text-2xl mb-4 flex items-center gap-2">
                  <TrendingUp size={28} className="text-cobalt" />
                  Difficulty Distribution
                </h2>
                
                <div className="space-y-4">
                  <div>
                    <div className="flex justify-between mb-2">
                      <span className="font-medium text-green-600">Easy</span>
                      <span className="text-sm text-ink-light">{statistics.easy_solved} problems</span>
                    </div>
                    <div className="w-full h-4 bg-gray-200 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-green-500 transition-all duration-500"
                        style={{ width: `${getDifficultyPercentage(statistics.easy_solved, statistics.total_solved)}%` }}
                      />
                    </div>
                  </div>

                  <div>
                    <div className="flex justify-between mb-2">
                      <span className="font-medium text-yellow-600">Medium</span>
                      <span className="text-sm text-ink-light">{statistics.medium_solved} problems</span>
                    </div>
                    <div className="w-full h-4 bg-gray-200 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-yellow-500 transition-all duration-500"
                        style={{ width: `${getDifficultyPercentage(statistics.medium_solved, statistics.total_solved)}%` }}
                      />
                    </div>
                  </div>

                  <div>
                    <div className="flex justify-between mb-2">
                      <span className="font-medium text-red-600">Hard</span>
                      <span className="text-sm text-ink-light">{statistics.hard_solved} problems</span>
                    </div>
                    <div className="w-full h-4 bg-gray-200 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-red-500 transition-all duration-500"
                        style={{ width: `${getDifficultyPercentage(statistics.hard_solved, statistics.total_solved)}%` }}
                      />
                    </div>
                  </div>
                </div>
              </div>
            </>
          )}

          {/* Topic Performance */}
          {topics.length > 0 && (
            <div className="comic-panel p-6">
              <h2 className="font-comic text-2xl mb-4 flex items-center gap-2">
                <Target size={28} className="text-cobalt" />
                Topic-Wise Performance
              </h2>
              
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {topics.slice(0, 12).map((topic) => (
                  <div key={topic.topic_name} className="p-4 border-2 border-ink rounded-lg">
                    <div className="flex justify-between items-start mb-2">
                      <h3 className="font-comic text-lg">{topic.topic_name}</h3>
                      <span className={`px-2 py-1 rounded text-xs font-bold ${
                        topic.assessment_status === 'strong' ? 'bg-green-200 text-green-800' :
                        topic.assessment_status === 'moderate' ? 'bg-yellow-200 text-yellow-800' :
                        topic.assessment_status === 'weak' ? 'bg-red-200 text-red-800' :
                        'bg-gray-200 text-gray-800'
                      }`}>
                        {topic.assessment_status || 'N/A'}
                      </span>
                    </div>
                    
                    <p className="text-2xl font-comic text-cobalt mb-2">{topic.solved_count} solved</p>
                    
                    <div className="flex gap-2 text-sm">
                      <span className="text-green-600">E: {topic.easy_count}</span>
                      <span className="text-yellow-600">M: {topic.medium_count}</span>
                      <span className="text-red-600">H: {topic.hard_count}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Generate Assessment Button */}
          {!assessment && (
            <div className="comic-panel p-8 text-center">
              <Award size={64} className="mx-auto mb-4 text-ink-light" />
              <h3 className="font-comic text-2xl mb-4">Generate AI Assessment</h3>
              <p className="text-ink-light mb-6">
                Analyze your coding performance and get personalized insights
              </p>
              <button
                onClick={handleAnalyze}
                disabled={analyzing}
                className="btn-comic text-lg px-8 py-4"
              >
                {analyzing ? 'Analyzing...' : 'Analyze My Profile'}
              </button>
            </div>
          )}
        </div>
      )}

      {/* Assessment Tab */}
      {activeTab === 'assessment' && assessment && (
        <div className="space-y-6">
          {/* Overall Assessment */}
          <div className="comic-panel p-6">
            <h2 className="font-comic text-2xl mb-4 flex items-center gap-2">
              <Award size={28} className="text-cobalt" />
              AI-Powered Assessment
            </h2>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
              <div className="p-4 border-2 border-cobalt rounded-lg">
                <p className="text-sm text-ink-light mb-1">Coding Level</p>
                <p className="font-comic text-2xl text-cobalt capitalize">{assessment.coding_level}</p>
              </div>
              
              <div className="p-4 border-2 border-ink rounded-lg">
                <p className="text-sm text-ink-light mb-1">Placement Readiness</p>
                <p className={`font-comic text-xl px-3 py-1 rounded inline-block text-white ${getReadinessColor(assessment.placement_readiness)}`}>
                  {getReadinessText(assessment.placement_readiness)}
                </p>
              </div>
              
              <div className="p-4 border-2 border-ink rounded-lg">
                <p className="text-sm text-ink-light mb-1">Topic Coverage</p>
                <p className="font-comic text-2xl">{assessment.topic_coverage_score}%</p>
              </div>
            </div>

            <div className="p-4 bg-blue-50 rounded-lg border-l-4 border-cobalt">
              <p className="whitespace-pre-line text-ink">{assessment.overall_summary}</p>
            </div>
          </div>

          {/* Strengths */}
          {assessment.strengths.length > 0 && (
            <div className="comic-panel p-6">
              <h3 className="font-comic text-xl mb-4 text-green-600">💪 Your Strengths</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {assessment.strengths.map((strength, idx) => (
                  <div key={idx} className="p-4 border-2 border-green-500 rounded-lg bg-green-50">
                    <h4 className="font-comic text-lg mb-1">{strength.name}</h4>
                    <p className="text-sm text-ink-light">{strength.reason}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Weaknesses */}
          {assessment.weaknesses.length > 0 && (
            <div className="comic-panel p-6">
              <h3 className="font-comic text-xl mb-4 text-tomato">🎯 Areas to Improve</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {assessment.weaknesses.map((weakness, idx) => (
                  <div key={idx} className="p-4 border-2 border-tomato rounded-lg bg-red-50">
                    <h4 className="font-comic text-lg mb-1">{weakness.name}</h4>
                    <p className="text-sm text-ink-light">{weakness.reason}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Recommendations */}
          {assessment.recommendations.length > 0 && (
            <div className="comic-panel p-6">
              <h3 className="font-comic text-xl mb-4 text-cobalt">📝 Recommendations</h3>
              <div className="space-y-3">
                {assessment.recommendations.map((rec, idx) => (
                  <div
                    key={idx}
                    className={`p-4 border-l-4 rounded ${
                      rec.priority === 'high' ? 'border-tomato bg-red-50' :
                      rec.priority === 'medium' ? 'border-mustard bg-yellow-50' :
                      'border-teal bg-blue-50'
                    }`}
                  >
                    <div className="flex items-start gap-3">
                      <span className={`px-2 py-1 rounded text-xs font-bold ${
                        rec.priority === 'high' ? 'bg-red-200 text-red-800' :
                        rec.priority === 'medium' ? 'bg-yellow-200 text-yellow-800' :
                        'bg-blue-200 text-blue-800'
                      }`}>
                        {rec.priority.toUpperCase()}
                      </span>
                      <div className="flex-1">
                        <h4 className="font-comic text-lg mb-1">{rec.title}</h4>
                        <p className="text-sm text-ink-light">{rec.description}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Generate Roadmap Button */}
          {!hasRoadmap && (
            <div className="comic-panel p-6 text-center">
              <h3 className="font-comic text-2xl mb-4">🗺️ Ready for a Personalized Roadmap?</h3>
              <p className="text-ink-light mb-6">
                Get a week-by-week coding preparation plan based on your assessment
              </p>
              <button
                onClick={handleGenerateRoadmap}
                className="btn-comic text-lg px-8 py-4"
              >
                <BookOpen size={24} className="inline mr-2" />
                Generate Learning Roadmap
              </button>
            </div>
          )}
        </div>
      )}

      {/* Roadmap Tab */}
      {activeTab === 'roadmap' && roadmap && (
        <div className="space-y-6">
          <div className="comic-panel p-6">
            <h2 className="font-comic text-2xl mb-4">🗺️ Your Personalized Roadmap</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
              <div className="p-4 border-2 border-cobalt rounded-lg">
                <p className="text-sm text-ink-light mb-1">Total Problems</p>
                <p className="font-comic text-2xl text-cobalt">{roadmap.total_problems}</p>
              </div>
              <div className="p-4 border-2 border-green-500 rounded-lg">
                <p className="text-sm text-ink-light mb-1">Completed</p>
                <p className="font-comic text-2xl text-green-600">{roadmap.completed_problems}</p>
              </div>
              <div className="p-4 border-2 border-ink rounded-lg">
                <p className="text-sm text-ink-light mb-1">Progress</p>
                <p className="font-comic text-2xl">{Math.round((roadmap.completed_problems / roadmap.total_problems) * 100)}%</p>
              </div>
            </div>

            <div className="w-full h-4 bg-gray-200 rounded-full overflow-hidden mb-6">
              <div
                className="h-full bg-green-500 transition-all duration-500"
                style={{ width: `${(roadmap.completed_problems / roadmap.total_problems) * 100}%` }}
              />
            </div>
          </div>

          {/* Weekly Plans */}
          {roadmap.roadmap_data?.weeks?.map((week: any) => (
            <div key={week.week} className="comic-panel p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-comic text-xl">{week.title}</h3>
                <span className="text-sm px-3 py-1 bg-blue-100 rounded font-comic">
                  {week.problems.length} problems • {week.daily_target}/day
                </span>
              </div>

              <div className="space-y-3">
                {week.problems.map((problem: any) => {
                  const isCompleted = roadmap.progress_data?.[problem.id]?.completed || false
                  return (
                    <div
                      key={problem.id}
                      className={`flex items-start gap-3 p-4 rounded border-2 transition-all ${
                        isCompleted ? 'bg-green-50 border-green-500' : 'bg-paper border-ink'
                      }`}
                    >
                      <input
                        type="checkbox"
                        checked={isCompleted}
                        onChange={(e) => handleProblemToggle(problem.id, e.target.checked)}
                        className="mt-1 w-5 h-5"
                      />
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1 flex-wrap">
                          <a
                            href={problem.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="font-comic text-cobalt hover:underline"
                          >
                            {problem.id}. {problem.title}
                          </a>
                          <span className={`text-xs px-2 py-1 rounded font-bold ${
                            problem.difficulty === 'Easy' ? 'bg-green-200 text-green-800' :
                            problem.difficulty === 'Medium' ? 'bg-yellow-200 text-yellow-800' :
                            'bg-red-200 text-red-800'
                          }`}>
                            {problem.difficulty}
                          </span>
                          <span className="text-xs px-2 py-1 bg-blue-100 rounded">{problem.topic}</span>
                          {isCompleted && <CheckCircle size={16} className="text-green-600" />}
                        </div>
                        <p className="text-sm text-ink-light">{problem.reason}</p>
                      </div>
                    </div>
                  )
                })}
              </div>
            </div>
          ))}

          {/* Progress Message */}
          <div className="comic-panel p-6 bg-gradient-to-r from-green-50 to-blue-50">
            <h3 className="font-comic text-xl mb-2">💪 Keep Going!</h3>
            <p className="text-ink-light">
              You've completed {roadmap.completed_problems} out of {roadmap.total_problems} problems. 
              {roadmap.completed_problems === roadmap.total_problems ? 
                " 🎉 Congratulations! You've completed your roadmap!" :
                ` Keep pushing - you're ${Math.round((roadmap.completed_problems / roadmap.total_problems) * 100)}% there!`
              }
            </p>
          </div>
        </div>
      )}
    </div>
  )
}
