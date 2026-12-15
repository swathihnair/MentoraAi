import { useState, useEffect } from 'react'
import { Code, TrendingUp, Map, Plus, AlertCircle, Loader } from 'lucide-react'
import codingApi from '../services/codingApi'
import CodeforcesConnect from '../components/CodingWorkspace/CodeforcesConnect'
import TopicCard from '../components/CodingWorkspace/TopicCard'
import GitHubConnect from '../components/CodingWorkspace/GitHubConnect'
import AnalyticsCharts from '../components/CodingWorkspace/AnalyticsCharts'
import ActivityList from '../components/CodingWorkspace/ActivityList'
import AddActivityModal from '../components/CodingWorkspace/AddActivityModal'

type TabType = 'overview' | 'topics' | 'roadmap' | 'analytics' | 'activities' | 'github'

interface Overview {
  total_problems_solved: number
  easy_solved: number
  medium_solved: number
  hard_solved: number
  codeforces_rating?: number
  github_repositories?: number
}

interface Topic {
  id: string
  topic_name: string
  problems_solved: number
  proficiency_score: number
  proficiency_level: string
  last_practice_date?: string
}

interface RoadmapPhase {
  id: string
  phase_number: number
  title: string
  description?: string
  topics: string[]
  target_problems: number
  difficulty_range: string
  duration_days?: number
}

interface Roadmap {
  id: string
  title: string
  difficulty_level: string
  total_phases: number
  weak_topics: string[]
  phases: RoadmapPhase[]
}

interface Activity {
  id: string
  platform: string
  problem_name: string
  difficulty: 'easy' | 'medium' | 'hard'
  topic: string
  status: 'solved' | 'attempted' | 'to_revisit'
  time_taken_minutes?: number
  notes?: string
  created_at?: string
}

export default function CodingWorkspaceNew() {
  const [activeTab, setActiveTab] = useState<TabType>('overview')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [connected, setConnected] = useState(false)
  const [showActivityModal, setShowActivityModal] = useState(false)

  // Data states
  const [overview, setOverview] = useState<Overview | null>(null)
  const [topics, setTopics] = useState<Topic[]>([])
  const [roadmap, setRoadmap] = useState<Roadmap | null>(null)
  const [activities, setActivities] = useState<Activity[]>([])
  const [analyticsData, setAnalyticsData] = useState<any>(null)

  // Load overview data
  useEffect(() => {
    loadOverview()
  }, [connected])

  const loadOverview = async () => {
    try {
      setLoading(true)
      const data = await codingApi.getAnalyticsOverview()
      setOverview(data)
      setError('')
    } catch (err: any) {
      console.error('Error loading overview:', err)
    } finally {
      setLoading(false)
    }
  }

  const loadTopics = async () => {
    try {
      setLoading(true)
      const data = await codingApi.getAllTopics()
      setTopics(data)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load topics')
    } finally {
      setLoading(false)
    }
  }

  const loadRoadmap = async () => {
    try {
      setLoading(true)
      const roadmapData = await codingApi.getRoadmap()
      setRoadmap(roadmapData)
      
      // Note: roadmap progress is part of roadmap data structure
      await codingApi.getRoadmapProgress()
    } catch (err: any) {
      setError(err.response?.data?.detail || 'No active roadmap. Generate one first!')
    } finally {
      setLoading(false)
    }
  }

  const generateRoadmap = async () => {
    if (!overview || overview.total_problems_solved === 0) {
      setError('Connect Codeforces first to generate a roadmap!')
      return
    }

    try {
      setLoading(true)
      await codingApi.generateRoadmap()
      await loadRoadmap()
      setError('')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate roadmap')
    } finally {
      setLoading(false)
    }
  }

  // Handle tab changes with loading
  const handleTabChange = (tab: TabType) => {
    setActiveTab(tab)
    if (tab === 'topics' && topics.length === 0) {
      loadTopics()
    } else if (tab === 'roadmap' && !roadmap) {
      loadRoadmap()
    } else if (tab === 'analytics' && !analyticsData) {
      loadAnalytics()
    } else if (tab === 'activities' && activities.length === 0) {
      loadActivities()
    }
  }

  const loadAnalytics = async () => {
    try {
      setLoading(true)
      const [overview, problemsByTopic, activityChart] = await Promise.all([
        codingApi.getAnalyticsOverview(),
        codingApi.getProblemsByTopic(),
        codingApi.getActivityChart(30),
      ])
      setAnalyticsData({ overview, problemsByTopic, activityChart })
      setError('')
    } catch (err: any) {
      console.error('Error loading analytics:', err)
      setError(err.response?.data?.detail || 'Failed to load analytics')
    } finally {
      setLoading(false)
    }
  }

  const loadActivities = async () => {
    try {
      setLoading(true)
      const data = await codingApi.getActivities()
      setActivities(data)
    } catch (err: any) {
      console.error('Error loading activities:', err)
      setError(err.response?.data?.detail || 'Failed to load activities')
    } finally {
      setLoading(false)
    }
  }

  const handleAddActivity = async (formData: any) => {
    try {
      setLoading(true)
      await codingApi.addActivity(formData)
      await loadActivities()
      setShowActivityModal(false)
      setError('')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to add activity')
    } finally {
      setLoading(false)
    }
  }

  const handleDeleteActivity = async (activityId: string) => {
    if (!confirm('Are you sure you want to delete this activity?')) {
      return
    }

    try {
      setLoading(true)
      await codingApi.deleteActivity(activityId)
      await loadActivities()
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to delete activity')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="comic-panel p-6 bg-gradient-to-r from-cobalt/20 to-teal/20 border-3 border-cobalt">
        <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
          <Code size={40} className="text-cobalt" />
          Coding Workspace
        </h1>
        <p className="text-ink font-sans text-sm">
          Connect your platforms, master topics, and follow your personalized learning roadmap
        </p>
      </div>

      {/* Error Alert */}
      {error && (
        <div className="comic-panel p-4 bg-tomato/10 border-3 border-tomato flex items-center gap-3">
          <AlertCircle size={24} className="text-tomato" />
          <p className="font-comic font-bold text-tomato">{error}</p>
        </div>
      )}

      {/* Connections Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <CodeforcesConnect onConnected={() => {
          setConnected(!connected)
          loadOverview()
        }} />

        <GitHubConnect onConnected={() => {
          loadAnalytics()
        }} />
      </div>

      {/* Tab Navigation */}
      <div className="flex gap-2 border-b-4 border-ink overflow-x-auto pb-2">
        {(['overview', 'topics', 'roadmap', 'analytics', 'activities', 'github'] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => handleTabChange(tab)}
            className={`px-6 py-3 font-comic text-lg uppercase whitespace-nowrap transition-all border-b-4 ${
              activeTab === tab
                ? 'bg-cobalt text-paper border-cobalt shadow-comic'
                : 'text-ink border-transparent hover:border-cobalt'
            }`}
          >
            {tab === 'overview' && '📊 Overview'}
            {tab === 'topics' && '🎯 Topics'}
            {tab === 'roadmap' && '🗺️ Roadmap'}
            {tab === 'analytics' && '📈 Analytics'}
            {tab === 'activities' && '📝 Activities'}
            {tab === 'github' && '🐙 GitHub'}
          </button>
        ))}
      </div>

      {/* Content Area */}
      <div className="min-h-96">
        {loading ? (
          <div className="comic-panel p-12 text-center border-3 border-cobalt">
            <Loader size={48} className="mx-auto mb-4 animate-spin text-cobalt" />
            <p className="font-comic text-xl">Loading...</p>
          </div>
        ) : activeTab === 'overview' && overview ? (
          <div className="space-y-6">
            {/* Quick Stats */}
            <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
              <StatCard label="Total" value={overview.total_problems_solved} color="cobalt" />
              <StatCard label="Easy" value={overview.easy_solved} color="teal" />
              <StatCard label="Medium" value={overview.medium_solved} color="mustard" />
              <StatCard label="Hard" value={overview.hard_solved} color="tomato" />
              <StatCard 
                label="Rating" 
                value={overview.codeforces_rating || 0} 
                color="cobalt"
              />
            </div>

            {/* Overview Content */}
            <div className="comic-panel p-6 border-3 border-cobalt">
              <h3 className="font-comic text-2xl mb-4 flex items-center gap-2">
                <TrendingUp size={28} className="text-cobalt" />
                Your Progress
              </h3>
              {overview.total_problems_solved > 0 ? (
                <div className="space-y-4">
                  <p className="font-sans text-ink">
                    You've solved <strong className="text-cobalt text-lg">{overview.total_problems_solved}</strong> problems!
                  </p>
                  <div className="flex gap-2 text-sm font-bold">
                    <span className="px-3 py-1 bg-teal text-white rounded-full">
                      {overview.easy_solved} Easy
                    </span>
                    <span className="px-3 py-1 bg-mustard text-ink rounded-full">
                      {overview.medium_solved} Medium
                    </span>
                    <span className="px-3 py-1 bg-tomato text-white rounded-full">
                      {overview.hard_solved} Hard
                    </span>
                  </div>
                </div>
              ) : (
                <p className="text-ink-light font-sans">
                  Connect your Codeforces account to see your progress!
                </p>
              )}
            </div>
          </div>
        ) : activeTab === 'topics' ? (
          <div className="space-y-4">
            <button
              onClick={loadTopics}
              className="btn-comic-sm"
            >
              Refresh Topics
            </button>
            {topics.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {topics.map((topic) => (
                  <TopicCard
                    key={topic.id}
                    topic_name={topic.topic_name}
                    problems_solved={topic.problems_solved}
                    proficiency_score={topic.proficiency_score}
                    proficiency_level={topic.proficiency_level as any}
                  />
                ))}
              </div>
            ) : (
              <div className="comic-panel p-8 text-center border-2 border-dashed border-cobalt">
                <AlertCircle size={48} className="mx-auto mb-4 text-cobalt" />
                <p className="font-comic text-lg mb-2">No topics data yet</p>
                <p className="text-ink-light">Connect Codeforces and sync to see your topic proficiency</p>
              </div>
            )}
          </div>
        ) : activeTab === 'roadmap' ? (
          <div className="space-y-4">
            <button
              onClick={roadmap ? loadRoadmap : generateRoadmap}
              className="btn-comic flex items-center gap-2"
            >
              {roadmap ? (
                <>
                  <Loader size={20} />
                  Refresh Roadmap
                </>
              ) : (
                <>
                  <Plus size={20} />
                  Generate Roadmap
                </>
              )}
            </button>

            {roadmap ? (
              <div className="space-y-4">
                <div className="comic-panel p-6 border-3 border-cobalt">
                  <h3 className="font-comic text-2xl mb-2">{roadmap.title}</h3>
                  <p className="text-ink-light font-sans text-sm mb-4">
                    {roadmap.total_phases} phases • {roadmap.difficulty_level} level
                  </p>

                  {roadmap.weak_topics.length > 0 && (
                    <div className="mb-4">
                      <p className="font-comic font-bold mb-2">Focus Areas:</p>
                      <div className="flex flex-wrap gap-2">
                        {roadmap.weak_topics.map((topic) => (
                          <span
                            key={topic}
                            className="px-3 py-1 bg-tomato/20 border-2 border-tomato text-tomato font-bold text-sm rounded"
                          >
                            {topic}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>

                {/* Roadmap Phases */}
                <div className="space-y-3">
                  {roadmap.phases.map((phase) => (
                    <div
                      key={phase.id}
                      className="comic-panel p-5 border-3 border-cobalt hover:shadow-comic-lg transition-shadow"
                    >
                      <div className="flex items-start gap-4">
                        <div className="flex-shrink-0 w-12 h-12 rounded-full bg-cobalt text-paper flex items-center justify-center font-comic font-bold text-xl">
                          {phase.phase_number}
                        </div>
                        <div className="flex-1">
                          <h4 className="font-comic text-lg font-bold mb-1">{phase.title}</h4>
                          {phase.description && (
                            <p className="text-sm text-ink-light mb-2">{phase.description}</p>
                          )}
                          <div className="flex flex-wrap gap-2 mb-3">
                            {phase.topics.map((topic) => (
                              <span
                                key={topic}
                                className="px-2 py-1 text-xs font-bold bg-cobalt text-paper rounded"
                              >
                                {topic}
                              </span>
                            ))}
                          </div>
                          <div className="flex justify-between text-sm font-bold">
                            <span>📝 {phase.target_problems} problems</span>
                            <span className="text-mustard">{phase.difficulty_range}</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div className="comic-panel p-8 text-center border-2 border-dashed border-cobalt">
                <Map size={48} className="mx-auto mb-4 text-cobalt" />
                <p className="font-comic text-lg mb-2">No roadmap yet</p>
                <p className="text-ink-light mb-4">Generate a personalized roadmap based on your coding profile</p>
                <button onClick={generateRoadmap} className="btn-comic">
                  Generate Roadmap
                </button>
              </div>
            )}
          </div>
        ) : activeTab === 'analytics' ? (
          <AnalyticsCharts
            overview={analyticsData?.overview}
            problemsByTopic={analyticsData?.problemsByTopic}
            activityChart={analyticsData?.activityChart}
          />
        ) : activeTab === 'activities' ? (
          <>
            <ActivityList
              activities={activities}
              onAdd={() => setShowActivityModal(true)}
              onDelete={handleDeleteActivity}
              loading={loading}
            />
            {showActivityModal && (
              <AddActivityModal
                onClose={() => setShowActivityModal(false)}
                onSubmit={handleAddActivity}
                loading={loading}
              />
            )}
          </>
        ) : activeTab === 'github' ? (
          <div className="space-y-4">
            <GitHubConnect onConnected={() => {
              loadAnalytics()
            }} />
          </div>
        ) : null}
      </div>
    </div>
  )
}

// Reusable StatCard component
function StatCard({ label, value, color }: { label: string; value: number; color: string }) {
  const bgColor = `bg-${color}/10`
  const borderColor = `border-${color}`
  const textColor = `text-${color}`

  return (
    <div className={`comic-panel p-4 text-center border-2 ${borderColor} ${bgColor}`}>
      <p className={`font-comic text-3xl font-bold ${textColor}`}>{value}</p>
      <p className="text-xs text-ink-light font-bold">{label}</p>
    </div>
  )
}
