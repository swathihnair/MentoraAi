import { useState, useEffect } from 'react'
import { AlertCircle, Loader, CheckCircle, RefreshCw, Trash2, LogOut } from 'lucide-react'
import codingApi from '../../services/codingApi'
import LeetCodeConnect from './LeetCodeConnect'

interface OverviewTabProps {
  dreamRole?: string
}

interface LeetCodeProfile {
  username: string
  total_solved: number
  easy_solved: number
  medium_solved: number
  hard_solved: number
  acceptance_rate: number
  real_name?: string
  country?: string
  avatar_url?: string
}

export default function OverviewTab({ dreamRole }: OverviewTabProps) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [connected, setConnected] = useState(false)
  const [profile, setProfile] = useState<LeetCodeProfile | null>(null)
  const [lastSynced, setLastSynced] = useState<string | null>(null)

  // Check connection on mount
  useEffect(() => {
    checkConnection()
  }, [])

  const checkConnection = async () => {
    try {
      // Try to fetch profile from test endpoint
      const data = await codingApi.getLeetCodeProfile()
      if (data) {
        setProfile(data)
        setConnected(true)
        setLastSynced(new Date().toLocaleString())
      }
    } catch (err) {
      setConnected(false)
      setProfile(null)
    }
  }

  const handleSync = async () => {
    setLoading(true)
    setError('')
    try {
      const result = await codingApi.syncLeetCodeProfile()
      if (result.profile_data) {
        setProfile(result.profile_data)
        setLastSynced(new Date().toLocaleString())
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to sync profile')
    } finally {
      setLoading(false)
    }
  }

  const handleDisconnect = async () => {
    if (!confirm('Are you sure you want to disconnect your LeetCode account?')) return

    setLoading(true)
    try {
      await codingApi.disconnectLeetCode()
      setProfile(null)
      setConnected(false)
      setLastSynced(null)
    } catch (err: any) {
      setError('Failed to disconnect')
    } finally {
      setLoading(false)
    }
  }

  if (!connected) {
    return (
      <div className="space-y-6">
        {/* Dream Role Card */}
        {dreamRole && (
          <div className="comic-panel p-6 bg-cobalt/10 border-3 border-cobalt">
            <div className="flex items-center gap-3">
              <span className="text-3xl">🎯</span>
              <div>
                <p className="font-comic text-sm text-ink-light">Your Dream Role</p>
                <p className="font-comic text-2xl text-cobalt">{dreamRole}</p>
              </div>
            </div>
          </div>
        )}

        {/* Connect LeetCode */}
        <LeetCodeConnect onConnected={() => {
          setConnected(true)
          checkConnection()
        }} />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Dream Role Card */}
      {dreamRole && (
        <div className="comic-panel p-6 bg-cobalt/10 border-3 border-cobalt">
          <div className="flex items-center gap-3 justify-between">
            <div className="flex items-center gap-3">
              <span className="text-3xl">🎯</span>
              <div>
                <p className="font-comic text-sm text-ink-light">Your Dream Role</p>
                <p className="font-comic text-2xl text-cobalt">{dreamRole}</p>
              </div>
            </div>
            <CheckCircle size={32} className="text-green-600" />
          </div>
        </div>
      )}

      {/* Error Alert */}
      {error && (
        <div className="comic-panel p-4 bg-tomato/10 border-2 border-tomato">
          <div className="flex items-center gap-2">
            <AlertCircle size={20} className="text-tomato" />
            <p className="font-comic text-sm text-tomato">{error}</p>
          </div>
        </div>
      )}

      {/* LeetCode Profile */}
      {profile && (
        <div className="space-y-4">
          {/* Profile Header */}
          <div className="comic-panel p-6 border-3 border-cobalt bg-gradient-to-r from-cobalt/5 to-teal/5">
            <div className="flex items-start justify-between">
              <div>
                <div className="flex items-center gap-2 mb-2">
                  <CheckCircle size={20} className="text-green-600" />
                  <span className="font-comic text-sm text-green-600 font-bold">CONNECTED</span>
                </div>
                <h3 className="font-comic text-3xl text-cobalt">@{profile.username}</h3>
                {profile.real_name && profile.real_name !== profile.username && (
                  <p className="text-ink-light text-sm mt-1">{profile.real_name}</p>
                )}
                {profile.country && (
                  <p className="text-ink-light text-xs mt-1">📍 {profile.country}</p>
                )}
              </div>
              {profile.avatar_url && (
                <img
                  src={profile.avatar_url}
                  alt={profile.username}
                  className="w-20 h-20 rounded-full border-2 border-cobalt"
                />
              )}
            </div>
          </div>

          {/* Stats Grid */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            {/* Total Solved */}
            <div className="comic-panel p-4 border-3 border-cobalt bg-blue-50">
              <p className="text-xs font-bold text-cobalt mb-1">TOTAL SOLVED</p>
              <p className="font-comic text-3xl text-cobalt">{profile.total_solved}</p>
              <p className="text-xs text-ink-light mt-2">Problems</p>
            </div>

            {/* Easy */}
            <div className="comic-panel p-4 border-3 border-green-500 bg-green-50">
              <p className="text-xs font-bold text-green-700 mb-1">EASY</p>
              <p className="font-comic text-3xl text-green-700">{profile.easy_solved}</p>
              <p className="text-xs text-ink-light mt-2">
                {profile.total_solved > 0 ? `${((profile.easy_solved / profile.total_solved) * 100).toFixed(1)}%` : '0%'}
              </p>
            </div>

            {/* Medium */}
            <div className="comic-panel p-4 border-3 border-yellow-500 bg-yellow-50">
              <p className="text-xs font-bold text-yellow-700 mb-1">MEDIUM</p>
              <p className="font-comic text-3xl text-yellow-700">{profile.medium_solved}</p>
              <p className="text-xs text-ink-light mt-2">
                {profile.total_solved > 0 ? `${((profile.medium_solved / profile.total_solved) * 100).toFixed(1)}%` : '0%'}
              </p>
            </div>

            {/* Hard */}
            <div className="comic-panel p-4 border-3 border-red-500 bg-red-50">
              <p className="text-xs font-bold text-red-700 mb-1">HARD</p>
              <p className="font-comic text-3xl text-red-700">{profile.hard_solved}</p>
              <p className="text-xs text-ink-light mt-2">
                {profile.total_solved > 0 ? `${((profile.hard_solved / profile.total_solved) * 100).toFixed(1)}%` : '0%'}
              </p>
            </div>
          </div>

          {/* Acceptance Rate */}
          <div className="comic-panel p-6 border-3 border-purple-600 bg-purple-50">
            <p className="text-xs font-bold text-purple-700 mb-2">ACCEPTANCE RATE</p>
            <p className="font-comic text-4xl text-purple-600 mb-3">{profile.acceptance_rate.toFixed(2)}%</p>
            <div className="w-full bg-gray-300 h-4 rounded-lg overflow-hidden border-2 border-purple-600">
              <div
                className="bg-gradient-to-r from-purple-400 to-purple-600 h-4"
                style={{ width: `${Math.min(profile.acceptance_rate, 100)}%` }}
              />
            </div>
            <p className="text-xs text-ink-light mt-2">Solution quality score</p>
          </div>

          {/* Last Synced */}
          {lastSynced && (
            <div className="text-center text-xs text-ink-light">
              <p>Last synced: {lastSynced}</p>
            </div>
          )}

          {/* Action Buttons */}
          <div className="grid grid-cols-2 gap-3">
            <button
              onClick={handleSync}
              disabled={loading}
              className="comic-panel p-4 border-2 border-teal bg-teal/10 hover:bg-teal/20 disabled:opacity-50 flex items-center justify-center gap-2 font-comic font-bold text-teal"
            >
              {loading ? <Loader size={20} className="animate-spin" /> : <RefreshCw size={20} />}
              Sync Profile
            </button>
            <button
              onClick={handleDisconnect}
              disabled={loading}
              className="comic-panel p-4 border-2 border-tomato bg-tomato/10 hover:bg-tomato/20 disabled:opacity-50 flex items-center justify-center gap-2 font-comic font-bold text-tomato"
            >
              <LogOut size={20} />
              Disconnect
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
