import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'
import { BookOpen } from 'lucide-react'

export default function SignUp() {
  const [email, setEmail] = useState('')
  const [fullName, setFullName] = useState('')
  const [password, setPassword] = useState('')
  const [studentId, setStudentId] = useState('')
  const [leetcodeUsername, setLeetcodeUsername] = useState('')
  const [dreamRole, setDreamRole] = useState('software-engineer')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { signUp } = useAuth()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      await signUp(email, fullName, password, {
        studentId: studentId || undefined,
        dreamRole: dreamRole,
        leetcodeUsername: leetcodeUsername || undefined
      })
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create account')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-paper-dark paper-grain flex items-center justify-center px-4 py-8">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <Link to="/" className="inline-flex items-center gap-2 mb-6">
            <div className="w-12 h-12 bg-cobalt border-3 border-ink rounded-lg flex items-center justify-center">
              <BookOpen className="text-paper" size={28} />
            </div>
            <span className="font-comic text-3xl">Mentora AI</span>
          </Link>
          <h1 className="font-comic text-4xl mb-2">Create Account</h1>
          <p className="text-ink-light">Start your learning journey</p>
        </div>

        <div className="comic-panel p-8">
          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <div className="p-4 bg-tomato/20 border-2 border-tomato rounded-lg">
                <p className="text-tomato font-medium">{error}</p>
              </div>
            )}

            <div>
              <label className="block font-medium mb-2">Full Name</label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="input-comic"
                placeholder="Enter your full name"
                required
              />
            </div>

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
                placeholder="Create a strong password"
                required
                minLength={6}
              />
            </div>

            <div>
              <label className="block font-medium mb-2">Student ID (Optional)</label>
              <input
                type="text"
                value={studentId}
                onChange={(e) => setStudentId(e.target.value)}
                className="input-comic"
                placeholder="e.g., 2024CS001"
              />
            </div>

            <div>
              <label className="block font-medium mb-2">LeetCode Username (Optional)</label>
              <input
                type="text"
                value={leetcodeUsername}
                onChange={(e) => setLeetcodeUsername(e.target.value)}
                className="input-comic"
                placeholder="Your LeetCode username"
              />
              <p className="text-sm text-ink-light mt-1">
                💡 Add your LeetCode profile to get personalized coding insights
              </p>
            </div>

            <div>
              <label className="block font-medium mb-2">Dream Role</label>
              <select
                value={dreamRole}
                onChange={(e) => setDreamRole(e.target.value)}
                className="input-comic"
              >
                <option value="software-engineer">Software Engineer</option>
                <option value="data-scientist">Data Scientist</option>
                <option value="ml-engineer">ML Engineer</option>
                <option value="backend-developer">Backend Developer</option>
                <option value="frontend-developer">Frontend Developer</option>
                <option value="full-stack-developer">Full Stack Developer</option>
                <option value="devops-engineer">DevOps Engineer</option>
              </select>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full btn-comic"
            >
              {loading ? 'Creating Account...' : 'Sign Up'}
            </button>
          </form>

          <p className="mt-6 text-center text-ink-light">
            Already have an account?{' '}
            <Link to="/signin" className="text-cobalt font-medium hover:underline">
              Sign In
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
