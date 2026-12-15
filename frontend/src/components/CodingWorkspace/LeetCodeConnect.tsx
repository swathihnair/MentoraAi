import { useState, useEffect } from 'react'
import { Github, Loader, AlertCircle, CheckCircle, ExternalLink, Trash2, RefreshCw } from 'lucide-react'
import codingApi from '../../services/codingApi'

interface LeetCodeConnectProps {
  onConnected?: (username?: string) => void
}

interface ProfileData {
  username: string
  total_solved: number
  easy_solved: number
  medium_solved: number
  hard_solved: number
  acceptance_rate: number
  last_synced_at?: string
}

export default function LeetCodeConnect({ onConnected }: LeetCodeConnectProps) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [connected, setConnected] = useState(false)
  const [profile, setProfile] = useState<ProfileData | null>(null)
  const [username, setUsername] = useState('')
  const [analyzing, setAnalyzing] = useState(false)

  // Check if already connected on mount
  useEffect(() => {
    checkConnection()
  }, [])

  const checkConnection = async () => {
    try {
      const profileData = await codingApi.getLeetCodeProfile()
      setProfile(profileData)
      setConnected(true)
      setUsername(profileData.username)
    } catch (err) {
      setConnected(false)
      setProfile(null)
    }
  }

  const handleConnect = async () => {
    if (!username.trim()) {
      setError('Please enter your LeetCode username')
      return
    }

    setLoading(true)
    setError('')

    try {
      const result = await codingApi.connectLeetCode(username)
      setProfile(result.profile_data)
      setConnected(true)
      onConnected?.(username)  // Pass username to parent
      setError('')
    } catch (err: any) {
      const message = err.response?.data?.detail || 'Failed to connect. Please check your username and ensure your profile is public.'
      setError(message)
      setConnected(false)
    } finally {
      setLoading(false)
    }
  }

  const handleSync = async () => {
    setLoading(true)
    setError('')

    try {
      const result = await codingApi.syncLeetCodeProfile()
      setProfile(result.profile_data)
      onConnected?.(result.profile_data.username)  // Pass username
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to sync profile')
    } finally {
      setLoading(false)
    }
  }

  const handleAnalyze = async () => {
    setAnalyzing(true)
    setError('')

    try {
      const analysis = await codingApi.getLeetCodeAnalysis()
      // Analysis would be displayed in a separate component or modal
      console.log('Analysis:', analysis)
      alert(`Analysis Complete!\n\nStrength: ${analysis.analysis.strength}\nWeakness: ${analysis.analysis.weakness}`)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to analyze profile')
    } finally {
      setAnalyzing(false)
    }
  }

  const handleDisconnect = async () => {
    if (!confirm('Are you sure you want to disconnect your LeetCode account?')) {
      return
    }

    setLoading(true)
    setError('')

    try {
      await codingApi.disconnectLeetCode()
      setProfile(null)
      setConnected(false)
      setUsername('')
    } catch (err: any) {
      setError('Failed to disconnect account')
    } finally {
      setLoading(false)
    }
  }

  const formatLastSynced = (date?: string) => {
    if (!date) return 'Never'
    try {
      const d = new Date(date)
      return d.toLocaleString()
    } catch {
      return 'Unknown'
    }
  }

  return (
    <div className="comic-panel p-6 bg-white border-3 border-cobalt space-y-4">
      <h2 className="font-comic text-2xl flex items-center gap-2">
        <span className="text-2xl">🔗</span>
        Connect LeetCode
      </h2>

      <p className="text-ink font-sans text-sm">
        Link your public LeetCode profile to track your progress and get personalized coding recommendations.
      </p>

      {/* Error Alert */}
      {error && (
        <div className="comic-panel p-4 bg-tomato/10 border-2 border-tomato">
          <div className="flex items-center gap-2">
            <AlertCircle size={24} className="text-tomato" />
            <p className="font-comic font-bold text-tomato text-sm">{error}</p>
          </div>
        </div>
      )}

      {/* Connection Status: Not Connected */}
      {!connected ? (
        <div className="space-y-3">
          <div className="bg-cobalt/5 p-4 rounded-lg border-2 border-dashed border-cobalt">
            <p className="text-xs text-ink-light mb-3">
              💡 We only need your public LeetCode username. We never ask for your password.
            </p>
            <input
              type="text"
              placeholder="Enter your LeetCode username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleConnect()}
              disabled={loading}
              className="w-full p-3 border-2 border-cobalt rounded font-comic mb-3"
            />
            <button
              onClick={handleConnect}
              disabled={loading || !username.trim()}
              className="w-full btn-comic flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {loading ? (
                <>
                  <Loader size={20} className="animate-spin" />
                  Connecting...
                </>
              ) : (
                <>
                  <CheckCircle size={20} />
                  Connect Account
                </>
              )}
            </button>
          </div>
        </div>
      ) : (
        /* Connection Status: Connected */
        <div className="comic-panel p-4 bg-teal/10 border-2 border-teal space-y-3">
          <div className="flex items-center gap-2 mb-3">
            <CheckCircle size={24} className="text-teal" />
            <span className="font-comic font-bold text-teal">Connected</span>
          </div>

          {/* Profile Stats */}
          {profile && (
            <>
              <div className="bg-white p-3 rounded border-2 border-cobalt">
                <p className="font-comic font-bold text-ink mb-2">@{profile.username}</p>
                <div className="grid grid-cols-2 gap-2">
                  <div className="bg-teal/10 p-2 rounded">
                    <p className="text-xs text-ink-light">Total Solved</p>
                    <p className="font-bold text-lg text-cobalt">{profile.total_solved}</p>
                  </div>
                  <div className="bg-mustard/10 p-2 rounded">
                    <p className="text-xs text-ink-light">Acceptance</p>
                    <p className="font-bold text-lg text-mustard">{profile.acceptance_rate.toFixed(1)}%</p>
                  </div>
                  <div className="bg-green-100 p-2 rounded">
                    <p className="text-xs text-ink-light">Easy</p>
                    <p className="font-bold text-lg text-green-700">{profile.easy_solved}</p>
                  </div>
                  <div className="bg-yellow-100 p-2 rounded">
                    <p className="text-xs text-ink-light">Medium</p>
                    <p className="font-bold text-lg text-yellow-700">{profile.medium_solved}</p>
                  </div>
                  <div className="bg-red-100 p-2 rounded col-span-2">
                    <div className="flex justify-between">
                      <span className="text-xs text-ink-light">Hard</span>
                      <p className="font-bold text-red-700">{profile.hard_solved}</p>
                    </div>
                  </div>
                </div>
              </div>

              {/* Last Synced */}
              <div className="text-xs text-ink-light">
                Last synced: {formatLastSynced(profile.last_synced_at)}
              </div>

              {/* Action Buttons */}
              <div className="flex gap-2 pt-2">
                <button
                  onClick={handleAnalyze}
                  disabled={analyzing || loading}
                  className="flex-1 btn-comic-sm flex items-center justify-center gap-1 disabled:opacity-50"
                >
                  {analyzing ? (
                    <>
                      <Loader size={16} className="animate-spin" />
                      Analyzing...
                    </>
                  ) : (
                    '📊 Analyze Profile'
                  )}
                </button>
                <button
                  onClick={handleSync}
                  disabled={loading || analyzing}
                  className="flex-1 btn-comic-sm flex items-center justify-center gap-1 disabled:opacity-50"
                  title="Refresh profile data from LeetCode"
                >
                  {loading ? (
                    <Loader size={16} className="animate-spin" />
                  ) : (
                    <>
                      <RefreshCw size={16} />
                      Sync
                    </>
                  )}
                </button>
              </div>

              {/* Disconnect Button */}
              <button
                onClick={handleDisconnect}
                disabled={loading}
                className="w-full px-3 py-2 bg-tomato/10 border-2 border-tomato text-tomato font-comic rounded hover:bg-tomato/20 disabled:opacity-50 flex items-center justify-center gap-1"
              >
                <Trash2 size={16} />
                Disconnect
              </button>
            </>
          )}
        </div>
      )}

      <p className="text-xs text-ink-light">
        ℹ️ Your LeetCode username is stored securely. We never store your password or access tokens.
      </p>
    </div>
  )
}
