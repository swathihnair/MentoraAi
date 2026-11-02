import { BookOpen } from 'lucide-react'

export default function AITutor() {
  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
          <BookOpen size={40} className="text-cobalt" />
          AI Tutor
        </h1>
        <p className="text-ink-light">Ask questions and get personalized explanations</p>
      </div>

      <div className="comic-panel p-8 text-center">
        <p className="text-lg text-ink-light mb-4">AI Tutor module coming soon</p>
        <p className="text-ink-light">This will include doubt solving, syllabus-aware explanations, and adaptive learning memory</p>
      </div>
    </div>
  )
}
