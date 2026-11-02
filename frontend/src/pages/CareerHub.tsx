import { Briefcase } from 'lucide-react'

export default function CareerHub() {
  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
          <Briefcase size={40} className="text-teal" />
          Career Hub
        </h1>
        <p className="text-ink-light">Resume building, interview prep, and placement readiness</p>
      </div>

      <div className="comic-panel p-8 text-center">
        <p className="text-lg text-ink-light mb-4">Career Hub module coming soon</p>
        <p className="text-ink-light">Build resumes, analyze ATS compatibility, and practice interviews</p>
      </div>
    </div>
  )
}
