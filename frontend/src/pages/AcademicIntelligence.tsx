import { TrendingUp } from 'lucide-react'

export default function AcademicIntelligence() {
  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
          <TrendingUp size={40} className="text-mustard" />
          Academic Intelligence
        </h1>
        <p className="text-ink-light">Track attendance, marks, and performance</p>
      </div>

      <div className="comic-panel p-8 text-center">
        <p className="text-lg text-ink-light mb-4">Academic Intelligence module coming soon</p>
        <p className="text-ink-light">Track attendance, manage assessments, and get SGPA predictions</p>
      </div>
    </div>
  )
}
