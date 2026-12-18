import { AlertTriangle, BookOpen, GraduationCap } from 'lucide-react'
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { AcademicDashboard } from '@/services/academicApi'

interface Props {
  dashboard: AcademicDashboard | null
  loading: boolean
}

export default function CGPADashboard({ dashboard, loading }: Props) {
  if (loading) {
    return <div className="comic-panel p-8 text-center text-ink-light">Loading academic records…</div>
  }

  if (!dashboard) {
    return <div className="comic-panel p-8 text-center text-ink-light">Academic data is unavailable.</div>
  }

  return (
    <div className="space-y-6">
      {dashboard.incomplete_reason && (
        <div className="comic-panel p-4 border-tomato flex gap-3 items-start">
          <AlertTriangle className="text-tomato shrink-0" size={20} />
          <div>
            <p className="font-bold">Incomplete or failed course information</p>
            <p className="text-sm text-ink-light">{dashboard.incomplete_reason}. Complete or clear these records before relying on an official CGPA.</p>
          </div>
        </div>
      )}

      <div className="grid sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <div className="comic-panel-sm p-4">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-full border-2 border-ink bg-cobalt flex items-center justify-center">
              <GraduationCap className="text-paper" size={24} />
            </div>
            <div>
              <p className="text-sm text-ink-light">Current CGPA</p>
              <p className="text-2xl font-bold">
                {dashboard.current_cgpa !== null && dashboard.current_cgpa !== undefined
                  ? dashboard.current_cgpa.toFixed(2)
                  : 'Provisional'}
              </p>
            </div>
          </div>
        </div>
        <div className="comic-panel-sm p-4">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-full border-2 border-ink bg-teal flex items-center justify-center">
              <BookOpen className="text-paper" size={24} />
            </div>
            <div>
              <p className="text-sm text-ink-light">Completed credits</p>
              <p className="text-2xl font-bold">{dashboard.completed_credits.toFixed(1)}</p>
            </div>
          </div>
        </div>
        <div className="comic-panel-sm p-4">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-full border-2 border-ink bg-mustard flex items-center justify-center">
              <BookOpen className="text-ink" size={24} />
            </div>
            <div>
              <p className="text-sm text-ink-light">Credits in CGPA</p>
              <p className="text-2xl font-bold">{dashboard.cgpa_credits.toFixed(1)}</p>
            </div>
          </div>
        </div>
        <div className="comic-panel-sm p-4">
          <p className="text-sm text-ink-light">CGPA status</p>
          <p className={`text-xl font-bold ${dashboard.is_official ? 'text-teal' : 'text-tomato'}`}>
            {dashboard.is_official ? 'Officially calculable' : 'Incomplete / provisional'}
          </p>
        </div>
      </div>

      <div className="comic-panel p-6">
        <h2 className="font-comic text-2xl mb-4">S1–S8 Semester Cards</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-8 gap-3">
          {dashboard.semester_cards.map((card) => (
            <div
              key={card.semester}
              className={`border-2 border-ink rounded-lg p-3 text-center ${
                card.status === 'verified' ? 'bg-teal/10' :
                card.status === 'incomplete' ? 'bg-tomato/10' : 'bg-paper-dark'
              }`}
            >
              <p className="font-comic text-xl">S{card.semester}</p>
              <p className="text-xs font-bold capitalize">{card.status}</p>
              {card.sgpa !== null && card.sgpa !== undefined
                ? <p className="text-lg font-bold mt-1">{card.sgpa.toFixed(2)}</p>
                : <p className="text-xs text-ink-light mt-2">{card.status === 'pending' ? 'Not uploaded' : 'Needs review'}</p>}
            </div>
          ))}
        </div>
      </div>

      {dashboard.semesters.length > 0 ? (
        <div className="grid lg:grid-cols-2 gap-6">
          <div className="comic-panel p-6">
            <h2 className="font-comic text-2xl mb-4">Semester SGPA</h2>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={dashboard.semesters}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="semester" />
                  <YAxis domain={[0, 10]} />
                  <Tooltip />
                  <Bar dataKey="sgpa" fill="#2B5BA6" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
          <div className="comic-panel p-6">
            <h2 className="font-comic text-2xl mb-4">Performance Trend</h2>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={dashboard.semesters}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="semester" />
                  <YAxis domain={[0, 10]} />
                  <Tooltip />
                  <Line type="monotone" dataKey="sgpa" stroke="#16A085" strokeWidth={3} dot={{ r: 5 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      ) : (
        <div className="comic-panel p-8 text-center text-ink-light">
          Upload verified semester records to generate performance charts.
        </div>
      )}
    </div>
  )
}
