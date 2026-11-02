import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '@/services/api'
import { CheckCircle } from 'lucide-react'

export default function Onboarding() {
  const navigate = useNavigate()
  const [step, setStep] = useState(1)
  const [loading, setLoading] = useState(false)
  const [formData, setFormData] = useState({
    college_name: '',
    degree: '',
    branch: '',
    semester: 1,
    year: 1,
    explanation_style: 'balanced',
    learning_pace: 'medium',
    career_goal: ''
  })

  const handleSubmit = async () => {
    setLoading(true)
    try {
      await api.updateProfile(formData)
      await api.completeOnboarding()
      navigate('/dashboard')
    } catch (error) {
      console.error('Onboarding failed:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-paper-dark paper-grain flex items-center justify-center px-4">
      <div className="w-full max-w-2xl">
        <div className="text-center mb-8">
          <h1 className="font-comic text-4xl mb-2">Welcome to Mentora AI! 🎓</h1>
          <p className="text-ink-light">Let's personalize your learning experience</p>
        </div>

        <div className="comic-panel p-8">
          {step === 1 && (
            <div className="space-y-4">
              <h2 className="font-comic text-2xl mb-4">Academic Information</h2>
              
              <div>
                <label className="block font-medium mb-2">College/University</label>
                <input
                  type="text"
                  value={formData.college_name}
                  onChange={(e) => setFormData({...formData, college_name: e.target.value})}
                  className="input-comic"
                  placeholder="Enter your institution name"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block font-medium mb-2">Degree</label>
                  <select
                    value={formData.degree}
                    onChange={(e) => setFormData({...formData, degree: e.target.value})}
                    className="input-comic"
                  >
                    <option value="">Select</option>
                    <option value="B.Tech">B.Tech</option>
                    <option value="B.Sc">B.Sc</option>
                    <option value="BCA">BCA</option>
                    <option value="M.Tech">M.Tech</option>
                  </select>
                </div>

                <div>
                  <label className="block font-medium mb-2">Branch</label>
                  <input
                    type="text"
                    value={formData.branch}
                    onChange={(e) => setFormData({...formData, branch: e.target.value})}
                    className="input-comic"
                    placeholder="e.g., CSE"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block font-medium mb-2">Semester</label>
                  <input
                    type="number"
                    min="1"
                    max="8"
                    value={formData.semester}
                    onChange={(e) => setFormData({...formData, semester: parseInt(e.target.value)})}
                    className="input-comic"
                  />
                </div>

                <div>
                  <label className="block font-medium mb-2">Year</label>
                  <input
                    type="number"
                    min="1"
                    max="4"
                    value={formData.year}
                    onChange={(e) => setFormData({...formData, year: parseInt(e.target.value)})}
                    className="input-comic"
                  />
                </div>
              </div>

              <button onClick={() => setStep(2)} className="w-full btn-comic mt-6">
                Continue
              </button>
            </div>
          )}

          {step === 2 && (
            <div className="space-y-4">
              <h2 className="font-comic text-2xl mb-4">Learning Preferences</h2>

              <div>
                <label className="block font-medium mb-2">Explanation Style</label>
                <div className="grid grid-cols-2 gap-3">
                  {['simple', 'balanced', 'detailed', 'visual'].map(style => (
                    <button
                      key={style}
                      onClick={() => setFormData({...formData, explanation_style: style})}
                      className={`p-4 border-2 border-ink rounded-lg font-medium ${
                        formData.explanation_style === style ? 'bg-cobalt text-white' : 'bg-paper'
                      }`}
                    >
                      {style.charAt(0).toUpperCase() + style.slice(1)}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="block font-medium mb-2">Learning Pace</label>
                <div className="grid grid-cols-3 gap-3">
                  {['slow', 'medium', 'fast'].map(pace => (
                    <button
                      key={pace}
                      onClick={() => setFormData({...formData, learning_pace: pace})}
                      className={`p-4 border-2 border-ink rounded-lg font-medium ${
                        formData.learning_pace === pace ? 'bg-cobalt text-white' : 'bg-paper'
                      }`}
                    >
                      {pace.charAt(0).toUpperCase() + pace.slice(1)}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="block font-medium mb-2">Career Goal (Optional)</label>
                <input
                  type="text"
                  value={formData.career_goal}
                  onChange={(e) => setFormData({...formData, career_goal: e.target.value})}
                  className="input-comic"
                  placeholder="e.g., Software Engineer, Data Scientist"
                />
              </div>

              <div className="flex gap-3 mt-6">
                <button onClick={() => setStep(1)} className="btn-comic-secondary flex-1">
                  Back
                </button>
                <button 
                  onClick={handleSubmit} 
                  disabled={loading}
                  className="btn-comic flex-1"
                >
                  {loading ? 'Saving...' : 'Complete Setup'}
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
