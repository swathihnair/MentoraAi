import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'
import { BookOpen, ChevronRight, ChevronLeft, AlertCircle, CheckCircle, Loader } from 'lucide-react'

type SignUpStep = 'basic' | 'dream-role' | 'leetcode' | 'review'

interface SignUpData {
  email: string
  fullName: string
  studentId: string
  password: string
  dreamRole: string
  leetcodeUsername: string
}

const DREAM_ROLES = [
  { id: 'software-engineer', label: 'Software Engineer', icon: '💻', desc: 'Build applications and systems' },
  { id: 'faang-engineer', label: 'FAANG Engineer', icon: '🚀', desc: 'Work at top tech companies' },
  { id: 'backend-developer', label: 'Backend Developer', icon: '⚙️', desc: 'Build scalable APIs and services' },
  { id: 'full-stack', label: 'Full Stack Developer', icon: '🌐', desc: 'Master frontend and backend' },
  { id: 'data-engineer', label: 'Data Engineer', icon: '📊', desc: 'Work with big data' },
  { id: 'ai-ml-engineer', label: 'AI/ML Engineer', icon: '🤖', desc: 'Build intelligent systems' },
  { id: 'devops-engineer', label: 'DevOps Engineer', icon: '🔧', desc: 'Manage infrastructure' },
  { id: 'other', label: 'Other', icon: '🎯', desc: 'Tell us your goal' }
]

export default function SignUpEnhanced() {
  const navigate = useNavigate()
  const [step, setStep] = useState<SignUpStep>('basic')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [leetcodeConnected, setLeetcodeConnected] = useState(false)
  const { signUp } = useAuth()

  const [data, setData] = useState<SignUpData>({
    email: '',
    fullName: '',
    studentId: '',
    password: '',
    dreamRole: 'software-engineer',
    leetcodeUsername: ''
  })

  const handleNext = async (nextStep: SignUpStep) => {
    setError('')

    // Validate current step before moving next
    if (step === 'basic') {
      if (!data.fullName.trim()) {
        setError('Please enter your full name')
        return
      }
      if (!data.studentId.trim()) {
        setError('Please enter your student ID')
        return
      }
      if (!data.email.trim()) {
        setError('Please enter your email')
        return
      }
      if (!data.password || data.password.length < 6) {
        setError('Password must be at least 6 characters')
        return
      }
    }

    setStep(nextStep)
  }

  const handlePrevious = () => {
    if (step === 'dream-role') setStep('basic')
    else if (step === 'leetcode') setStep('dream-role')
    else if (step === 'review') setStep('leetcode')
  }

  const validateLeetcodeUsername = async () => {
    if (!data.leetcodeUsername.trim()) {
      setError('Please enter your LeetCode username')
      return
    }

    setLoading(true)
    setError('')
    try {
      // Test if username is valid by calling the LeetCode API
      const response = await fetch(`http://localhost:8000/api/v1/leetcode/test/${data.leetcodeUsername}`)
      if (response.ok) {
        const result = await response.json()
        setLeetcodeConnected(true)
        // Update with profile data if needed
      } else {
        setError('LeetCode username not found or profile is private. Please ensure your profile is public.')
        setLeetcodeConnected(false)
      }
    } catch (err) {
      setError('Failed to verify LeetCode username. Please try again.')
      setLeetcodeConnected(false)
    } finally {
      setLoading(false)
    }
  }

  const handleSignUp = async () => {
    setError('')
    setLoading(true)

    try {
      // Also store to Supabase if student_id is provided
      if (data.studentId.trim()) {
        try {
          console.log('Attempting to save to Supabase:', {
            student_id: data.studentId,
            email: data.email,
            full_name: data.fullName,
            dream_role: data.dreamRole
          })
          
          const { createStudentSignup } = await import('@/services/studentSignupService')
          const supabaseResult = await createStudentSignup({
            student_id: data.studentId,
            email: data.email,
            full_name: data.fullName,
            dream_role: data.dreamRole,
            additional_info: {
              leetcode_username: data.leetcodeUsername || null
            }
          })
          
          console.log('Supabase result:', supabaseResult)
          
          if (!supabaseResult.success) {
            console.warn('Supabase insert failed:', supabaseResult.error)
            // Don't block signup if Supabase fails
          } else {
            console.log('✅ Successfully saved to Supabase!')
          }
        } catch (supabaseErr) {
          console.error('❌ Supabase integration error:', supabaseErr)
          // Don't block signup if Supabase integration fails
        }
      }

      // Create account with all details
      await signUp(data.email, data.fullName, data.password, {
        studentId: data.studentId,
        dreamRole: data.dreamRole,
        leetcodeUsername: data.leetcodeUsername
      })

      // Note: Roadmap is generated automatically in the backend during signup
      // Navigate to onboarding or coding workspace
      navigate('/dashboard')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create account')
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-paper-dark paper-grain flex items-center justify-center px-4 py-8">
      <div className="w-full max-w-2xl">
        {/* Header */}
        <div className="text-center mb-8">
          <Link to="/" className="inline-flex items-center gap-2 mb-6">
            <div className="w-12 h-12 bg-cobalt border-3 border-ink rounded-lg flex items-center justify-center">
              <BookOpen className="text-paper" size={28} />
            </div>
            <span className="font-comic text-3xl">Mentora AI</span>
          </Link>
          <h1 className="font-comic text-4xl mb-2">Create Your Account</h1>
          <p className="text-ink-light">Complete signup to get personalized coding roadmap</p>
        </div>

        {/* Progress Bar */}
        <div className="mb-8 flex gap-2">
          {(['basic', 'dream-role', 'leetcode', 'review'] as const).map((s, idx) => (
            <div
              key={s}
              className={`flex-1 h-2 rounded-full transition-all ${
                step === s ? 'bg-cobalt' : ['basic', 'dream-role', 'leetcode', 'review'].indexOf(step) > idx ? 'bg-green-600' : 'bg-gray-300'
              }`}
            />
          ))}
        </div>

        {/* Error Alert */}
        {error && (
          <div className="comic-panel p-4 bg-tomato/10 border-2 border-tomato mb-6">
            <div className="flex items-center gap-2">
              <AlertCircle size={20} className="text-tomato" />
              <p className="font-comic text-sm text-tomato">{error}</p>
            </div>
          </div>
        )}

        {/* Step 1: Basic Info */}
        {step === 'basic' && (
          <div className="comic-panel p-8 space-y-6">
            <h2 className="font-comic text-2xl">Basic Information</h2>

            <div>
              <label className="block font-comic mb-2">Full Name</label>
              <input
                type="text"
                value={data.fullName}
                onChange={(e) => setData({ ...data, fullName: e.target.value })}
                className="input-comic w-full"
                placeholder="Enter your full name"
              />
            </div>

            <div>
              <label className="block font-comic mb-2">Student ID / Roll Number</label>
              <input
                type="text"
                value={data.studentId}
                onChange={(e) => setData({ ...data, studentId: e.target.value })}
                className="input-comic w-full"
                placeholder="e.g., CSE2024001"
              />
            </div>

            <div>
              <label className="block font-comic mb-2">Email</label>
              <input
                type="email"
                value={data.email}
                onChange={(e) => setData({ ...data, email: e.target.value })}
                className="input-comic w-full"
                placeholder="you@example.com"
              />
            </div>

            <div>
              <label className="block font-comic mb-2">Password</label>
              <input
                type="password"
                value={data.password}
                onChange={(e) => setData({ ...data, password: e.target.value })}
                className="input-comic w-full"
                placeholder="At least 6 characters"
                minLength={6}
              />
            </div>

            <div className="flex justify-end">
              <button
                onClick={() => handleNext('dream-role')}
                className="btn-comic flex items-center gap-2"
              >
                Next <ChevronRight size={20} />
              </button>
            </div>
          </div>
        )}

        {/* Step 2: Dream Role */}
        {step === 'dream-role' && (
          <div className="comic-panel p-8 space-y-6">
            <h2 className="font-comic text-2xl">What's Your Dream Role?</h2>
            <p className="text-ink-light">We'll create a personalized learning roadmap based on your goal</p>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {DREAM_ROLES.map((role) => (
                <button
                  key={role.id}
                  onClick={() => setData({ ...data, dreamRole: role.id })}
                  className={`p-4 border-3 rounded-lg text-left transition-all ${
                    data.dreamRole === role.id
                      ? 'border-cobalt bg-cobalt/10 shadow-comic'
                      : 'border-gray-300 hover:border-cobalt'
                  }`}
                >
                  <div className="flex items-start gap-3">
                    <span className="text-2xl">{role.icon}</span>
                    <div>
                      <h3 className="font-comic font-bold">{role.label}</h3>
                      <p className="text-xs text-ink-light">{role.desc}</p>
                    </div>
                    {data.dreamRole === role.id && (
                      <CheckCircle size={20} className="text-green-600 ml-auto flex-shrink-0 mt-1" />
                    )}
                  </div>
                </button>
              ))}
            </div>

            <div className="flex justify-between pt-4">
              <button
                onClick={handlePrevious}
                className="btn-comic-secondary flex items-center gap-2"
              >
                <ChevronLeft size={20} /> Back
              </button>
              <button
                onClick={() => handleNext('leetcode')}
                className="btn-comic flex items-center gap-2"
              >
                Next <ChevronRight size={20} />
              </button>
            </div>
          </div>
        )}

        {/* Step 3: LeetCode Connection */}
        {step === 'leetcode' && (
          <div className="comic-panel p-8 space-y-6">
            <h2 className="font-comic text-2xl">Connect LeetCode (Optional)</h2>
            <p className="text-ink-light">
              Connect your public LeetCode profile to get instant analysis and personalized recommendations
            </p>

            <div>
              <label className="block font-comic mb-2 flex items-center gap-2">
                <span>LeetCode Username</span>
                {leetcodeConnected && <CheckCircle size={16} className="text-green-600" />}
              </label>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={data.leetcodeUsername}
                  onChange={(e) => {
                    setData({ ...data, leetcodeUsername: e.target.value })
                    setLeetcodeConnected(false)
                  }}
                  className="input-comic flex-1"
                  placeholder="e.g., swathi9633"
                />
                <button
                  onClick={validateLeetcodeUsername}
                  disabled={loading || !data.leetcodeUsername.trim()}
                  className="btn-comic-secondary disabled:opacity-50 flex items-center gap-2"
                >
                  {loading ? <Loader size={16} className="animate-spin" /> : 'Verify'}
                </button>
              </div>
              <p className="text-xs text-ink-light mt-2">
                Your profile must be public. We only read public data, never ask for password.
              </p>
            </div>

            {leetcodeConnected && (
              <div className="p-4 bg-green-100 border-2 border-green-600 rounded-lg">
                <p className="text-green-700 font-bold flex items-center gap-2">
                  <CheckCircle size={20} />
                  LeetCode username verified! We'll analyze your profile after signup.
                </p>
              </div>
            )}

            <div className="flex justify-between pt-4">
              <button
                onClick={handlePrevious}
                className="btn-comic-secondary flex items-center gap-2"
              >
                <ChevronLeft size={20} /> Back
              </button>
              <button
                onClick={() => handleNext('review')}
                className="btn-comic flex items-center gap-2"
              >
                Next <ChevronRight size={20} />
              </button>
            </div>
          </div>
        )}

        {/* Step 4: Review & Complete */}
        {step === 'review' && (
          <div className="comic-panel p-8 space-y-6">
            <h2 className="font-comic text-2xl">Review Your Profile</h2>

            <div className="space-y-4">
              {/* Basic Info */}
              <div className="p-4 bg-blue-100 border-2 border-blue-600 rounded-lg">
                <h3 className="font-comic font-bold mb-2">Basic Information</h3>
                <div className="space-y-1 text-sm">
                  <p><strong>Name:</strong> {data.fullName}</p>
                  <p><strong>Student ID:</strong> {data.studentId}</p>
                  <p><strong>Email:</strong> {data.email}</p>
                </div>
              </div>

              {/* Dream Role */}
              <div className="p-4 bg-purple-100 border-2 border-purple-600 rounded-lg">
                <h3 className="font-comic font-bold mb-2">Dream Role</h3>
                <div className="flex items-center gap-2">
                  <span className="text-2xl">
                    {DREAM_ROLES.find(r => r.id === data.dreamRole)?.icon}
                  </span>
                  <span className="font-bold">
                    {DREAM_ROLES.find(r => r.id === data.dreamRole)?.label}
                  </span>
                </div>
                <p className="text-xs text-ink-light mt-2">
                  We'll create a personalized roadmap to help you reach this goal
                </p>
              </div>

              {/* LeetCode */}
              <div className={`p-4 border-2 rounded-lg ${
                leetcodeConnected
                  ? 'bg-green-100 border-green-600'
                  : 'bg-gray-100 border-gray-400'
              }`}>
                <h3 className="font-comic font-bold mb-2">LeetCode Profile</h3>
                {data.leetcodeUsername ? (
                  <div className="space-y-1 text-sm">
                    <p className="flex items-center gap-2">
                      <strong>Username:</strong> @{data.leetcodeUsername}
                      {leetcodeConnected && <CheckCircle size={16} className="text-green-600" />}
                    </p>
                    <p className="text-xs text-ink-light">
                      {leetcodeConnected
                        ? 'Profile verified - we\'ll analyze it after signup'
                        : 'Please verify your profile above'}
                    </p>
                  </div>
                ) : (
                  <p className="text-sm text-ink-light">Not provided - you can add it later</p>
                )}
              </div>
            </div>

            <div className="p-4 bg-cobalt/10 border-2 border-cobalt rounded-lg text-sm">
              <p className="text-ink">
                By signing up, you agree to our Terms of Service. We'll generate a personalized learning roadmap
                for <strong>{DREAM_ROLES.find(r => r.id === data.dreamRole)?.label}</strong> based on your coding profile.
              </p>
            </div>

            <div className="flex justify-between pt-4">
              <button
                onClick={handlePrevious}
                className="btn-comic-secondary flex items-center gap-2"
              >
                <ChevronLeft size={20} /> Back
              </button>
              <button
                onClick={handleSignUp}
                disabled={loading}
                className="btn-comic flex items-center gap-2 disabled:opacity-50"
              >
                {loading ? (
                  <>
                    <Loader size={20} className="animate-spin" /> Creating Account...
                  </>
                ) : (
                  <>
                    Create Account <ChevronRight size={20} />
                  </>
                )}
              </button>
            </div>
          </div>
        )}

        {/* Sign In Link */}
        <p className="text-center mt-8 text-ink-light">
          Already have an account?{' '}
          <Link to="/signin" className="text-cobalt font-comic font-bold hover:underline">
            Sign In
          </Link>
        </p>
      </div>
    </div>
  )
}
