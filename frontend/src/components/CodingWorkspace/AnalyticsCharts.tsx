import { BarChart, Bar, PieChart, Pie, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Cell } from 'recharts'
import { TrendingUp } from 'lucide-react'

interface AnalyticsChartsProps {
  overview?: {
    total_problems_solved: number
    easy_solved: number
    medium_solved: number
    hard_solved: number
  }
  problemsByTopic?: {
    topic_breakdown: Record<string, { count: number; problems: string[] }>
  }
  activityChart?: {
    activity_data: Record<string, { solved: number; attempted: number }>
  }
}

export default function AnalyticsCharts({
  overview,
  problemsByTopic,
  activityChart,
}: AnalyticsChartsProps) {
  // Prepare difficulty distribution data
  const difficultyData = overview
    ? [
        { name: 'Easy', value: overview.easy_solved, fill: '#16A085' },
        { name: 'Medium', value: overview.medium_solved, fill: '#F9B233' },
        { name: 'Hard', value: overview.hard_solved, fill: '#E74C3C' },
      ]
    : []

  // Prepare topic data for bar chart
  const topicData = problemsByTopic
    ? Object.entries(problemsByTopic.topic_breakdown)
        .sort(([, a], [, b]) => b.count - a.count)
        .slice(0, 10)
        .map(([topic, data]) => ({
          topic: topic.length > 10 ? topic.substring(0, 10) + '...' : topic,
          problems: data.count,
        }))
    : []

  // Prepare activity data for line chart
  const activityData = activityChart
    ? Object.entries(activityChart.activity_data)
        .slice(-30) // Last 30 days
        .map(([date, data]) => ({
          date: new Date(date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
          solved: data.solved,
          attempted: data.attempted,
        }))
    : []

  return (
    <div className="space-y-6">
      {/* Difficulty Distribution */}
      {difficultyData.length > 0 && (
        <div className="comic-panel p-6 border-3 border-cobalt">
          <h3 className="font-comic text-2xl mb-4 flex items-center gap-2">
            <TrendingUp size={28} className="text-cobalt" />
            Difficulty Distribution
          </h3>
          <div className="bg-paper rounded-lg p-4">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={difficultyData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, value }) => `${name}: ${value}`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {difficultyData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.fill} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="grid grid-cols-3 gap-3 mt-4">
            {difficultyData.map((item) => (
              <div key={item.name} className="text-center">
                <div
                  className="w-6 h-6 rounded mx-auto mb-2"
                  style={{ backgroundColor: item.fill }}
                />
                <p className="font-comic font-bold">{item.name}</p>
                <p className="text-sm text-ink-light">{item.value} problems</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Topic Breakdown */}
      {topicData.length > 0 && (
        <div className="comic-panel p-6 border-3 border-teal">
          <h3 className="font-comic text-2xl mb-4 flex items-center gap-2">
            <TrendingUp size={28} className="text-teal" />
            Top 10 Topics
          </h3>
          <div className="bg-paper rounded-lg p-4 overflow-x-auto">
            <ResponsiveContainer width={Math.max(400, topicData.length * 50)} height={300}>
              <BarChart data={topicData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1A1A1A" />
                <XAxis dataKey="topic" stroke="#1A1A1A" />
                <YAxis stroke="#1A1A1A" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#FAF8F5',
                    border: '3px solid #1A1A1A',
                  }}
                />
                <Bar dataKey="problems" fill="#2B5BA6" stroke="#1A1A1A" strokeWidth={2} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Activity Timeline */}
      {activityData.length > 0 && (
        <div className="comic-panel p-6 border-3 border-mustard">
          <h3 className="font-comic text-2xl mb-4 flex items-center gap-2">
            <TrendingUp size={28} className="text-mustard" />
            Activity Timeline (Last 30 Days)
          </h3>
          <div className="bg-paper rounded-lg p-4 overflow-x-auto">
            <ResponsiveContainer width={Math.max(400, activityData.length * 20)} height={300}>
              <LineChart data={activityData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1A1A1A" />
                <XAxis dataKey="date" stroke="#1A1A1A" />
                <YAxis stroke="#1A1A1A" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#FAF8F5',
                    border: '3px solid #1A1A1A',
                  }}
                />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="solved"
                  stroke="#16A085"
                  strokeWidth={3}
                  dot={{ fill: '#16A085', r: 4 }}
                />
                <Line
                  type="monotone"
                  dataKey="attempted"
                  stroke="#E74C3C"
                  strokeWidth={3}
                  dot={{ fill: '#E74C3C', r: 4 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Empty State */}
      {difficultyData.length === 0 && topicData.length === 0 && activityData.length === 0 && (
        <div className="comic-panel p-8 text-center border-2 border-dashed border-cobalt">
          <TrendingUp size={48} className="mx-auto mb-4 text-cobalt" />
          <p className="font-comic text-lg mb-2">No data available yet</p>
          <p className="text-ink-light">Connect your Codeforces account and solve some problems to see analytics</p>
        </div>
      )}
    </div>
  )
}
