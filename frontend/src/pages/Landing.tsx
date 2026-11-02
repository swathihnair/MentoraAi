import { Link } from 'react-router-dom'
import { BookOpen, Brain, GraduationCap, Code } from 'lucide-react'

export default function Landing() {
  return (
    <div className="min-h-screen bg-paper paper-grain">
      <div className="max-w-7xl mx-auto px-4 py-12">
        <header className="flex justify-between items-center mb-16">
          <div className="flex items-center gap-2">
            <div className="w-12 h-12 bg-cobalt border-3 border-ink rounded-lg flex items-center justify-center">
              <BookOpen className="text-paper" size={28} />
            </div>
            <span className="font-comic text-3xl">Mentora AI</span>
          </div>
          
          <div className="flex gap-3">
            <Link to="/signin" className="btn-comic-secondary">Sign In</Link>
            <Link to="/signup" className="btn-comic">Get Started</Link>
          </div>
        </header>

        <div className="text-center mb-16">
          <h1 className="font-comic text-6xl mb-6">
            Your learning journey,<br />
            <span className="text-cobalt">drawn your way</span>
          </h1>
          <p className="text-xl text-ink-light mb-8">
            AI-powered platform for smarter studying, better grades, and career success
          </p>
          <Link to="/signup" className="btn-comic text-lg px-8 py-4 inline-block">
            Start Learning Free
          </Link>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[
            { icon: Brain, title: 'AI Tutor', desc: 'Personalized learning' },
            { icon: BookOpen, title: 'Study Hub', desc: 'Smart resources' },
            { icon: GraduationCap, title: 'Academics', desc: 'Track progress' },
            { icon: Code, title: 'Career', desc: 'Job-ready skills' }
          ].map((item) => {
            const Icon = item.icon
            return (
              <div key={item.title} className="comic-panel p-6 text-center">
                <div className="w-16 h-16 bg-teal border-2 border-ink rounded-full flex items-center justify-center mx-auto mb-4">
                  <Icon className="text-paper" size={28} />
                </div>
                <h3 className="font-bold text-lg mb-2">{item.title}</h3>
                <p className="text-ink-light">{item.desc}</p>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
