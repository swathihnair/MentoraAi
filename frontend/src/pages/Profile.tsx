import { useEffect, useState } from 'react'
import api from '@/services/api'
import { User } from 'lucide-react'

export default function Profile() {
  const [profile, setProfile] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadProfile()
  }, [])

  const loadProfile = async () => {
    try {
      const data = await api.getProfile()
      setProfile(data)
    } catch (error) {
      console.error('Failed to load profile:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="text-center py-12">Loading...</div>
  }

  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
          <User size={40} className="text-cobalt" />
          Your Profile
        </h1>
      </div>

      {profile && (
        <div className="comic-panel p-6">
          <div className="space-y-4">
            <div>
              <label className="text-sm text-ink-light">College</label>
              <p className="font-medium">{profile.college_name || 'Not set'}</p>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm text-ink-light">Degree</label>
                <p className="font-medium">{profile.degree || 'Not set'}</p>
              </div>
              <div>
                <label className="text-sm text-ink-light">Branch</label>
                <p className="font-medium">{profile.branch || 'Not set'}</p>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm text-ink-light">Semester</label>
                <p className="font-medium">{profile.semester}</p>
              </div>
              <div>
                <label className="text-sm text-ink-light">Year</label>
                <p className="font-medium">{profile.year}</p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
