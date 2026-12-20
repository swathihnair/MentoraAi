interface ATSScoreCardProps {
  title: string
  score: number
  description: string
  color: 'cobalt' | 'teal' | 'green' | 'purple' | 'mustard'
}

export default function ATSScoreCard({ title, score, description, color }: ATSScoreCardProps) {
  const getColorClasses = (c: string) => {
    const colors: Record<string, { bg: string; text: string; border: string }> = {
      cobalt: { bg: 'bg-blue-100', text: 'text-blue-800', border: 'border-blue-500' },
      teal: { bg: 'bg-teal-100', text: 'text-teal-800', border: 'border-teal' },
      green: { bg: 'bg-green-100', text: 'text-green-800', border: 'border-green-500' },
      purple: { bg: 'bg-purple-100', text: 'text-purple-800', border: 'border-purple-500' },
      mustard: { bg: 'bg-yellow-100', text: 'text-yellow-800', border: 'border-mustard' }
    }
    return colors[c] || colors.cobalt
  }

  const colors = getColorClasses(color)
  const getScoreRating = (s: number) => {
    if (s >= 80) return 'Excellent'
    if (s >= 60) return 'Good'
    if (s >= 40) return 'Fair'
    return 'Needs Work'
  }

  return (
    <div className={`comic-panel p-6 border-2 ${colors.border} ${colors.bg}`}>
      <div className="text-center space-y-3">
        <h3 className="font-comic text-lg font-bold">{title}</h3>
        
        {/* Score Circle */}
        <div className="flex justify-center">
          <div className="relative w-24 h-24 rounded-full border-4 flex items-center justify-center" style={{ borderColor: color }}>
            <div className="text-center">
              <p className={`text-4xl font-bold ${colors.text}`}>{Math.round(score)}</p>
              <p className="text-xs font-comic text-ink-light">/100</p>
            </div>
          </div>
        </div>

        {/* Rating */}
        <p className={`font-comic font-bold ${colors.text}`}>{getScoreRating(score)}</p>
        
        {/* Description */}
        <p className="text-sm text-ink-light">{description}</p>
      </div>
    </div>
  )
}
