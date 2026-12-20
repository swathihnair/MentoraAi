import { Outlet, Link, useLocation } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'
import { 
  BookOpen, Home, GraduationCap, Calendar, Briefcase, Zap,
  User, Settings, Bell, Search, Menu, X, LogOut, Code2
} from 'lucide-react'
import { useState } from 'react'

export default function Layout() {
  const { user, signOut } = useAuth()
  const location = useLocation()
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const navigation = [
    { name: 'Dashboard', path: '/dashboard', icon: Home },
    { name: 'AI Tutor', path: '/tutor', icon: BookOpen },
    { name: 'Study Hub', path: '/study-hub', icon: GraduationCap },
    { name: 'Academics', path: '/academics', icon: GraduationCap },
    { name: 'Study Planner', path: '/planner', icon: Calendar },
    { name: 'Career', path: '/career', icon: Briefcase },
    { name: 'LeetCode', path: '/leetcode-analysis', icon: Code2 },
    { name: 'ATS Analyzer', path: '/ats-analyzer', icon: Zap },
  ]

  return (
    <div className="min-h-screen bg-paper-dark paper-grain">
      {/* Top Bar */}
      <header className="fixed top-0 left-0 right-0 h-16 bg-paper border-b-3 border-ink z-40">
        <div className="h-full px-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="lg:hidden p-2 hover:bg-paper-dark rounded-lg"
            >
              {sidebarOpen ? <X size={24} /> : <Menu size={24} />}
            </button>
            
            <Link to="/dashboard" className="flex items-center gap-2">
              <div className="w-10 h-10 bg-cobalt border-2 border-ink rounded-lg flex items-center justify-center">
                <BookOpen className="text-paper" size={24} />
              </div>
              <span className="font-comic text-2xl hidden sm:inline">Mentora AI</span>
            </Link>
          </div>

          <div className="flex items-center gap-2">
            <button className="p-2 hover:bg-paper-dark rounded-lg relative">
              <Bell size={20} />
              <span className="absolute top-1 right-1 w-2 h-2 bg-tomato rounded-full"></span>
            </button>
            
            <Link to="/profile" className="flex items-center gap-2 p-2 hover:bg-paper-dark rounded-lg">
              <div className="w-8 h-8 bg-mustard border-2 border-ink rounded-full flex items-center justify-center">
                <span className="font-bold text-sm">{user?.full_name?.[0]}</span>
              </div>
              <span className="hidden md:inline font-medium">{user?.full_name}</span>
            </Link>
          </div>
        </div>
      </header>

      {/* Sidebar */}
      <aside className={`
        fixed top-16 left-0 bottom-0 w-64 bg-paper border-r-3 border-ink z-30
        transition-transform duration-300 lg:translate-x-0
        ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}
      `}>
        <nav className="p-4 space-y-2">
          {navigation.map((item) => {
            const Icon = item.icon
            const isActive = location.pathname === item.path
            
            return (
              <Link
                key={item.path}
                to={item.path}
                onClick={() => setSidebarOpen(false)}
                className={`
                  flex items-center gap-3 px-4 py-3 rounded-lg border-2 border-ink
                  font-medium transition-all
                  ${isActive 
                    ? 'bg-cobalt text-white shadow-comic-sm' 
                    : 'bg-paper hover:bg-paper-dark'
                  }
                `}
              >
                <Icon size={20} />
                <span>{item.name}</span>
              </Link>
            )
          })}
          
          <hr className="my-4 border-t-2 border-ink" />
          
          <Link
            to="/settings"
            className="flex items-center gap-3 px-4 py-3 rounded-lg border-2 border-ink bg-paper hover:bg-paper-dark font-medium"
          >
            <Settings size={20} />
            <span>Settings</span>
          </Link>
          
          <button
            onClick={signOut}
            className="w-full flex items-center gap-3 px-4 py-3 rounded-lg border-2 border-ink bg-paper hover:bg-tomato-light hover:text-white font-medium transition-colors"
          >
            <LogOut size={20} />
            <span>Sign Out</span>
          </button>
        </nav>
      </aside>

      {/* Overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-ink/50 z-20 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Main Content */}
      <main className="pt-16 lg:pl-64 min-h-screen">
        <div className="p-6">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
