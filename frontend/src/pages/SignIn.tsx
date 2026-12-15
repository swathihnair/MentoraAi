import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'
import { BookOpen } from 'lucide-react'

export default function SignIn() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { signIn } = useAuth()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      console.log('Starting sign in with:', email)
      await signIn(email, password)
      console.log('Sign in successful, navigating to dashboard')
      // AuthContext already handles navigation via navigate('/dashboard')
    } catch (err: any) {
      console.error('Sign in error:', err)
      const errorMsg = err?.response?.data?.detail || err?.message || 'Failed to sign in'
      console.error('Error message:', errorMsg)
      setError(errorMsg)
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-paper-dark paper-grain flex items-center justify-center px-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <Link to="/" className="inline-flex items-center gap-2 mb-6">
            <div className="w-12 h-12 bg-cobalt border-3 border-ink rounded-lg flex items-center justify-center">
              <BookOpen className="text-paper" size={28} />
            </div>
            <span className="font-comic text-3xl">Mentora AI</span>
          </Link>
          <h1 className="font-comic text-4xl mb-2">Welcome Back</h1>
          <p className="text-ink-light">Sign in to continue learning</p>
        </div>

        <div className="comic-panel p-8">
          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <div className="p-4 bg-tomato/20 border-2 border-tomato rounded-lg">
                <p className="text-tomato font-medium">{error}</p>
              </div>
            )}

            <div>
              <label className="block font-medium mb-2">Email</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="input-comic"
                placeholder="you@example.com"
                required
              />
            </div>

            <div>
              <label className="block font-medium mb-2">Password</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="input-comic"
                placeholder="Enter your password"
                required
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full btn-comic"
            >
              {loading ? 'Signing In...' : 'Sign In'}
            </button>
          </form>

          <p className="mt-6 text-center text-ink-light">
            Don't have an account?{' '}
            <Link to="/signup" className="text-cobalt font-medium hover:underline">
              Sign Up
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
