import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { BookOpen, Calendar, Code, TrendingUp, Target, Flame } from 'lucide-react'

export default function Dashboard() {
  const [stats, setStats] = useState({
    study_streak: 0,
    total_study_hours: 0,
    upcoming_exams: 0,
    pending_assignments: 0
  })

  const quickActions = [
    { title: 'Ask AI Tutor', path: '/tutor', icon: BookOpen, color: 'bg-cobalt' },
    { title: 'Study Materials', path: '/study-hub', icon: BookOpen, color: 'bg-teal' },
    { title: 'View Planner', path: '/planner', icon: Calendar, color: 'bg-mustard' },
    { title: 'Practice Coding', path: '/leetcode-analysis', icon: Code, color: 'bg-tomato' }
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="comic-panel p-6 bg-gradient-to-r from-cobalt/10 to-teal/10">
        <h1 className="font-comic text-4xl mb-2">Welcome Back! 👋</h1>
        <p className="text-ink-light">Ready to continue your learning journey?</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="comic-panel-sm p-4">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 bg-tomato border-2 border-ink rounded-full flex items-center justify-center">
              <Flame className="text-paper" size={24} />
            </div>
            <div>
              <p className="text-sm text-ink-light">Study Streak</p>
              <p className="text-2xl font-bold">{stats.study_streak} days</p>
            </div>
          </div>
        </div>

        <div className="comic-panel-sm p-4">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 bg-cobalt border-2 border-ink rounded-full flex items-center justify-center">
              <Target className="text-paper" size={24} />
            </div>
            <div>
              <p className="text-sm text-ink-light">Study Hours</p>
              <p className="text-2xl font-bold">{stats.total_study_hours}h</p>
            </div>
          </div>
        </div>

        <div className="comic-panel-sm p-4">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 bg-teal border-2 border-ink rounded-full flex items-center justify-center">
              <Calendar className="text-paper" size={24} />
            </div>
            <div>
              <p className="text-sm text-ink-light">Upcoming Exams</p>
              <p className="text-2xl font-bold">{stats.upcoming_exams}</p>
            </div>
          </div>
        </div>

        <div className="comic-panel-sm p-4">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 bg-mustard border-2 border-ink rounded-full flex items-center justify-center">
              <TrendingUp className="text-ink" size={24} />
            </div>
            <div>
              <p className="text-sm text-ink-light">Assignments</p>
              <p className="text-2xl font-bold">{stats.pending_assignments}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div>
        <h2 className="font-comic text-2xl mb-4">Quick Actions</h2>
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
          {quickActions.map((action) => {
            const Icon = action.icon
            return (
              <Link
                key={action.path}
                to={action.path}
                className="comic-panel p-6 hover:shadow-comic-lg transition-shadow text-center group"
              >
                <div className={`w-16 h-16 ${action.color} border-2 border-ink rounded-lg flex items-center justify-center mx-auto mb-3 group-hover:scale-110 transition-transform`}>
                  <Icon className="text-paper" size={28} />
                </div>
                <h3 className="font-bold">{action.title}</h3>
              </Link>
            )
          })}
        </div>
      </div>

      {/* Today's Schedule */}
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="comic-panel p-6">
          <h2 className="font-comic text-2xl mb-4">Today's Schedule</h2>
          <div className="space-y-3">
            <p className="text-ink-light text-center py-8">
              No study sessions scheduled for today.
              <br />
              <Link to="/planner" className="text-cobalt font-medium hover:underline">
                Create a study plan
              </Link>
            </p>
          </div>
        </div>

        <div className="comic-panel p-6">
          <h2 className="font-comic text-2xl mb-4">Recent Activity</h2>
          <div className="space-y-3">
            <p className="text-ink-light text-center py-8">
              Start learning to see your activity here
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
