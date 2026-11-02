import { Settings as SettingsIcon } from 'lucide-react'

export default function Settings() {
  return (
    <div className="space-y-6">
      <div className="comic-panel p-6">
        <h1 className="font-comic text-4xl mb-2 flex items-center gap-3">
          <SettingsIcon size={40} className="text-cobalt" />
          Settings
        </h1>
      </div>

      <div className="comic-panel p-6">
        <p className="text-ink-light">Settings and preferences coming soon</p>
      </div>
    </div>
  )
}
