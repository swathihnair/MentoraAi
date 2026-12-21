import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from './context/AuthContext'
import Landing from './pages/Landing'
import SignUpEnhanced from './pages/SignUpEnhanced'
import SignIn from './pages/SignIn'
import Onboarding from './pages/Onboarding'
import Dashboard from './pages/Dashboard'
import AITutor from './pages/AITutor'
import StudyHub from './pages/StudyHub'
import AcademicIntelligence from './pages/AcademicIntelligence'
import StudyPlanner from './pages/StudyPlanner'
import CareerHub from './pages/CareerHub'
import ATSAnalyzer from './pages/ATSAnalyzer'
import LeetCodeAnalysis from './pages/LeetCodeAnalysis'
import CareerReadiness from './pages/CareerReadiness'
import Profile from './pages/Profile'
import Settings from './pages/Settings'
import Layout from './components/Layout'

function App() {
  const { user, loading } = useAuth()

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-paper">
        <div className="text-center">
          <div className="animate-spin h-16 w-16 border-4 border-cobalt border-t-transparent rounded-full mx-auto mb-4"></div>
          <p className="text-ink font-bold">Loading Mentora AI...</p>
        </div>
      </div>
    )
  }

  return (
    <Routes>
      {/* Public routes */}
      <Route path="/" element={!user ? <Landing /> : <Navigate to="/dashboard" />} />
      <Route path="/signup" element={!user ? <SignUpEnhanced /> : <Navigate to="/dashboard" />} />
      <Route path="/signin" element={!user ? <SignIn /> : <Navigate to="/dashboard" />} />
      
      {/* Protected routes */}
      <Route path="/onboarding" element={user ? <Onboarding /> : <Navigate to="/signin" />} />
      
      <Route element={user ? <Layout /> : <Navigate to="/signin" />}>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/tutor" element={<AITutor />} />
        <Route path="/study-hub" element={<StudyHub />} />
        <Route path="/academics" element={<AcademicIntelligence />} />
        <Route path="/planner" element={<StudyPlanner />} />
        <Route path="/career" element={<CareerHub />} />
        <Route path="/ats-analyzer" element={<ATSAnalyzer />} />
        <Route path="/leetcode-analysis" element={<LeetCodeAnalysis />} />
        <Route path="/career-readiness" element={<CareerReadiness />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/settings" element={<Settings />} />
      </Route>
      
      {/* Catch all */}
      <Route path="*" element={<Navigate to="/" />} />
    </Routes>
  )
}

export default App
