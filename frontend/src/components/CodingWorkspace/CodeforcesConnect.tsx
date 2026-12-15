import { useState } from 'react'
import { Link2, Zap, Loader, AlertCircle, CheckCircle } from 'lucide-react'
import codingApi from '../../services/codingApi'

interface CodeforcesConnectProps {
  onConnected?: () => void
}

export default function CodeforcesConnect({ onConnected }: CodeforcesConnectProps) {
  const [handle, setHandle] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)
  const [profile, setProfile] = useState<any>(null)

  const handleConnect = async () => {
    if (!handle.trim()) {
      setError('Please enter a Codeforces handle')
      return
    }

    setLoading(true)
    setError('')
    setSuccess(false)

    try {
      const result = await codingApi.connectCodeforces(handle)
      setProfile(result)
      setSuccess(true)
      setHandle('')
      onConnected?.()
      
      // Trigger sync
      setTimeout(() => syncData(), 1000)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to connect Codeforces account')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const syncData = async () => {
    try {
      await codingApi.syncCodeforcesData()
      setSuccess(true)
    } catch (err) {
      console.error('Sync error:', err)
    }
  }

  return (
    <div className="comic-panel p-6 bg-cobalt/5 border-3 border-cobalt space-y-4">
      <h2 className="font-comic text-2xl flex items-center gap-2">
        <Link2 size={28} className="text-cobalt" />
        Connect Codeforces
      </h2>

      <p className="text-ink font-sans text-sm">
        Enter your Codeforces handle to analyze your coding profile and get a personalized learning roadmap.
      </p>

      {success && profile && (
        <div className="comic-panel p-4 bg-teal/10 border-2 border-teal">
          <div className="flex items-center gap-2 mb-3">
            <CheckCircle size={24} className="text-teal" />
            <span className="font-comic font-bold text-teal">Connected Successfully!</span>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <p className="text-xs text-ink-light">Rating</p>
              <p className="font-bold text-lg text-cobalt">{profile.rating}</p>
            </div>
            <div>
              <p className="text-xs text-ink-light">Max Rating</p>
              <p className="font-bold text-lg text-cobalt">{profile.max_rating}</p>
            </div>
            <div>
              <p className="text-xs text-ink-light">Problems Solved</p>
              <p className="font-bold text-lg text-teal">{profile.problems_solved}</p>
            </div>
            <div>
              <p className="text-xs text-ink-light">Rank</p>
              <p className="font-bold text-lg text-mustard">{profile.rank || 'N/A'}</p>
            </div>
          </div>
        </div>
      )}

      {error && (
        <div className="comic-panel p-4 bg-tomato/10 border-2 border-tomato">
          <div className="flex items-center gap-2">
            <AlertCircle size={24} className="text-tomato" />
            <p className="font-comic font-bold text-tomato">{error}</p>
          </div>
        </div>
      )}

      <div className="flex gap-2">
        <input
          type="text"
          placeholder="Enter your Codeforces handle"
          value={handle}
          onChange={(e) => setHandle(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleConnect()}
          disabled={loading || success}
          className="flex-1 input-comic"
        />
        <button
          onClick={handleConnect}
          disabled={loading || success}
          className="btn-comic flex items-center gap-2 disabled:opacity-50"
        >
          {loading ? (
            <>
              <Loader size={20} className="animate-spin" />
              Connecting...
            </>
          ) : success ? (
            <>
              <CheckCircle size={20} />
              Connected
            </>
          ) : (
            <>
              <Zap size={20} />
              Connect
            </>
          )}
        </button>
      </div>

      <p className="text-xs text-ink-light">
        💡 Make sure your Codeforces profile is public (settings → privacy)
      </p>
    </div>
  )
}
