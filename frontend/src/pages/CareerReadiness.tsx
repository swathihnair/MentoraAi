import { useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import api from '@/services/api'
import {
  Briefcase, Github, Code2, TrendingUp, Target, AlertCircle,
  CheckCircle2, Clock, ArrowRight, RefreshCw, ChevronRight,
  BookOpen, Zap, Calendar
} from 'lucide-react'

interface ReadinessData {
  overall_score: number
  leetcode_score: number
  github_score: number
  readiness_level: string
  dream_role: string
  role_display_name: string
  last_analyzed_at: string | null
}

interface GitHubAnalysis {
  github_username: string
  profile_url: string
  public_repos: number
  original_repos: number
  total_stars: number
  language_distribution: { [key: string]: number }
  primary_language: string | null
  total_languages: number
  documentation_score: number
  is_active: boolean
}

interface RoadmapData {
  target_role: string
  current_score: number
  target_score: number
  skill_gaps: any[]
  strengths: any[]
  missing_languages: string[]
  weak_languages: any[]
  weak_dsa_topics: any[]
  missing_dsa_topics: string[]
  github_recommendations: any[]
  immediate_actions: any[]
  short_term_actions: any[]
  long_term_actions: any[]
  overall_summary: string
  estimated_weeks: number
  weekly_hours_required: number
}

interface Role {
  value: string
  label: string
  description: string
}

export default function CareerReadiness() {
  const { user, loading: authLoading } = useAuth()
  const [loading, setLoading] = useState(true)
  const [analyzing, setAnalyzing] = useState(false)
  const [connectingGithub, setConnectingGithub] = useState(false)
  
  const [hasProfile, setHasProfile] = useState(false)
  const [hasGithub, setHasGithub] = useState(false)
  const [hasRoadmap, setHasRoadmap] = useState(false)
  
  const [readiness, setReadiness] = useState<ReadinessData | null>(null)
  const [githubAnalysis, setGithubAnalysis] = useState<GitHubAnalysis | null>(null)
  const [roadmap, setRoadmap] = useState<RoadmapData | null>(null)
  
  const [githubUsername, setGithubUsername] = useState('')
  const [selectedRole, setSelectedRole] = useState('software-engineer')
  const [availableRoles, setAvailableRoles] = useState<Role[]>([])
  
  const [activeTab, setActiveTab] = useState<'overview' | 'leetcode' | 'github' | 'roadmap'>('overview')

  useEffect(() => {
    // Wait for auth to complete before fetching data
    if (!authLoading && user) {
      console.log('CareerReadiness: User authenticated, fetching data...')
      console.log('CareerReadiness: Token in localStorage:', localStorage.getItem('token') ? 'EXISTS' : 'MISSING')
      fetchSummary()
      fetchRoles()
    } else {
      console.log('CareerReadiness: Waiting for auth...', { authLoading, user })
    }
  }, [authLoading, user])

  const fetchRoles = async () => {
    try {
      const response = await api.client.get('/career/roles')
      setAvailableRoles(response.data.roles || [])
    } catch (error) {
      console.error('Error fetching roles:', error)
    }
  }

  const fetchSummary = async () => {
    setLoading(true)
    try {
      const response = await api.client.get('/career/summary')
      
      setHasProfile(response.data.has_profile)
      setHasGithub(response.data.has_github)
      setHasRoadmap(response.data.has_roadmap)
      
      if (response.data.readiness) {
        setReadiness(response.data.readiness)
        setSelectedRole(response.data.readiness.dream_role)
      }
      
      if (response.data.github) {
        setGithubAnalysis(response.data.github)
      }
      
      // Fetch roadmap if available
      if (response.data.has_roadmap) {
        fetchRoadmap()
      }
    } catch (error) {
      console.error('Error fetching summary:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchRoadmap = async () => {
    try {
      const response = await api.client.get('/career/roadmap')
      setRoadmap(response.data)
    } catch (error) {
      console.error('Error fetching roadmap:', error)
    }
  }

  const handleConnectGithub = async (e: React.FormEvent) => {
    e.preventDefault()
    setConnectingGithub(true)
    
    try {
      const response = await api.client.post('/career/github/connect', {
        github_username: githubUsername
      })
      
      setGithubAnalysis(response.data.analysis)
      setHasGithub(true)
      setGithubUsername('')
    } catch (error: any) {
      console.error('Error connecting GitHub:', error)
      alert(error.response?.data?.detail || 'Failed to connect GitHub profile')
    } finally {
      setConnectingGithub(false)
    }
  }

  const handleAnalyze = async () => {
    setAnalyzing(true)
    
    try {
      const response = await api.client.post('/career/analyze')
      
      setReadiness(response.data.readiness)
      setHasProfile(true)
      setHasRoadmap(response.data.roadmap_generated)
      
      // Fetch full roadmap
      if (response.data.roadmap_generated) {
        await fetchRoadmap()
      }
      
      alert('Career readiness analysis completed!')
    } catch (error: any) {
      console.error('Error analyzing:', error)
      alert(error.response?.data?.detail || 'Analysis failed')
    } finally {
      setAnalyzing(false)
    }
  }

  const handleUpdateRole = async (role: string) => {
    try {
      await api.client.put('/career/role', { dream_role: role })
      setSelectedRole(role)
      // Trigger re-analysis if profile exists
      if (hasProfile) {
        await handleAnalyze()
      }
    } catch (error) {
      console.error('Error updating role:', error)
    }
  }

  const getReadinessColor = (score: number) => {
    if (score >= 80) return 'text-green-600'
    if (score >= 60) return 'text-blue-600'
    if (score >= 40) return 'text-yellow-600'
    return 'text-red-600'
  }

  const getReadinessLabel = (level: string) => {
    const labels: { [key: string]: string } = {
      'well_prepared': 'Well Prepared',
      'ready': 'Ready',
      'partially_ready': 'Partially Ready',
      'not_ready': 'Not Ready'
    }
    return labels[level] || level
  }

  if (authLoading || loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <RefreshCw className="w-8 h-8 animate-spin mx-auto mb-2" />
          <p>Loading career readiness data...</p>
        </div>
      </div>
    )
  }

  if (!user) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="comic-panel p-8 text-center">
          <AlertCircle className="w-16 h-16 mx-auto mb-4 text-tomato" />
          <h2 className="font-comic text-2xl mb-2">Authentication Required</h2>
          <p className="text-ink-light mb-4">Please sign in to access Career Readiness</p>
          <a href="/signin" className="btn-primary">
            Sign In
          </a>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="comic-panel p-6 bg-gradient-to-r from-cobalt/10 to-tomato/10">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
              <Briefcase className="w-10 h-10" />
              Career Readiness
            </h1>
            <p className="text-ink-light">
              Analyze your LeetCode & GitHub profiles for job readiness
            </p>
          </div>
          
          {hasProfile && (
            <button
              onClick={handleAnalyze}
              disabled={analyzing}
              className="btn-primary flex items-center gap-2"
            >
              <RefreshCw className={analyzing ? 'animate-spin' : ''} size={20} />
              {analyzing ? 'Analyzing...' : 'Re-Analyze'}
            </button>
          )}
        </div>
      </div>

      {/* Role Selection */}
      <div className="comic-panel p-6">
        <label className="block text-sm font-medium mb-2">Dream Role</label>
        <select
          value={selectedRole}
          onChange={(e) => handleUpdateRole(e.target.value)}
          className="input-field"
        >
          {availableRoles.map((role) => (
            <option key={role.value} value={role.value}>
              {role.label} - {role.description}
            </option>
          ))}
        </select>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 border-b-2 border-ink">
        <button
          onClick={() => setActiveTab('overview')}
          className={`px-4 py-2 font-medium ${activeTab === 'overview' ? 'border-b-4 border-cobalt text-cobalt' : 'text-ink-light'}`}
        >
          Overview
        </button>
        <button
          onClick={() => setActiveTab('leetcode')}
          className={`px-4 py-2 font-medium ${activeTab === 'leetcode' ? 'border-b-4 border-teal text-teal' : 'text-ink-light'}`}
        >
          LeetCode Analysis
        </button>
        <button
          onClick={() => setActiveTab('github')}
          className={`px-4 py-2 font-medium ${activeTab === 'github' ? 'border-b-4 border-mustard text-mustard' : 'text-ink-light'}`}
        >
          GitHub Analysis
        </button>
        <button
          onClick={() => setActiveTab('roadmap')}
          className={`px-4 py-2 font-medium ${activeTab === 'roadmap' ? 'border-b-4 border-tomato text-tomato' : 'text-ink-light'}`}
          disabled={!hasRoadmap}
        >
          Improvement Roadmap {hasRoadmap && '✓'}
        </button>
      </div>

      {/* Overview Tab */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          {!hasProfile ? (
            <div className="comic-panel p-8 text-center">
              <Target className="w-16 h-16 mx-auto mb-4 text-ink-light" />
              <h2 className="font-comic text-2xl mb-2">Get Started</h2>
              <p className="text-ink-light mb-6">
                Connect your GitHub profile and analyze your readiness
              </p>
              
              {!hasGithub && (
                <form onSubmit={handleConnectGithub} className="max-w-md mx-auto mb-6">
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={githubUsername}
                      onChange={(e) => setGithubUsername(e.target.value)}
                      placeholder="GitHub username"
                      className="input-field flex-1"
                      required
                    />
                    <button
                      type="submit"
                      disabled={connectingGithub}
                      className="btn-primary"
                    >
                      {connectingGithub ? 'Connecting...' : 'Connect'}
                    </button>
                  </div>
                </form>
              )}
              
              <button
                onClick={handleAnalyze}
                disabled={analyzing || !hasGithub}
                className="btn-primary btn-lg"
              >
                {analyzing ? 'Analyzing...' : 'Analyze Career Readiness'}
              </button>
            </div>
          ) : (
            <>
              {/* Readiness Score */}
              <div className="grid md:grid-cols-3 gap-6">
                <div className="comic-panel p-6 text-center">
                  <div className="relative inline-block">
                    <svg className="w-32 h-32">
                      <circle
                        cx="64"
                        cy="64"
                        r="56"
                        stroke="#e5e7eb"
                        strokeWidth="8"
                        fill="none"
                      />
                      <circle
                        cx="64"
                        cy="64"
                        r="56"
                        stroke="#2563eb"
                        strokeWidth="8"
                        fill="none"
                        strokeDasharray={`${2 * Math.PI * 56}`}
                        strokeDashoffset={`${2 * Math.PI * 56 * (1 - (readiness?.overall_score || 0) / 100)}`}
                        strokeLinecap="round"
                        transform="rotate(-90 64 64)"
                      />
                    </svg>
                    <div className="absolute inset-0 flex items-center justify-center">
                      <span className={`text-3xl font-bold ${getReadinessColor(readiness?.overall_score || 0)}`}>
                        {Math.round(readiness?.overall_score || 0)}%
                      </span>
                    </div>
                  </div>
                  <h3 className="font-comic text-xl mt-4">Overall Readiness</h3>
                  <p className="text-ink-light">
                    {getReadinessLabel(readiness?.readiness_level || 'not_ready')}
                  </p>
                  <p className="text-sm text-ink-light mt-2">
                    for {readiness?.role_display_name || 'Software Engineer'}
                  </p>
                </div>

                <div className="comic-panel p-6">
                  <div className="flex items-center gap-3 mb-4">
                    <Code2 className="w-8 h-8 text-teal" />
                    <div>
                      <h3 className="font-bold">LeetCode Score</h3>
                      <p className="text-2xl font-bold text-teal">{Math.round(readiness?.leetcode_score || 0)}%</p>
                    </div>
                  </div>
                  <p className="text-sm text-ink-light">
                    Based on problems solved and topic coverage
                  </p>
                </div>

                <div className="comic-panel p-6">
                  <div className="flex items-center gap-3 mb-4">
                    <Github className="w-8 h-8 text-mustard" />
                    <div>
                      <h3 className="font-bold">GitHub Score</h3>
                      <p className="text-2xl font-bold text-mustard">{Math.round(readiness?.github_score || 0)}%</p>
                    </div>
                  </div>
                  <p className="text-sm text-ink-light">
                    Based on projects and language proficiency
                  </p>
                </div>
              </div>

              {/* Quick Actions */}
              <div className="comic-panel p-6">
                <h2 className="font-comic text-2xl mb-4">Quick Actions</h2>
                <div className="grid md:grid-cols-3 gap-4">
                  <button
                    onClick={() => setActiveTab('leetcode')}
                    className="p-4 border-2 border-ink rounded-lg hover:bg-teal/10 transition-colors text-left"
                  >
                    <Code2 className="w-6 h-6 mb-2 text-teal" />
                    <h3 className="font-bold mb-1">View LeetCode Details</h3>
                    <p className="text-sm text-ink-light">Check topic-wise performance</p>
                  </button>

                  <button
                    onClick={() => setActiveTab('github')}
                    className="p-4 border-2 border-ink rounded-lg hover:bg-mustard/10 transition-colors text-left"
                  >
                    <Github className="w-6 h-6 mb-2 text-mustard" />
                    <h3 className="font-bold mb-1">View GitHub Analysis</h3>
                    <p className="text-sm text-ink-light">See language distribution</p>
                  </button>

                  <button
                    onClick={() => setActiveTab('roadmap')}
                    disabled={!hasRoadmap}
                    className="p-4 border-2 border-ink rounded-lg hover:bg-tomato/10 transition-colors text-left disabled:opacity-50"
                  >
                    <Target className="w-6 h-6 mb-2 text-tomato" />
                    <h3 className="font-bold mb-1">Improvement Roadmap</h3>
                    <p className="text-sm text-ink-light">Get personalized guidance</p>
                  </button>
                </div>
              </div>
            </>
          )}
        </div>
      )}

      {/* LeetCode Tab */}
      {activeTab === 'leetcode' && readiness && (
        <div className="comic-panel p-6">
          <h2 className="font-comic text-2xl mb-4">LeetCode Analysis</h2>
          <div className="text-center py-8">
            <Code2 className="w-16 h-16 mx-auto mb-4 text-teal" />
            <p className="text-xl font-bold mb-2">LeetCode Readiness: {Math.round(readiness.leetcode_score)}%</p>
            <p className="text-ink-light mb-6">
              Your LeetCode analysis is integrated with your existing LeetCode profile
            </p>
            <a
              href="/leetcode-analysis"
              className="btn-primary inline-flex items-center gap-2"
            >
              View Full LeetCode Analysis
              <ArrowRight size={20} />
            </a>
          </div>
        </div>
      )}

      {/* GitHub Tab */}
      {activeTab === 'github' && (
        <div className="space-y-6">
          {!hasGithub ? (
            <div className="comic-panel p-8 text-center">
              <Github className="w-16 h-16 mx-auto mb-4 text-ink-light" />
              <h2 className="font-comic text-2xl mb-4">Connect GitHub Profile</h2>
              
              <form onSubmit={handleConnectGithub} className="max-w-md mx-auto">
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={githubUsername}
                    onChange={(e) => setGithubUsername(e.target.value)}
                    placeholder="GitHub username or profile URL"
                    className="input-field flex-1"
                    required
                  />
                  <button
                    type="submit"
                    disabled={connectingGithub}
                    className="btn-primary"
                  >
                    {connectingGithub ? 'Connecting...' : 'Connect'}
                  </button>
                </div>
                <p className="text-sm text-ink-light mt-2">
                  Example: octocat or github.com/octocat
                </p>
              </form>
            </div>
          ) : githubAnalysis && (
            <div className="space-y-6">
              {/* GitHub Profile Summary */}
              <div className="comic-panel p-6">
                <div className="flex items-center justify-between mb-4">
                  <h2 className="font-comic text-2xl">GitHub Profile</h2>
                  <a
                    href={githubAnalysis.profile_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="btn-secondary text-sm"
                  >
                    View on GitHub
                  </a>
                </div>

                <div className="grid md:grid-cols-4 gap-4">
                  <div className="text-center p-4 bg-paper border-2 border-ink rounded">
                    <p className="text-2xl font-bold">{githubAnalysis.public_repos}</p>
                    <p className="text-sm text-ink-light">Total Repositories</p>
                  </div>
                  <div className="text-center p-4 bg-paper border-2 border-ink rounded">
                    <p className="text-2xl font-bold">{githubAnalysis.original_repos}</p>
                    <p className="text-sm text-ink-light">Original Projects</p>
                  </div>
                  <div className="text-center p-4 bg-paper border-2 border-ink rounded">
                    <p className="text-2xl font-bold">{githubAnalysis.total_stars}</p>
                    <p className="text-sm text-ink-light">Total Stars</p>
                  </div>
                  <div className="text-center p-4 bg-paper border-2 border-ink rounded">
                    <p className="text-2xl font-bold">{Math.round(githubAnalysis.documentation_score)}%</p>
                    <p className="text-sm text-ink-light">Documentation</p>
                  </div>
                </div>
              </div>

              {/* Language Distribution */}
              <div className="comic-panel p-6">
                <h3 className="font-comic text-xl mb-4">Language Distribution</h3>
                {githubAnalysis.primary_language && (
                  <p className="text-sm text-ink-light mb-4">
                    Primary Language: <span className="font-bold">{githubAnalysis.primary_language}</span>
                  </p>
                )}
                <div className="space-y-3">
                  {Object.entries(githubAnalysis.language_distribution)
                    .sort(([, a], [, b]) => b - a)
                    .slice(0, 5)
                    .map(([lang, percentage]) => (
                      <div key={lang}>
                        <div className="flex justify-between text-sm mb-1">
                          <span className="font-medium">{lang}</span>
                          <span>{percentage.toFixed(1)}%</span>
                        </div>
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div
                            className="bg-mustard h-2 rounded-full"
                            style={{ width: `${percentage}%` }}
                          />
                        </div>
                      </div>
                    ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Roadmap Tab */}
      {activeTab === 'roadmap' && roadmap && (
        <div className="space-y-6">
          {/* Roadmap Header */}
          <div className="comic-panel p-6 bg-gradient-to-r from-tomato/10 to-mustard/10">
            <h2 className="font-comic text-2xl mb-2">Your Improvement Roadmap</h2>
            <div className="flex items-center gap-6 text-sm">
              <div className="flex items-center gap-2">
                <Target className="w-4 h-4" />
                <span>Target: {roadmap.target_score}% readiness</span>
              </div>
              <div className="flex items-center gap-2">
                <Calendar className="w-4 h-4" />
                <span>Est. {roadmap.estimated_weeks} weeks</span>
              </div>
              <div className="flex items-center gap-2">
                <Clock className="w-4 h-4" />
                <span>{roadmap.weekly_hours_required} hours/week</span>
              </div>
            </div>
          </div>

          {/* Summary */}
          <div className="comic-panel p-6">
            <h3 className="font-comic text-xl mb-3">Overview</h3>
            <p className="whitespace-pre-line text-ink-light">{roadmap.overall_summary}</p>
          </div>

          {/* Strengths */}
          {roadmap.strengths && roadmap.strengths.length > 0 && (
            <div className="comic-panel p-6">
              <h3 className="font-comic text-xl mb-3 flex items-center gap-2">
                <CheckCircle2 className="text-green-600" />
                Your Strengths
              </h3>
              <div className="grid md:grid-cols-2 gap-4">
                {roadmap.strengths.map((strength: any, idx: number) => (
                  <div key={idx} className="p-4 bg-green-50 border-2 border-green-200 rounded-lg">
                    <h4 className="font-bold mb-1">{strength.category}</h4>
                    <p className="text-sm text-ink-light">{strength.details}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Immediate Actions */}
          {roadmap.immediate_actions && roadmap.immediate_actions.length > 0 && (
            <div className="comic-panel p-6">
              <h3 className="font-comic text-xl mb-3 flex items-center gap-2">
                <Zap className="text-tomato" />
                Immediate Actions (Weeks 1-2)
              </h3>
              <div className="space-y-4">
                {roadmap.immediate_actions.map((action: any, idx: number) => (
                  <div key={idx} className="p-4 border-2 border-tomato rounded-lg">
                    <div className="flex items-start gap-3">
                      <span className="px-2 py-1 bg-tomato text-white text-xs font-bold rounded">
                        {action.priority?.toUpperCase()}
                      </span>
                      <div className="flex-1">
                        <h4 className="font-bold mb-1">{action.action}</h4>
                        <p className="text-sm text-ink-light mb-2">{action.description}</p>
                        <p className="text-xs text-ink-light">Est. {action.estimated_hours} hours</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Short-term Actions */}
          {roadmap.short_term_actions && roadmap.short_term_actions.length > 0 && (
            <div className="comic-panel p-6">
              <h3 className="font-comic text-xl mb-3 flex items-center gap-2">
                <TrendingUp className="text-cobalt" />
                Short-term Actions (Weeks 3-6)
              </h3>
              <div className="space-y-4">
                {roadmap.short_term_actions.map((action: any, idx: number) => (
                  <div key={idx} className="p-4 border-2 border-cobalt rounded-lg">
                    <h4 className="font-bold mb-1">{action.action}</h4>
                    <p className="text-sm text-ink-light mb-2">{action.description}</p>
                    <p className="text-xs text-ink-light">Est. {action.estimated_hours} hours</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Long-term Actions */}
          {roadmap.long_term_actions && roadmap.long_term_actions.length > 0 && (
            <div className="comic-panel p-6">
              <h3 className="font-comic text-xl mb-3 flex items-center gap-2">
                <BookOpen className="text-teal" />
                Long-term Actions (Week 7+)
              </h3>
              <div className="space-y-4">
                {roadmap.long_term_actions.map((action: any, idx: number) => (
                  <div key={idx} className="p-4 border-2 border-teal rounded-lg">
                    <h4 className="font-bold mb-1">{action.action}</h4>
                    <p className="text-sm text-ink-light mb-2">{action.description}</p>
                    <p className="text-xs text-ink-light">Est. {action.estimated_hours} hours</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
