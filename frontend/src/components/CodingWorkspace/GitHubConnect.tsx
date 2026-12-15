import { useState, useEffect } from 'react'
import { Github, Loader, AlertCircle, CheckCircle, ExternalLink } from 'lucide-react'
import codingApi from '../../services/codingApi'

interface GitHubConnectProps {
  onConnected?: () => void
}

export default function GitHubConnect({ onConnected }: GitHubConnectProps) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [connected, setConnected] = useState(false)
  const [profile, setProfile] = useState<any>(null)

  // Check if already connected on mount
  useEffect(() => {
    checkConnection()
  }, [])

  // Handle OAuth callback
  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const code = params.get('code')
    
    if (code && !connected) {
      handleCallback()
    }
  }, [connected])

  const checkConnection = async () => {
    try {
      const profileData = await codingApi.getGitHubProfile()
      setProfile(profileData)
      setConnected(true)
    } catch (err) {
      setConnected(false)
    }
  }

  const handleCallback = async () => {
    setLoading(true)
    setError('')
    
    try {
      await checkConnection()
      onConnected?.()
    } catch (err: any) {
      setError('Failed to process GitHub callback')
    } finally {
      setLoading(false)
    }
  }

  const handleConnect = async () => {
    setLoading(true)
    setError('')

    try {
      const result = await codingApi.getGitHubAuthUrl()
      window.location.href = result.auth_url
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to get GitHub auth URL')
      setLoading(false)
    }
  }

  const handleDisconnect = async () => {
    if (!confirm('Are you sure? This will disconnect your GitHub account.')) {
      return
    }

    try {
      setLoading(true)
      await codingApi.disconnectGitHub()
      setProfile(null)
      setConnected(false)
      setError('')
    } catch (err: any) {
      setError('Failed to disconnect GitHub')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="comic-panel p-6 bg-cobalt/5 border-3 border-cobalt space-y-4">
      <h2 className="font-comic text-2xl flex items-center gap-2">
        <Github size={28} className="text-cobalt" />
        Connect GitHub
      </h2>

      <p className="text-ink font-sans text-sm">
        Link your GitHub account to analyze your projects and programming languages.
      </p>

      {error && (
        <div className="comic-panel p-4 bg-tomato/10 border-2 border-tomato">
          <div className="flex items-center gap-2">
            <AlertCircle size={24} className="text-tomato" />
            <p className="font-comic font-bold text-tomato">{error}</p>
          </div>
        </div>
      )}

      {connected && profile ? (
        <div className="comic-panel p-4 bg-teal/10 border-2 border-teal space-y-3">
          <div className="flex items-center gap-2 mb-3">
            <CheckCircle size={24} className="text-teal" />
            <span className="font-comic font-bold text-teal">Connected Successfully!</span>
          </div>

          <div className="flex items-center gap-3 mb-3">
            {profile.avatar_url && (
              <img 
                src={profile.avatar_url} 
                alt={profile.github_username}
                className="w-12 h-12 rounded-full border-2 border-cobalt"
              />
            )}
            <div>
              <p className="font-comic font-bold text-ink">{profile.name || profile.github_username}</p>
              <p className="text-xs text-ink-light">{profile.github_username}</p>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3 mb-3">
            <div className="bg-paper border-2 border-cobalt p-2 rounded">
              <p className="text-xs text-ink-light">Repositories</p>
              <p className="font-bold text-lg text-cobalt">{profile.public_repos}</p>
            </div>
            <div className="bg-paper border-2 border-teal p-2 rounded">
              <p className="text-xs text-ink-light">Stars</p>
              <p className="font-bold text-lg text-teal">{profile.total_stars || 0}</p>
            </div>
            <div className="bg-paper border-2 border-mustard p-2 rounded">
              <p className="text-xs text-ink-light">Followers</p>
              <p className="font-bold text-lg text-mustard">{profile.followers || 0}</p>
            </div>
            <div className="bg-paper border-2 border-cobalt p-2 rounded">
              <p className="text-xs text-ink-light">Following</p>
              <p className="font-bold text-lg text-cobalt">{profile.following || 0}</p>
            </div>
          </div>

          {profile.programming_languages && profile.programming_languages.length > 0 && (
            <div>
              <p className="font-comic font-bold text-sm mb-2">Top Languages</p>
              <div className="flex flex-wrap gap-2">
                {profile.programming_languages.slice(0, 5).map((lang: string) => (
                  <span
                    key={lang}
                    className="px-2 py-1 bg-cobalt text-white text-xs font-bold rounded"
                  >
                    {lang}
                  </span>
                ))}
              </div>
            </div>
          )}

          <div className="flex gap-2 pt-2">
            <a
              href={profile.profile_url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex-1 btn-comic-sm flex items-center justify-center gap-1"
            >
              <ExternalLink size={16} />
              View Profile
            </a>
            <button
              onClick={handleDisconnect}
              disabled={loading}
              className="flex-1 btn-comic-sm bg-tomato hover:bg-tomato-light disabled:opacity-50"
            >
              Disconnect
            </button>
          </div>
        </div>
      ) : (
        <button
          onClick={handleConnect}
          disabled={loading}
          className="btn-comic w-full flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <Loader size={20} className="animate-spin" />
              Redirecting to GitHub...
            </>
          ) : (
            <>
              <Github size={20} />
              Connect with GitHub
            </>
          )}
        </button>
      )}

      <p className="text-xs text-ink-light">
        💡 We'll analyze your public repositories and programming languages
      </p>
    </div>
  )
}
