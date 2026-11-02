import { Code } from 'lucide-react'

export default function CodingWorkspace() {
  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
          <Code size={40} className="text-tomato" />
          Coding Workspace
        </h1>
        <p className="text-ink-light">Track coding practice and improve your skills</p>
      </div>

      <div className="comic-panel p-8 text-center">
        <p className="text-lg text-ink-light mb-4">Coding Workspace module coming soon</p>
        <p className="text-ink-light">Track LeetCode progress, get AI code review, and debugging help</p>
      </div>
    </div>
  )
}
