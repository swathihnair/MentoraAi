import { TrendingUp, Zap } from 'lucide-react'

interface TopicCardProps {
  topic_name: string
  problems_solved: number
  proficiency_score: number
  proficiency_level: 'beginner' | 'intermediate' | 'advanced' | 'expert'
  onClick?: () => void
}

export default function TopicCard({
  topic_name,
  problems_solved,
  proficiency_score,
  proficiency_level,
  onClick
}: TopicCardProps) {
  const getColor = (level: string) => {
    switch (level) {
      case 'expert':
        return 'border-teal bg-teal/10'
      case 'advanced':
        return 'border-cobalt bg-cobalt/10'
      case 'intermediate':
        return 'border-mustard bg-mustard/10'
      default:
        return 'border-tomato bg-tomato/10'
    }
  }

  const getLevelLabel = (level: string) => {
    return level.charAt(0).toUpperCase() + level.slice(1)
  }

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-teal'
    if (score >= 60) return 'text-cobalt'
    if (score >= 40) return 'text-mustard'
    return 'text-tomato'
  }

  return (
    <div
      onClick={onClick}
      className={`comic-panel border-3 p-5 cursor-pointer transition-transform hover:scale-105 hover:shadow-comic-lg ${getColor(proficiency_level)}`}
    >
      <div className="flex items-start justify-between mb-3">
        <h3 className="font-comic text-lg font-bold text-ink flex items-center gap-2">
          {topic_name}
          <Zap size={20} className={getScoreColor(proficiency_score)} />
        </h3>
      </div>

      <div className="space-y-3">
        {/* Proficiency Score */}
        <div>
          <div className="flex justify-between mb-2">
            <span className="text-sm font-bold text-ink">Proficiency</span>
            <span className={`text-sm font-bold ${getScoreColor(proficiency_score)}`}>
              {Math.round(proficiency_score)}/100
            </span>
          </div>
          <div className="w-full bg-paper border-2 border-ink rounded h-5 overflow-hidden">
            <div
              className={`h-full transition-all ${
                proficiency_score >= 80
                  ? 'bg-teal'
                  : proficiency_score >= 60
                  ? 'bg-cobalt'
                  : proficiency_score >= 40
                  ? 'bg-mustard'
                  : 'bg-tomato'
              }`}
              style={{ width: `${proficiency_score}%` }}
            />
          </div>
        </div>

        {/* Problems Solved */}
        <div className="flex items-center gap-2">
          <TrendingUp size={18} className="text-ink" />
          <span className="text-sm font-bold text-ink">
            {problems_solved} problems solved
          </span>
        </div>

        {/* Level Badge */}
        <div className="flex items-center gap-2">
          <span className={`px-3 py-1 font-comic font-bold text-xs rounded border-2 border-ink shadow-comic-sm ${
            proficiency_level === 'expert'
              ? 'bg-teal text-white'
              : proficiency_level === 'advanced'
              ? 'bg-cobalt text-white'
              : proficiency_level === 'intermediate'
              ? 'bg-mustard text-ink'
              : 'bg-tomato text-white'
          }`}>
            {getLevelLabel(proficiency_level)}
          </span>
        </div>
      </div>
    </div>
  )
}
