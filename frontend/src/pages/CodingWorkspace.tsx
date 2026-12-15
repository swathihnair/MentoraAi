import { useState, useEffect } from 'react'
import { Code, TrendingUp, Map, Plus, AlertCircle, Loader, BarChart3 } from 'lucide-react'
import codingApi from '../services/codingApi'
import OverviewTab from '../components/CodingWorkspace/OverviewTab'
import AnalysisTab from '../components/CodingWorkspace/AnalysisTab'
import TopicCard from '../components/CodingWorkspace/TopicCard'
import GitHubConnect from '../components/CodingWorkspace/GitHubConnect'
import LeetCodeConnect from '../components/CodingWorkspace/LeetCodeConnect'
import AnalyticsCharts from '../components/CodingWorkspace/AnalyticsCharts'
import ActivityList from '../components/CodingWorkspace/ActivityList'
import AddActivityModal from '../components/CodingWorkspace/AddActivityModal'
import RoadmapProblemsList from '../components/CodingWorkspace/RoadmapProblemsList'

type TabType = 'overview' | 'analysis' | 'topics' | 'roadmap' | 'analytics' | 'activities' | 'github'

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

export default function CodingWorkspace() {
  const [activeTab, setActiveTab] = useState<TabType>('overview')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [connected, setConnected] = useState(false)
  const [leetcodeUsername, setLeetcodeUsername] = useState<string | null>(null)
  const [showActivityModal, setShowActivityModal] = useState(false)
  const [dreamRole, setDreamRole] = useState<string>('Software Engineer') // Default dream role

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
      setError('')
      console.log('Loading roadmap...')
      const roadmapData = await codingApi.getRoadmap()
      console.log('Roadmap data received:', roadmapData)
      setRoadmap(roadmapData)
      
      // Note: roadmap progress is part of roadmap data structure
      const progressData = await codingApi.getRoadmapProgress()
      console.log('Roadmap progress:', progressData)
    } catch (err: any) {
      console.error('Error loading roadmap:', err)
      const errorMsg = err.response?.data?.detail || 'No active roadmap. Generate one first!'
      setError(errorMsg)
      setRoadmap(null)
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
          Connect LeetCode, master topics, and follow your personalized learning roadmap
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
        <LeetCodeConnect onConnected={(username?: string) => {
          setConnected(true)
          if (username) {
            setLeetcodeUsername(username)
          }
          loadOverview()
        }} />

        <GitHubConnect onConnected={() => {
          loadAnalytics()
        }} />
      </div>

      {/* Tab Navigation */}
      <div className="flex gap-2 border-b-4 border-ink overflow-x-auto pb-2">
        {(['overview', 'analysis', 'topics', 'roadmap', 'analytics', 'activities', 'github'] as const).map((tab) => (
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
            {tab === 'analysis' && '🎯 Analysis'}
            {tab === 'topics' && '📌 Topics'}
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
        ) : activeTab === 'overview' ? (
          <OverviewTab dreamRole={dreamRole} />
        ) : activeTab === 'analysis' ? (
          <AnalysisTab connected={connected} leetcodeUsername={leetcodeUsername || undefined} />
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
                <p className="text-ink-light">Connect LeetCode and sync to see your topic proficiency</p>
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
                    <RoadmapProblemsList
                      key={phase.id}
                      phase_number={phase.phase_number}
                      title={phase.title}
                      topics={phase.topics}
                      target_problems={phase.target_problems}
                      difficulty_range={phase.difficulty_range}
                    />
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
