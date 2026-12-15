import { useState } from 'react'
import { X, Plus } from 'lucide-react'

interface AddActivityModalProps {
  onClose: () => void
  onSubmit: (data: any) => void
  loading?: boolean
}

export default function AddActivityModal({
  onClose,
  onSubmit,
  loading,
}: AddActivityModalProps) {
  const [formData, setFormData] = useState({
    platform: 'codeforces',
    problem_name: '',
    difficulty: 'medium',
    topic: '',
    status: 'solved',
    time_taken_minutes: '',
    notes: '',
  })

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target
    setFormData((prev) => ({
      ...prev,
      [name]: name === 'time_taken_minutes' ? (value ? parseInt(value) : '') : value,
    }))
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!formData.problem_name.trim() || !formData.topic.trim()) {
      alert('Please fill in problem name and topic')
      return
    }

    onSubmit(formData)
  }

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="comic-panel p-6 border-4 border-cobalt w-full max-w-lg mx-4 max-h-96 overflow-y-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-comic text-2xl flex items-center gap-2">
            <Plus size={28} className="text-cobalt" />
            Add Problem
          </h2>
          <button
            onClick={onClose}
            disabled={loading}
            className="p-1 hover:bg-tomato/10 rounded transition-colors"
          >
            <X size={24} className="text-tomato" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Problem Name */}
          <div>
            <label className="font-comic font-bold text-sm block mb-2">Problem Name *</label>
            <input
              type="text"
              name="problem_name"
              value={formData.problem_name}
              onChange={handleChange}
              placeholder="e.g., Two Sum"
              className="input-comic"
              required
            />
          </div>

          {/* Platform */}
          <div>
            <label className="font-comic font-bold text-sm block mb-2">Platform</label>
            <select
              name="platform"
              value={formData.platform}
              onChange={handleChange}
              className="input-comic"
            >
              <option value="codeforces">Codeforces</option>
              <option value="leetcode">LeetCode</option>
              <option value="hackerrank">HackerRank</option>
              <option value="codechef">CodeChef</option>
              <option value="other">Other</option>
            </select>
          </div>

          {/* Difficulty */}
          <div>
            <label className="font-comic font-bold text-sm block mb-2">Difficulty</label>
            <select
              name="difficulty"
              value={formData.difficulty}
              onChange={handleChange}
              className="input-comic"
            >
              <option value="easy">Easy</option>
              <option value="medium">Medium</option>
              <option value="hard">Hard</option>
            </select>
          </div>

          {/* Topic */}
          <div>
            <label className="font-comic font-bold text-sm block mb-2">Topic *</label>
            <input
              type="text"
              name="topic"
              value={formData.topic}
              onChange={handleChange}
              placeholder="e.g., Arrays, Trees, DP"
              className="input-comic"
              required
            />
          </div>

          {/* Status */}
          <div>
            <label className="font-comic font-bold text-sm block mb-2">Status</label>
            <select
              name="status"
              value={formData.status}
              onChange={handleChange}
              className="input-comic"
            >
              <option value="solved">Solved</option>
              <option value="attempted">Attempted</option>
              <option value="to_revisit">To Revisit</option>
            </select>
          </div>

          {/* Time Taken */}
          <div>
            <label className="font-comic font-bold text-sm block mb-2">Time (minutes)</label>
            <input
              type="number"
              name="time_taken_minutes"
              value={formData.time_taken_minutes}
              onChange={handleChange}
              placeholder="e.g., 15"
              className="input-comic"
              min="0"
            />
          </div>

          {/* Notes */}
          <div>
            <label className="font-comic font-bold text-sm block mb-2">Notes</label>
            <textarea
              name="notes"
              value={formData.notes}
              onChange={handleChange}
              placeholder="Add your notes here..."
              className="input-comic"
              rows={3}
            />
          </div>

          {/* Buttons */}
          <div className="flex gap-2 pt-4">
            <button
              type="submit"
              disabled={loading}
              className="flex-1 btn-comic disabled:opacity-50"
            >
              {loading ? 'Adding...' : 'Add Problem'}
            </button>
            <button
              type="button"
              onClick={onClose}
              disabled={loading}
              className="flex-1 btn-comic-secondary disabled:opacity-50"
            >
              Cancel
            </button>
          </div>
        </form>

        <p className="text-xs text-ink-light mt-4 text-center">* = Required fields</p>
      </div>
    </div>
  )
}
