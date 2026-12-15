import { useState } from 'react'
import { Plus, Trash2, Calendar, Clock, MessageSquare } from 'lucide-react'

interface Activity {
  id: string
  platform: string
  problem_name: string
  difficulty: 'easy' | 'medium' | 'hard'
  topic: string
  status: 'solved' | 'attempted' | 'to_revisit'
  time_taken_minutes?: number
  notes?: string
  created_at?: string
}

interface ActivityListProps {
  activities: Activity[]
  onAdd?: () => void
  onDelete?: (id: string) => void
  loading?: boolean
}

const difficultyColors = {
  easy: { bg: 'bg-teal/10', border: 'border-teal', text: 'text-teal' },
  medium: { bg: 'bg-mustard/10', border: 'border-mustard', text: 'text-mustard' },
  hard: { bg: 'bg-tomato/10', border: 'border-tomato', text: 'text-tomato' },
}

const statusColors = {
  solved: { bg: 'bg-teal', text: 'text-white' },
  attempted: { bg: 'bg-mustard', text: 'text-ink' },
  to_revisit: { bg: 'bg-tomato', text: 'text-white' },
}

export default function ActivityList({
  activities,
  onAdd,
  onDelete,
  loading,
}: ActivityListProps) {
  const [expandedId, setExpandedId] = useState<string | null>(null)

  const getDifficultyColor = (difficulty: string) => {
    return difficultyColors[difficulty as keyof typeof difficultyColors] || difficultyColors.easy
  }

  const getStatusColor = (status: string) => {
    return statusColors[status as keyof typeof statusColors] || statusColors.solved
  }

  if (loading) {
    return (
      <div className="comic-panel p-8 text-center border-2 border-cobalt">
        <div className="animate-spin inline-block w-8 h-8 border-4 border-cobalt border-t-transparent rounded-full" />
        <p className="font-comic text-lg mt-2">Loading activities...</p>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {onAdd && (
        <button onClick={onAdd} className="btn-comic flex items-center gap-2 w-full justify-center">
          <Plus size={20} />
          Add Activity
        </button>
      )}

      {activities.length > 0 ? (
        <div className="space-y-3">
          {activities.map((activity) => {
            const isExpanded = expandedId === activity.id
            const diffColor = getDifficultyColor(activity.difficulty)
            const statusColor = getStatusColor(activity.status)

            return (
              <div
                key={activity.id}
                className="comic-panel p-4 border-3 border-cobalt cursor-pointer hover:shadow-comic-lg transition-all"
                onClick={() => setExpandedId(isExpanded ? null : activity.id)}
              >
                {/* Header */}
                <div className="flex items-start justify-between mb-3">
                  <div className="flex-1">
                    <h3 className="font-comic text-lg font-bold text-ink mb-2">
                      {activity.problem_name}
                    </h3>
                    <div className="flex flex-wrap gap-2">
                      <span className={`px-2 py-1 text-xs font-bold rounded border-2 ${diffColor.border} ${diffColor.bg}`}>
                        {activity.difficulty.toUpperCase()}
                      </span>
                      <span
                        className={`px-2 py-1 text-xs font-bold rounded ${statusColor.bg} ${statusColor.text}`}
                      >
                        {activity.status.replace('_', ' ').toUpperCase()}
                      </span>
                      <span className="px-2 py-1 text-xs font-bold bg-cobalt/10 text-cobalt rounded border-2 border-cobalt">
                        {activity.topic}
                      </span>
                      <span className="px-2 py-1 text-xs text-ink-light">{activity.platform}</span>
                    </div>
                  </div>
                  {onDelete && (
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        onDelete(activity.id)
                      }}
                      className="ml-2 p-2 hover:bg-tomato/10 rounded transition-colors"
                      title="Delete activity"
                    >
                      <Trash2 size={18} className="text-tomato" />
                    </button>
                  )}
                </div>

                {/* Quick Info */}
                <div className="flex flex-wrap gap-4 text-sm text-ink-light mb-2">
                  {activity.time_taken_minutes && (
                    <div className="flex items-center gap-1">
                      <Clock size={16} />
                      <span>{activity.time_taken_minutes} min</span>
                    </div>
                  )}
                  {activity.created_at && (
                    <div className="flex items-center gap-1">
                      <Calendar size={16} />
                      <span>{new Date(activity.created_at).toLocaleDateString()}</span>
                    </div>
                  )}
                </div>

                {/* Expanded Details */}
                {isExpanded && (
                  <div className="mt-4 pt-4 border-t-2 border-ink/20">
                    {activity.notes && (
                      <div className="mb-3">
                        <div className="flex items-center gap-2 mb-2">
                          <MessageSquare size={16} className="text-ink" />
                          <span className="font-comic font-bold text-sm">Notes</span>
                        </div>
                        <p className="text-sm text-ink-light italic">{activity.notes}</p>
                      </div>
                    )}
                    <div className="text-xs text-ink-light">
                      {activity.created_at && (
                        <p>Added: {new Date(activity.created_at).toLocaleString()}</p>
                      )}
                    </div>
                  </div>
                )}
              </div>
            )
          })}
        </div>
      ) : (
        <div className="comic-panel p-8 text-center border-2 border-dashed border-cobalt">
          <Plus size={48} className="mx-auto mb-4 text-cobalt" />
          <p className="font-comic text-lg mb-2">No activities yet</p>
          <p className="text-ink-light mb-4">Add your first problem to get started!</p>
          {onAdd && (
            <button onClick={onAdd} className="btn-comic">
              Add Activity
            </button>
          )}
        </div>
      )}
    </div>
  )
}
