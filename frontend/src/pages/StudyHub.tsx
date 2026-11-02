import { GraduationCap } from 'lucide-react'

export default function StudyHub() {
  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
          <GraduationCap size={40} className="text-teal" />
          Study Hub
        </h1>
        <p className="text-ink-light">Manage notes, documents, flashcards and quizzes</p>
      </div>

      <div className="comic-panel p-8 text-center">
        <p className="text-lg text-ink-light mb-4">Study Hub module coming soon</p>
        <p className="text-ink-light">Upload PDFs, generate flashcards, create quizzes, and search semantically</p>
      </div>
    </div>
  )
}
