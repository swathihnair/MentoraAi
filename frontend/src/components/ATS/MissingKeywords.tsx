import { AlertCircle, CheckCircle } from 'lucide-react'

interface MissingKeywordsProps {
  foundKeywords: string[]
  missingKeywords: string[]
  foundSkills: string[]
  missingSkills: string[]
}

export default function MissingKeywords({
  foundKeywords,
  missingKeywords,
  foundSkills,
  missingSkills
}: MissingKeywordsProps) {
  return (
    <div className="space-y-4">
      {/* Found Keywords */}
      {foundKeywords.length > 0 && (
        <div className="comic-panel p-6 bg-green-50 border-2 border-green-500">
          <h3 className="font-comic text-lg flex items-center gap-2 mb-3">
            <CheckCircle className="text-green-600" size={24} />
            Keywords Found ({foundKeywords.length})
          </h3>
          <div className="flex flex-wrap gap-2">
            {foundKeywords.map((keyword) => (
              <span key={keyword} className="px-3 py-1 bg-green-200 text-green-800 rounded-full text-sm font-comic">
                ✓ {keyword}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Missing Keywords */}
      {missingKeywords.length > 0 && (
        <div className="comic-panel p-6 bg-red-50 border-2 border-tomato">
          <h3 className="font-comic text-lg flex items-center gap-2 mb-3">
            <AlertCircle className="text-tomato" size={24} />
            Missing Keywords ({missingKeywords.length})
          </h3>
          <p className="text-sm text-ink-light mb-3">These keywords appear in the job description but not in your resume:</p>
          <div className="flex flex-wrap gap-2">
            {missingKeywords.slice(0, 10).map((keyword) => (
              <span key={keyword} className="px-3 py-1 bg-red-200 text-red-800 rounded-full text-sm font-comic">
                ✗ {keyword}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Found Skills */}
      {foundSkills.length > 0 && (
        <div className="comic-panel p-6 bg-blue-50 border-2 border-cobalt">
          <h3 className="font-comic text-lg flex items-center gap-2 mb-3">
            <CheckCircle className="text-cobalt" size={24} />
            Skills Matched ({foundSkills.length})
          </h3>
          <div className="flex flex-wrap gap-2">
            {foundSkills.map((skill) => (
              <span key={skill} className="px-3 py-1 bg-blue-200 text-blue-800 rounded-full text-sm font-comic">
                {skill}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Missing Skills */}
      {missingSkills.length > 0 && (
        <div className="comic-panel p-6 bg-yellow-50 border-2 border-mustard">
          <h3 className="font-comic text-lg flex items-center gap-2 mb-3">
            <AlertCircle className="text-mustard" size={24} />
            Skills Gap ({missingSkills.length})
          </h3>
          <p className="text-sm text-ink-light mb-3">These technical skills are required but missing from your resume:</p>
          <div className="flex flex-wrap gap-2">
            {missingSkills.map((skill) => (
              <span key={skill} className="px-3 py-1 bg-yellow-200 text-yellow-800 rounded-full text-sm font-comic">
                {skill}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
