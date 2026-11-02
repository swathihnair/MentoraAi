import { Calendar } from 'lucide-react'

export default function StudyPlanner() {
  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
          <Calendar size={40} className="text-cobalt" />
          Study Planner
        </h1>
        <p className="text-ink-light">AI-generated study timetables and revision plans</p>
      </div>

      <div className="comic-panel p-8 text-center">
        <p className="text-lg text-ink-light mb-4">Study Planner module coming soon</p>
        <p className="text-ink-light">Create adaptive study schedules and track your progress</p>
      </div>
    </div>
  )
}
