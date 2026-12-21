import { useState } from 'react'
import { Briefcase, Plus, Trash2, Award, TrendingUp, Code, Github, Code2, Target, ArrowRight, CheckCircle2 } from 'lucide-react'
import { Link } from 'react-router-dom'

interface Certificate {
  id: string
  name: string
  issuing_organization: string
  issue_date: string
  expiry_date?: string
  category: string
}

interface Interview {
  id: string
  interview_type: 'technical' | 'hr' | 'behavioral'
  company_name: string
  position_title: string
  interview_date: string
  duration_minutes: number
  rating: number
  feedback: string
}

interface CareerRecommendation {
  id: string
  recommendation_type: 'job' | 'internship' | 'certification' | 'company'
  title: string
  description: string
  relevance_score: number
  company_name?: string
  status: 'new' | 'viewed' | 'saved' | 'applied'
}

export default function CareerHub() {
  const [certificates, setCertificates] = useState<Certificate[]>([
    {
      id: '1',
      name: 'AWS Certified Solutions Architect',
      issuing_organization: 'Amazon',
      issue_date: '2024-01-15',
      expiry_date: '2026-01-15',
      category: 'Cloud'
    },
    {
      id: '2',
      name: 'React Developer Certification',
      issuing_organization: 'freeCodeCamp',
      issue_date: '2023-06-20',
      category: 'Frontend'
    }
  ])

  const [interviews, setInterviews] = useState<Interview[]>([
    {
      id: '1',
      interview_type: 'technical',
      company_name: 'Google',
      position_title: 'Software Engineer',
      interview_date: '2024-02-20',
      duration_minutes: 60,
      rating: 4,
      feedback: 'Good problem-solving approach'
    },
    {
      id: '2',
      interview_type: 'hr',
      company_name: 'Microsoft',
      position_title: 'Senior Developer',
      interview_date: '2024-01-15',
      duration_minutes: 45,
      rating: 5,
      feedback: 'Excellent communication skills'
    }
  ])

  const [recommendations, setRecommendations] = useState<CareerRecommendation[]>([
    {
      id: '1',
      recommendation_type: 'job',
      title: 'Senior Software Engineer at Meta',
      description: 'Seeking experienced React developer with 5+ years experience',
      relevance_score: 92,
      company_name: 'Meta',
      status: 'new'
    },
    {
      id: '2',
      recommendation_type: 'internship',
      title: 'Summer Internship - Data Science at Stripe',
      description: 'Perfect for building ML and data pipeline skills',
      relevance_score: 85,
      company_name: 'Stripe',
      status: 'new'
    },
    {
      id: '3',
      recommendation_type: 'certification',
      title: 'Machine Learning Specialization (Coursera)',
      description: 'Fill skill gap in ML algorithms and model deployment',
      relevance_score: 78,
      status: 'viewed'
    }
  ])

  const [activeTab, setActiveTab] = useState<'certificates' | 'interviews' | 'recommendations' | 'readiness'>('certificates')
  const [showCertForm, setShowCertForm] = useState(false)
  const [showInterviewForm, setShowInterviewForm] = useState(false)

  const [newCert, setNewCert] = useState({
    name: '',
    issuing_organization: '',
    issue_date: '',
    expiry_date: '',
    category: 'General'
  })

  const [newInterview, setNewInterview] = useState({
    interview_type: 'technical' as const,
    company_name: '',
    position_title: '',
    interview_date: '',
    duration_minutes: 60,
    rating: 3,
    feedback: ''
  })

  const skillGapAnalysis = {
    target_role: 'Senior Software Engineer',
    acquired_skills: ['Python', 'JavaScript', 'SQL', 'Git'],
    missing_skills: ['Kubernetes', 'Go', 'System Design'],
    readiness_score: 72
  }

  const placementReadiness = {
    overall_score: 78,
    skills_score: 25,
    certificates_score: 20,
    resume_score: 20,
    interview_practice_score: 13,
    next_steps: ['Practice technical interviews', 'Improve system design skills', 'Target specific companies']
  }

  const handleAddCertificate = () => {
    if (newCert.name && newCert.issuing_organization) {
      setCertificates([
        ...certificates,
        {
          id: Date.now().toString(),
          ...newCert
        }
      ])
      setNewCert({
        name: '',
        issuing_organization: '',
        issue_date: '',
        expiry_date: '',
        category: 'General'
      })
      setShowCertForm(false)
    }
  }

  const handleAddInterview = () => {
    if (newInterview.company_name && newInterview.position_title) {
      setInterviews([
        ...interviews,
        {
          id: Date.now().toString(),
          ...newInterview
        }
      ])
      setNewInterview({
        interview_type: 'technical',
        company_name: '',
        position_title: '',
        interview_date: '',
        duration_minutes: 60,
        rating: 3,
        feedback: ''
      })
      setShowInterviewForm(false)
    }
  }

  const handleDeleteCert = (id: string) => {
    setCertificates(certificates.filter(c => c.id !== id))
  }

  const handleDeleteInterview = (id: string) => {
    setInterviews(interviews.filter(i => i.id !== id))
  }

  const handleUpdateRecommendationStatus = (id: string, status: string) => {
    setRecommendations(recommendations.map(r =>
      r.id === id ? { ...r, status: status as any } : r
    ))
  }

  const interviewTypeColor = (type: string) => {
    switch(type) {
      case 'technical': return 'bg-blue-100 text-blue-800'
      case 'hr': return 'bg-purple-100 text-purple-800'
      case 'behavioral': return 'bg-pink-100 text-pink-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const recommendationColor = (type: string) => {
    switch(type) {
      case 'job': return 'bg-green-100 border-green-500'
      case 'internship': return 'bg-blue-100 border-blue-500'
      case 'certification': return 'bg-yellow-100 border-yellow-500'
      case 'company': return 'bg-purple-100 border-purple-500'
      default: return 'bg-gray-100'
    }
  }

  const getRatingStars = (rating: number) => {
    return '⭐'.repeat(rating) + '☆'.repeat(5 - rating)
  }

  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
          <Briefcase size={40} className="text-teal" />
          Career Hub
        </h1>
        <p className="text-ink-light">Manage certificates, interviews, and career growth</p>
      </div>

      {/* LeetCode Analysis Quick Link */}
      <Link to="/leetcode-analysis" className="block">
        <div className="comic-panel p-6 bg-gradient-to-r from-green-50 to-blue-50 hover:shadow-comic transition-all border-2 border-cobalt">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-16 h-16 bg-cobalt rounded-lg flex items-center justify-center">
                <Code size={32} className="text-paper" />
              </div>
              <div>
                <h3 className="font-comic text-2xl text-cobalt mb-1">LeetCode Profile Analyzer</h3>
                <p className="text-ink-light">Get AI-powered insights on your coding performance and personalized roadmap</p>
              </div>
            </div>
            <div className="flex items-center gap-2 px-4 py-2 bg-cobalt text-paper rounded-lg font-comic">
              Analyze Now →
            </div>
          </div>
        </div>
      </Link>

      {/* Career Readiness Quick Link */}
      <Link to="/career-readiness" className="block">
        <div className="comic-panel p-6 bg-gradient-to-r from-tomato/10 to-mustard/10 hover:shadow-comic transition-all border-2 border-tomato">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-16 h-16 bg-tomato rounded-lg flex items-center justify-center">
                <TrendingUp size={32} className="text-paper" />
              </div>
              <div>
                <h3 className="font-comic text-2xl text-tomato mb-1">Career Readiness Assessment</h3>
                <p className="text-ink-light">Analyze LeetCode + GitHub profiles for job readiness and get personalized roadmap</p>
              </div>
            </div>
            <div className="flex items-center gap-2 px-4 py-2 bg-tomato text-paper rounded-lg font-comic">
              Check Readiness →
            </div>
          </div>
        </div>
      </Link>

      {/* Tab Navigation */}
      <div className="flex gap-2 border-b-4 border-ink overflow-x-auto">
        {(['certificates', 'interviews', 'recommendations', 'readiness'] as const).map(tab => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-3 font-comic text-lg uppercase transition-all whitespace-nowrap ${
              activeTab === tab
                ? 'bg-teal text-paper shadow-comic'
                : 'text-ink hover:bg-paper'
            }`}
          >
            {tab === 'certificates' && 'Certificates'}
            {tab === 'interviews' && 'Interviews'}
            {tab === 'recommendations' && 'Opportunities'}
            {tab === 'readiness' && 'Readiness'}
          </button>
        ))}
      </div>

      {/* Certificates Tab */}
      {activeTab === 'certificates' && (
        <div className="space-y-4">
          <button
            onClick={() => setShowCertForm(!showCertForm)}
            className="comic-panel p-3 flex items-center gap-2 bg-mustard text-ink font-comic hover:shadow-comic transition-all"
          >
            <Plus size={20} />
            Add Certificate
          </button>

          {showCertForm && (
            <div className="comic-panel p-6 space-y-4 bg-paper-light">
              <input
                type="text"
                placeholder="Certificate name"
                value={newCert.name}
                onChange={e => setNewCert({...newCert, name: e.target.value})}
                className="w-full p-2 border-2 border-ink rounded"
              />
              <input
                type="text"
                placeholder="Issuing organization"
                value={newCert.issuing_organization}
                onChange={e => setNewCert({...newCert, issuing_organization: e.target.value})}
                className="w-full p-2 border-2 border-ink rounded"
              />
              <input
                type="date"
                placeholder="Issue date"
                value={newCert.issue_date}
                onChange={e => setNewCert({...newCert, issue_date: e.target.value})}
                className="w-full p-2 border-2 border-ink rounded"
              />
              <input
                type="date"
                placeholder="Expiry date (optional)"
                value={newCert.expiry_date}
                onChange={e => setNewCert({...newCert, expiry_date: e.target.value})}
                className="w-full p-2 border-2 border-ink rounded"
              />
              <select
                value={newCert.category}
                onChange={e => setNewCert({...newCert, category: e.target.value})}
                className="w-full p-2 border-2 border-ink rounded"
              >
                <option value="General">General</option>
                <option value="Cloud">Cloud</option>
                <option value="Frontend">Frontend</option>
                <option value="Backend">Backend</option>
                <option value="DevOps">DevOps</option>
                <option value="Data Science">Data Science</option>
              </select>
              <div className="flex gap-2">
                <button
                  onClick={handleAddCertificate}
                  className="flex-1 p-2 bg-teal text-paper font-comic rounded hover:shadow-comic"
                >
                  Save
                </button>
                <button
                  onClick={() => setShowCertForm(false)}
                  className="flex-1 p-2 bg-gray-400 text-paper font-comic rounded"
                >
                  Cancel
                </button>
              </div>
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {certificates.map(cert => (
              <div key={cert.id} className="comic-panel p-4 border-2 border-teal bg-yellow-50">
                <div className="flex justify-between items-start mb-2">
                  <div className="flex gap-2 items-start">
                    <Award className="text-teal mt-1" size={24} />
                    <div>
                      <h3 className="font-comic text-lg">{cert.name}</h3>
                      <p className="text-sm text-ink-light">{cert.issuing_organization}</p>
                    </div>
                  </div>
                  <button
                    onClick={() => handleDeleteCert(cert.id)}
                    className="text-tomato hover:text-red-700"
                  >
                    <Trash2 size={18} />
                  </button>
                </div>
                <div className="text-sm space-y-1 text-ink-light">
                  <p>📅 Issued: {new Date(cert.issue_date).toLocaleDateString()}</p>
                  {cert.expiry_date && (
                    <p>⏰ Expires: {new Date(cert.expiry_date).toLocaleDateString()}</p>
                  )}
                  <p>🏷️ {cert.category}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Interviews Tab */}
      {activeTab === 'interviews' && (
        <div className="space-y-4">
          <button
            onClick={() => setShowInterviewForm(!showInterviewForm)}
            className="comic-panel p-3 flex items-center gap-2 bg-cobalt text-paper font-comic hover:shadow-comic transition-all"
          >
            <Plus size={20} />
            Add Interview
          </button>

          {showInterviewForm && (
            <div className="comic-panel p-6 space-y-4 bg-paper-light">
              <select
                value={newInterview.interview_type}
                onChange={e => setNewInterview({...newInterview, interview_type: e.target.value as any})}
                className="w-full p-2 border-2 border-ink rounded"
              >
                <option value="technical">Technical</option>
                <option value="hr">HR</option>
                <option value="behavioral">Behavioral</option>
              </select>
              <input
                type="text"
                placeholder="Company name"
                value={newInterview.company_name}
                onChange={e => setNewInterview({...newInterview, company_name: e.target.value})}
                className="w-full p-2 border-2 border-ink rounded"
              />
              <input
                type="text"
                placeholder="Position title"
                value={newInterview.position_title}
                onChange={e => setNewInterview({...newInterview, position_title: e.target.value})}
                className="w-full p-2 border-2 border-ink rounded"
              />
              <input
                type="date"
                value={newInterview.interview_date}
                onChange={e => setNewInterview({...newInterview, interview_date: e.target.value})}
                className="w-full p-2 border-2 border-ink rounded"
              />
              <input
                type="number"
                placeholder="Duration (minutes)"
                value={newInterview.duration_minutes}
                onChange={e => setNewInterview({...newInterview, duration_minutes: parseInt(e.target.value) || 0})}
                className="w-full p-2 border-2 border-ink rounded"
              />
              <div>
                <label className="block text-sm font-comic mb-2">Rating: {newInterview.rating}/5</label>
                <input
                  type="range"
                  min="1"
                  max="5"
                  value={newInterview.rating}
                  onChange={e => setNewInterview({...newInterview, rating: parseInt(e.target.value)})}
                  className="w-full"
                />
              </div>
              <textarea
                placeholder="Feedback and notes"
                value={newInterview.feedback}
                onChange={e => setNewInterview({...newInterview, feedback: e.target.value})}
                className="w-full p-2 border-2 border-ink rounded"
                rows={3}
              />
              <div className="flex gap-2">
                <button
                  onClick={handleAddInterview}
                  className="flex-1 p-2 bg-cobalt text-paper font-comic rounded hover:shadow-comic"
                >
                  Save
                </button>
                <button
                  onClick={() => setShowInterviewForm(false)}
                  className="flex-1 p-2 bg-gray-400 text-paper font-comic rounded"
                >
                  Cancel
                </button>
              </div>
            </div>
          )}

          <div className="space-y-3">
            {interviews.map(interview => (
              <div key={interview.id} className="comic-panel p-4 border-2 border-ink">
                <div className="flex justify-between items-start mb-2">
                  <div>
                    <h3 className="font-comic text-lg">{interview.company_name} - {interview.position_title}</h3>
                    <p className={`text-sm px-2 py-1 rounded w-fit font-bold ${interviewTypeColor(interview.interview_type)}`}>
                      {interview.interview_type.toUpperCase()}
                    </p>
                  </div>
                  <button
                    onClick={() => handleDeleteInterview(interview.id)}
                    className="text-tomato hover:text-red-700"
                  >
                    <Trash2 size={18} />
                  </button>
                </div>
                <p className="text-sm text-ink-light mb-2">📅 {new Date(interview.interview_date).toLocaleDateString()} • ⏱️ {interview.duration_minutes} min</p>
                <p className="text-lg font-bold mb-2">{getRatingStars(interview.rating)}</p>
                {interview.feedback && (
                  <p className="text-sm italic">💭 {interview.feedback}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recommendations Tab */}
      {activeTab === 'recommendations' && (
        <div className="space-y-4">
          {recommendations.length === 0 ? (
            <div className="comic-panel p-8 text-center">
              <p className="text-ink-light">No recommendations yet</p>
            </div>
          ) : (
            recommendations.map(rec => (
              <div
                key={rec.id}
                className={`comic-panel p-6 border-2 border-l-4 ${recommendationColor(rec.recommendation_type)}`}
              >
                <div className="flex justify-between items-start mb-3">
                  <div className="flex-1">
                    <h3 className="font-comic text-lg">{rec.title}</h3>
                    {rec.company_name && (
                      <p className="text-sm text-ink-light">🏢 {rec.company_name}</p>
                    )}
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-comic">Match Score</p>
                    <p className="text-3xl font-bold text-teal">{rec.relevance_score}%</p>
                  </div>
                </div>
                {rec.description && (
                  <p className="text-sm mb-3">{rec.description}</p>
                )}
                <div className="flex gap-2 flex-wrap">
                  <button
                    onClick={() => handleUpdateRecommendationStatus(rec.id, 'saved')}
                    className={`px-3 py-1 rounded font-comic text-sm ${
                      rec.status === 'saved'
                        ? 'bg-cobalt text-paper'
                        : 'bg-gray-200 text-ink hover:bg-gray-300'
                    }`}
                  >
                    💾 Save
                  </button>
                  <button
                    onClick={() => handleUpdateRecommendationStatus(rec.id, 'applied')}
                    className={`px-3 py-1 rounded font-comic text-sm ${
                      rec.status === 'applied'
                        ? 'bg-green-500 text-paper'
                        : 'bg-gray-200 text-ink hover:bg-gray-300'
                    }`}
                  >
                    📝 Applied
                  </button>
                  <button
                    onClick={() => handleUpdateRecommendationStatus(rec.id, 'dismissed')}
                    className="px-3 py-1 rounded font-comic text-sm bg-gray-200 text-ink hover:bg-gray-300"
                  >
                    ✕ Dismiss
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      )}

      {/* Readiness Tab */}
      {activeTab === 'readiness' && (
        <div className="space-y-6">
          {/* Redirect to Career Readiness Assessment */}
          <div className="comic-panel p-8 text-center bg-gradient-to-r from-tomato/10 to-mustard/10">
            <TrendingUp className="w-20 h-20 mx-auto mb-4 text-tomato" />
            <h2 className="font-comic text-3xl mb-3">Career Readiness Assessment</h2>
            <p className="text-ink-light mb-6 max-w-2xl mx-auto">
              Get a comprehensive analysis of your job readiness by combining your LeetCode coding skills and GitHub project portfolio.
              Receive personalized recommendations tailored to your dream role.
            </p>
            
            <Link to="/career-readiness" className="btn-primary btn-lg inline-flex items-center gap-2">
              <TrendingUp size={24} />
              Go to Career Readiness Assessment
              <ArrowRight size={20} />
            </Link>
          </div>

          {/* Quick Preview */}
          <div className="grid md:grid-cols-3 gap-4">
            <div className="comic-panel p-6 text-center">
              <Code2 className="w-12 h-12 mx-auto mb-3 text-teal" />
              <h3 className="font-bold mb-2">LeetCode Analysis</h3>
              <p className="text-sm text-ink-light">
                Evaluate your problem-solving skills and DSA topic coverage
              </p>
            </div>
            
            <div className="comic-panel p-6 text-center">
              <Github className="w-12 h-12 mx-auto mb-3 text-mustard" />
              <h3 className="font-bold mb-2">GitHub Analysis</h3>
              <p className="text-sm text-ink-light">
                Assess your projects, language proficiency, and contribution patterns
              </p>
            </div>
            
            <div className="comic-panel p-6 text-center">
              <Target className="w-12 h-12 mx-auto mb-3 text-tomato" />
              <h3 className="font-bold mb-2">Personalized Roadmap</h3>
              <p className="text-sm text-ink-light">
                Get actionable steps to improve and reach your career goals
              </p>
            </div>
          </div>

          {/* Features List */}
          <div className="comic-panel p-6">
            <h3 className="font-comic text-xl mb-4">What You'll Get:</h3>
            <div className="grid md:grid-cols-2 gap-3">
              <div className="flex items-start gap-3">
                <CheckCircle2 className="text-green-600 flex-shrink-0 mt-1" size={20} />
                <div>
                  <p className="font-bold">Overall Readiness Score</p>
                  <p className="text-sm text-ink-light">0-100 score based on your dream role</p>
                </div>
              </div>
              
              <div className="flex items-start gap-3">
                <CheckCircle2 className="text-green-600 flex-shrink-0 mt-1" size={20} />
                <div>
                  <p className="font-bold">Role-Specific Analysis</p>
                  <p className="text-sm text-ink-light">Customized for 7+ career roles</p>
                </div>
              </div>
              
              <div className="flex items-start gap-3">
                <CheckCircle2 className="text-green-600 flex-shrink-0 mt-1" size={20} />
                <div>
                  <p className="font-bold">Skill Gap Identification</p>
                  <p className="text-sm text-ink-light">Missing languages and weak DSA topics</p>
                </div>
              </div>
              
              <div className="flex items-start gap-3">
                <CheckCircle2 className="text-green-600 flex-shrink-0 mt-1" size={20} />
                <div>
                  <p className="font-bold">Improvement Roadmap</p>
                  <p className="text-sm text-ink-light">Prioritized actions with timelines</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
