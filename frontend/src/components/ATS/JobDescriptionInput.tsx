import { useState } from 'react'

interface JobDescriptionInputProps {
  resumeFileName?: string
  onSubmit: (jobDescription: string, targetRole?: string) => void
  onBack: () => void
}

export default function JobDescriptionInput({ resumeFileName, onSubmit, onBack }: JobDescriptionInputProps) {
  const [jobDescription, setJobDescription] = useState('')
  const [targetRole, setTargetRole] = useState('')
  const [charCount, setCharCount] = useState(0)

  const handleSubmit = () => {
    if (jobDescription.trim().length < 50) {
      alert('Job description must be at least 50 characters')
      return
    }
    onSubmit(jobDescription, targetRole)
  }

  const handleTextChange = (text: string) => {
    setJobDescription(text)
    setCharCount(text.length)
  }

  return (
    <div className="comic-panel p-8 space-y-6">
      <div>
        <h2 className="font-comic text-2xl mb-2">Step 2: Paste Job Description</h2>
        <p className="text-ink-light">Paste the complete job description to compare with your resume</p>
        {resumeFileName && (
          <p className="text-sm text-teal mt-2">📄 Resume: {resumeFileName}</p>
        )}
      </div>

      {/* Job Title */}
      <div>
        <label className="font-comic block mb-2">Target Role (Optional)</label>
        <input
          type="text"
          placeholder="e.g., Senior Software Engineer, Product Manager"
          value={targetRole}
          onChange={(e) => setTargetRole(e.target.value)}
          className="w-full p-3 border-2 border-ink rounded font-comic focus:outline-none focus:border-cobalt"
        />
      </div>

      {/* Job Description */}
      <div>
        <label className="font-comic block mb-2">Job Description</label>
        <textarea
          placeholder="Paste the complete job description here..."
          value={jobDescription}
          onChange={(e) => handleTextChange(e.target.value)}
          className="w-full p-4 border-2 border-ink rounded font-comic focus:outline-none focus:border-cobalt"
          rows={12}
        />
        <p className="text-sm text-ink-light mt-2">
          {charCount} characters • {Math.ceil(charCount / 5)} words
        </p>
      </div>

      {/* Warning */}
      {charCount < 50 && (
        <div className="comic-panel p-3 bg-yellow-100 border-2 border-mustard text-sm text-mustard font-comic">
          ⚠️ Minimum 50 characters required
        </div>
      )}

      {/* Sample */}
      <div className="comic-panel p-4 bg-blue-50 border-2 border-cobalt">
        <p className="font-comic text-sm font-bold text-cobalt mb-2">💡 Where to find job descriptions:</p>
        <ul className="text-sm text-ink-light space-y-1">
          <li>• LinkedIn job postings</li>
          <li>• Indeed, Glassdoor, or other job boards</li>
          <li>• Company career pages</li>
          <li>• Email job descriptions</li>
        </ul>
      </div>

      {/* Buttons */}
      <div className="flex gap-3">
        <button
          onClick={onBack}
          className="px-6 py-3 bg-gray-300 text-ink font-comic rounded hover:shadow-comic transition-all"
        >
          ← Back
        </button>
        <button
          onClick={handleSubmit}
          disabled={charCount < 50}
          className="ml-auto px-6 py-3 bg-cobalt text-paper font-comic rounded hover:shadow-comic transition-all disabled:opacity-50"
        >
          Continue →
        </button>
      </div>
    </div>
  )
}
