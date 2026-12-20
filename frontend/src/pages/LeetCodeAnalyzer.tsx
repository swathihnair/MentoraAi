import { useEffect, useState } from 'react'
import { BarChart3, Link2, RefreshCw, Trash2, Trophy } from 'lucide-react'
import api from '@/services/api'

interface Profile {
  username: string
  profile_url: string
  real_name?: string
  avatar_url?: string
  ranking?: number
  reputation?: number
  last_synced_at?: string
  statistics: {
    total_solved?: number
    easy_solved?: number
    medium_solved?: number
    hard_solved?: number
    contest_rating?: number
    contest_ranking?: number
  }
}

interface Topic {
  topic_name: string
  solved_count: number
  difficulty_breakdown: Record<string, number>
  assessment_status: string
  assessment_reason: string
}

interface RoadmapProblem {
  title: string
  problem_number: string
  difficulty: string
  topic: string
  url: string
  reason: string
  completed: boolean
}

export default function LeetCodeAnalyzer() {
  const [profile, setProfile] = useState<Profile | null>(null)
  const [topics, setTopics] = useState<Topic[]>([])
  const [assessment, setAssessment] = useState<any>(null)
  const [roadmap, setRoadmap] = useState<any>(null)
  const [username, setUsername] = useState('')
  const [loading, setLoading] = useState(true)
  const [acting, setActing] = useState(false)
  const [error, setError] = useState('')

  const load = async () => {
    setLoading(true)
    setError('')
    try {
      const profileData = await api.getLeetCodeProfile()
      setProfile(profileData)
      const [topicData, assessmentData, roadmapData] = await Promise.allSettled([
        api.getLeetCodeTopics(),
        api.getLeetCodeAssessment(),
        api.getLeetCodeRoadmap(),
      ])
      if (topicData.status === 'fulfilled') setTopics(topicData.value)
      if (assessmentData.status === 'fulfilled') setAssessment(assessmentData.value)
      if (roadmapData.status === 'fulfilled') setRoadmap(roadmapData.value)
    } catch (err: any) {
      if (err?.response?.status !== 404) setError(err?.response?.data?.detail || 'Failed to load LeetCode data')
      setProfile(null)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const connect = async () => {
    setActing(true)
    setError('')
    try {
      await api.connectLeetCode(username)
      await api.analyzeLeetCode()
      await load()
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not connect this LeetCode profile')
    } finally {
      setActing(false)
    }
  }

  const sync = async () => {
    setActing(true)
    setError('')
    try {
      await api.syncLeetCode()
      await api.analyzeLeetCode()
      await load()
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not sync LeetCode')
    } finally {
      setActing(false)
    }
  }

  const disconnect = async () => {
    setActing(true)
    try {
      await api.disconnectLeetCode()
      setProfile(null)
      setTopics([])
      setAssessment(null)
      setRoadmap(null)
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not disconnect LeetCode')
    } finally {
      setActing(false)
    }
  }

  const generateRoadmap = async () => {
    setActing(true)
    setError('')
    try {
      await api.generateLeetCodeRoadmap()
      setRoadmap(await api.getLeetCodeRoadmap())
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not generate roadmap')
    } finally {
      setActing(false)
    }
  }

  const toggleProblem = async (slug: string, completed: boolean) => {
    try {
      await api.updateLeetCodeProgress(slug, !completed)
      setRoadmap(await api.getLeetCodeRoadmap())
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not update progress')
    }
  }

  if (loading) {
    return <div className="comic-panel p-8 text-center">Loading LeetCode analytics...</div>
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-comic text-3xl">LeetCode Profile Analyzer</h1>
        <p className="text-gray-600 mt-1">Evidence-based public profile analysis and practice planning</p>
      </div>

      {error && <div className="comic-panel-sm border-tomato bg-tomato-light/10 p-4 text-tomato">{error}</div>}

      {!profile ? (
        <section className="comic-panel p-6 max-w-2xl">
          <div className="flex items-center gap-3 mb-4">
            <Link2 />
            <h2 className="font-comic text-xl">Connect public profile</h2>
          </div>
          <label className="block font-bold mb-2">Username or profile URL</label>
          <input
            className="input-comic"
            value={username}
            onChange={(event) => setUsername(event.target.value)}
            placeholder="leetcode.com/u/username or username"
          />
          <button className="btn-comic mt-4" onClick={connect} disabled={acting || !username.trim()}>
            {acting ? 'Connecting...' : 'Connect Profile'}
          </button>
        </section>
      ) : (
        <>
          <section className="comic-panel p-6">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div className="flex items-center gap-4">
                {profile.avatar_url && <img src={profile.avatar_url} alt="" className="w-16 h-16 rounded-full border-2 border-ink" />}
                <div>
                  <h2 className="font-comic text-2xl">@{profile.username}</h2>
                  {profile.real_name && <p className="text-gray-600">{profile.real_name}</p>}
                  {profile.last_synced_at && <p className="text-sm text-gray-500">Last synced: {new Date(profile.last_synced_at).toLocaleString()}</p>}
                </div>
              </div>
              <div className="flex gap-2">
                <button className="btn-comic-secondary py-2 px-4" onClick={sync} disabled={acting}><RefreshCw size={16} className="inline mr-2" />Sync</button>
                <button className="btn-comic-secondary py-2 px-4" onClick={disconnect} disabled={acting}><Trash2 size={16} className="inline mr-2" />Disconnect</button>
              </div>
            </div>
          </section>

          <section className="grid grid-cols-2 lg:grid-cols-5 gap-4">
            {[
              ['Total Solved', profile.statistics.total_solved],
              ['Easy', profile.statistics.easy_solved],
              ['Medium', profile.statistics.medium_solved],
              ['Hard', profile.statistics.hard_solved],
              ['Contest Rating', profile.statistics.contest_rating ?? 'Unavailable'],
            ].map(([label, value]) => (
              <div key={label as string} className="comic-panel-sm p-4">
                <p className="text-sm text-gray-600">{label}</p>
                <p className="font-comic text-2xl mt-1">{value ?? 'Unavailable'}</p>
              </div>
            ))}
          </section>

          <section className="grid lg:grid-cols-2 gap-6">
            <div className="comic-panel p-6">
              <div className="flex items-center gap-2 mb-4"><BarChart3 /><h2 className="font-comic text-xl">Topic Assessment</h2></div>
              {topics.length === 0 ? <p className="text-gray-600">No verified topic evidence is available yet.</p> : (
                <div className="space-y-3">
                  {topics.map(topic => (
                    <div key={topic.topic_name} className="border-b border-ink/20 pb-3">
                      <div className="flex justify-between gap-3">
                        <strong>{topic.topic_name}</strong>
                        <span className="text-sm capitalize">{topic.assessment_status.replace('_', ' ')}</span>
                      </div>
                      <p className="text-sm text-gray-600">{topic.assessment_reason}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="comic-panel p-6">
              <div className="flex items-center gap-2 mb-4"><Trophy /><h2 className="font-comic text-xl">AI Coding Assessment</h2></div>
              {assessment ? (
                <div className="space-y-3">
                  <p>{assessment.overall_summary}</p>
                  {assessment.coding_level && <p><strong>Level:</strong> {assessment.coding_level}</p>}
                  {assessment.placement_readiness && <p><strong>Placement readiness:</strong> {assessment.placement_readiness}</p>}
                  {(assessment.recommendations || []).length > 0 && (
                    <ul className="list-disc pl-5">
                      {assessment.recommendations.map((item: string, index: number) => <li key={index}>{item}</li>)}
                    </ul>
                  )}
                </div>
              ) : <p className="text-gray-600">Run analysis to generate an assessment.</p>}
              <button className="btn-comic-secondary mt-4" onClick={async () => { setActing(true); try { setAssessment((await api.analyzeLeetCode()).assessment); await load() } finally { setActing(false) } }}>Run Analysis</button>
            </div>
          </section>

          <section className="comic-panel p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="font-comic text-xl">Personalized Roadmap</h2>
              <button className="btn-comic" onClick={generateRoadmap} disabled={acting}>Generate Roadmap</button>
            </div>
            {!roadmap ? <p className="text-gray-600">Generate a roadmap to receive verified LeetCode problem recommendations.</p> : (
              <div className="space-y-4">
                {(roadmap.roadmap?.weeks || []).map((week: any) => (
                  <div key={week.week} className="border-2 border-ink rounded-lg p-4">
                    <h3 className="font-comic text-lg">Week {week.week}: {week.topics.join(', ')}</h3>
                    <div className="mt-3 space-y-2">
                      {week.problems.map((problem: RoadmapProblem) => {
                        const slug = problem.url.replace(/\/$/, '').split('/').pop() || ''
                        return (
                          <label key={slug} className="flex items-start gap-3 p-3 bg-paper-dark rounded border border-ink/30">
                            <input type="checkbox" checked={Boolean(roadmap.progress?.[slug])} onChange={() => toggleProblem(slug, Boolean(roadmap.progress?.[slug]))} className="mt-1" />
                            <div>
                              <a href={problem.url} target="_blank" rel="noreferrer" className="font-bold underline">
                                {problem.problem_number}. {problem.title}
                              </a>
                              <span className="ml-2 text-sm">[{problem.difficulty}]</span>
                              <p className="text-sm text-gray-600">{problem.reason}</p>
                            </div>
                          </label>
                        )
                      })}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
        </>
      )}
    </div>
  )
}
