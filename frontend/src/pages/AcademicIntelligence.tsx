import { useEffect, useState } from 'react'
import { TrendingUp, Upload, Calculator, BarChart3 } from 'lucide-react'
import academicApi, { AcademicDashboard, GradeCard } from '@/services/academicApi'
import SemesterGradeUpload from '@/components/Academic/SemesterGradeUpload'
import CGPADashboard from '@/components/Academic/CGPADashboard'
import TargetCGPAPredictor from '@/components/Academic/TargetCGPAPredictor'

export default function AcademicIntelligence() {
  const [activeTab, setActiveTab] = useState<'dashboard' | 'upload' | 'target'>('dashboard')
  const [gradeCards, setGradeCards] = useState<GradeCard[]>([])
  const [dashboard, setDashboard] = useState<AcademicDashboard | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const refresh = async () => {
    setLoading(true)
    setError('')
    try {
      const [cards, overview] = await Promise.all([
        academicApi.getGradeCards(),
        academicApi.getDashboard(),
      ])
      setGradeCards(cards)
      setDashboard(overview)
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not load academic records.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    refresh()
  }, [])

  const tabs = [
    { id: 'dashboard' as const, label: 'CGPA Dashboard', icon: BarChart3 },
    { id: 'upload' as const, label: 'Grade Cards', icon: Upload },
    { id: 'target' as const, label: 'Target CGPA', icon: Calculator },
  ]

  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
          <TrendingUp size={40} className="text-mustard" />
          Academic Intelligence
        </h1>
        <p className="text-ink-light">KTU grade-card records, CGPA tracking, and academic target planning</p>
      </div>

      <div className="flex flex-wrap gap-2">
        {tabs.map((tab) => {
          const Icon = tab.icon
          return (
            <button
              key={tab.id}
              type="button"
              onClick={() => setActiveTab(tab.id)}
              className={`btn-comic-sm flex items-center gap-2 ${
                activeTab === tab.id ? 'bg-cobalt text-white' : 'bg-paper text-ink'
              }`}
            >
              <Icon size={17} />
              {tab.label}
            </button>
          )
        })}
      </div>

      {error && (
        <div className="comic-panel p-4 border-tomato text-tomato">{error}</div>
      )}

      {activeTab === 'dashboard' && <CGPADashboard dashboard={dashboard} loading={loading} />}
      {activeTab === 'upload' && <SemesterGradeUpload gradeCards={gradeCards} onChanged={refresh} />}
      {activeTab === 'target' && <TargetCGPAPredictor gradeCards={gradeCards} />}
    </div>
  )
}
