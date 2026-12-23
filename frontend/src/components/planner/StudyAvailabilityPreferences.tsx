import { FormEvent, useEffect, useMemo, useState } from 'react'
import { format, parseISO } from 'date-fns'
import { CalendarClock, ChevronDown, ChevronUp, Clock, Plus, Trash2 } from 'lucide-react'
import {
  getPlannerErrorMessage,
  getStudyAvailabilityPreferences,
  saveStudyAvailabilityPreferences,
} from '@/services/plannerApi'
import type {
  PlannerDayAvailability,
  PlannerEvent,
  PlannerRecurringUnavailablePeriod,
  PlannerWeekday,
  PreferredStudyPeriod,
  StudyAvailabilityPreferences as StudyAvailabilityPreferencesRecord,
  StudyAvailabilityPreferencesInput,
} from '@/types/planner'

interface Props {
  userId: string
  events: PlannerEvent[]
  onSelectEvent: (event: PlannerEvent) => void
  onAddOneTimeCommitment: () => void
}

interface AvailabilityDraft {
  weekly_availability: PlannerDayAvailability[]
  recurring_unavailable_periods: PlannerRecurringUnavailablePeriod[]
  max_daily_study_hours: string
  preferred_min_session_minutes: string
  preferred_max_session_minutes: string
  break_duration_minutes: string
  max_continuous_study_minutes: string
  preferred_study_periods: PreferredStudyPeriod[]
  revision_days_before_exam: string
  reserve_day_before_exam: boolean
  revision_sessions_per_topic: string
  buffer_between_major_sessions: boolean
}

interface CommitmentDraft {
  title: string
  day: PlannerWeekday | ''
  start_time: string
  end_time: string
}

const weekdays: { value: PlannerWeekday; label: string }[] = [
  { value: 'monday', label: 'Monday' },
  { value: 'tuesday', label: 'Tuesday' },
  { value: 'wednesday', label: 'Wednesday' },
  { value: 'thursday', label: 'Thursday' },
  { value: 'friday', label: 'Friday' },
  { value: 'saturday', label: 'Saturday' },
  { value: 'sunday', label: 'Sunday' },
]

const preferredPeriods: { value: PreferredStudyPeriod; label: string }[] = [
  { value: 'morning', label: 'Morning' },
  { value: 'afternoon', label: 'Afternoon' },
  { value: 'evening', label: 'Evening' },
  { value: 'night', label: 'Night' },
]

function emptyDraft(): AvailabilityDraft {
  return {
    weekly_availability: weekdays.map(({ value }) => ({ day: value, enabled: false, slots: [] })),
    recurring_unavailable_periods: [],
    max_daily_study_hours: '',
    preferred_min_session_minutes: '',
    preferred_max_session_minutes: '',
    break_duration_minutes: '',
    max_continuous_study_minutes: '',
    preferred_study_periods: [],
    revision_days_before_exam: '',
    reserve_day_before_exam: false,
    revision_sessions_per_topic: '',
    buffer_between_major_sessions: false,
  }
}

function draftFromPreferences(preferences: StudyAvailabilityPreferencesRecord): AvailabilityDraft {
  return {
    weekly_availability: preferences.weekly_availability.map((day) => ({
      ...day,
      slots: day.slots.map((slot) => ({
        start_time: normalizeTimeForInput(slot.start_time),
        end_time: normalizeTimeForInput(slot.end_time),
      })),
    })),
    recurring_unavailable_periods: preferences.recurring_unavailable_periods.map((period) => ({
      ...period,
      start_time: normalizeTimeForInput(period.start_time),
      end_time: normalizeTimeForInput(period.end_time),
    })),
    max_daily_study_hours: String(preferences.max_daily_study_minutes / 60),
    preferred_min_session_minutes: String(preferences.preferred_min_session_minutes),
    preferred_max_session_minutes: String(preferences.preferred_max_session_minutes),
    break_duration_minutes: String(preferences.break_duration_minutes),
    max_continuous_study_minutes: String(preferences.max_continuous_study_minutes),
    preferred_study_periods: preferences.preferred_study_periods,
    revision_days_before_exam: String(preferences.revision_days_before_exam),
    reserve_day_before_exam: preferences.reserve_day_before_exam,
    revision_sessions_per_topic: preferences.revision_sessions_per_topic === null
      ? ''
      : String(preferences.revision_sessions_per_topic),
    buffer_between_major_sessions: preferences.buffer_between_major_sessions,
  }
}

function normalizeTimeForInput(value: string): string {
  const match = /^([01]\d|2[0-3]):([0-5]\d)(?::[0-5]\d(?:\.\d+)?)?$/.exec(value)
  return match ? `${match[1]}:${match[2]}` : value
}

export function minutesAt(value: string): number | null {
  const match = /^([01]\d|2[0-3]):([0-5]\d)(?::00(?:\.0+)?)?$/.exec(value)
  return match ? Number(match[1]) * 60 + Number(match[2]) : null
}

function readInteger(value: string, label: string, min: number, max: number): number | null {
  if (!value.trim()) return null
  const number = Number(value)
  if (!Number.isInteger(number) || number < min || number > max) {
    throw new Error(`${label} must be a whole number from ${min} to ${max}.`)
  }
  return number
}

function toPreferences(draft: AvailabilityDraft): StudyAvailabilityPreferencesInput {
  const hours = Number(draft.max_daily_study_hours)
  if (!draft.max_daily_study_hours || !Number.isFinite(hours) || hours <= 0 || hours > 24) {
    throw new Error('Maximum study hours per day must be greater than 0 and no more than 24.')
  }
  const dailyMinutes = Math.round(hours * 60)
  if (Math.abs(hours * 60 - dailyMinutes) > 0.001 || dailyMinutes % 15 !== 0) {
    throw new Error('Maximum study hours must be set in 15-minute increments.')
  }
  const minimumSession = readInteger(draft.preferred_min_session_minutes, 'Minimum session duration', 1, 1440)
  const maximumSession = readInteger(draft.preferred_max_session_minutes, 'Maximum session duration', 1, 1440)
  const breakDuration = readInteger(draft.break_duration_minutes, 'Break duration', 0, 1440)
  const continuousLimit = readInteger(draft.max_continuous_study_minutes, 'Maximum continuous study time', 1, 1440)
  const revisionDays = readInteger(draft.revision_days_before_exam, 'Revision window', 0, 30)
  const revisionSessions = draft.revision_sessions_per_topic.trim()
    ? readInteger(draft.revision_sessions_per_topic, 'Revision sessions per topic', 1, 20)
    : null

  if (
    minimumSession === null ||
    maximumSession === null ||
    breakDuration === null ||
    continuousLimit === null ||
    revisionDays === null
  ) {
    throw new Error('Complete all required study-limit and revision fields.')
  }

  return {
    weekly_availability: draft.weekly_availability,
    recurring_unavailable_periods: draft.recurring_unavailable_periods,
    max_daily_study_minutes: dailyMinutes,
    preferred_min_session_minutes: minimumSession,
    preferred_max_session_minutes: maximumSession,
    break_duration_minutes: breakDuration,
    max_continuous_study_minutes: continuousLimit,
    preferred_study_periods: draft.preferred_study_periods,
    revision_days_before_exam: revisionDays,
    reserve_day_before_exam: draft.reserve_day_before_exam,
    revision_sessions_per_topic: revisionSessions,
    buffer_between_major_sessions: draft.buffer_between_major_sessions,
  }
}

function validatePreferences(input: StudyAvailabilityPreferencesInput): string | null {
  for (const day of input.weekly_availability) {
    const slots = day.slots
      .map((slot) => ({ start: minutesAt(slot.start_time), end: minutesAt(slot.end_time) }))
      .sort((first, second) => (first.start ?? 0) - (second.start ?? 0))
    if (slots.some((slot) => slot.start === null || slot.end === null || slot.end <= slot.start)) {
      return `Enter a valid time range for ${day.day}.`
    }
    for (let index = 1; index < slots.length; index += 1) {
      if (slots[index].start! < slots[index - 1].end!) {
        return `Availability slots overlap on ${day.day}.`
      }
    }
  }

  const groupedCommitments = new Map<PlannerWeekday, PlannerRecurringUnavailablePeriod[]>()
  for (const period of input.recurring_unavailable_periods) {
    const start = minutesAt(period.start_time)
    const end = minutesAt(period.end_time)
    if (!period.title.trim() || start === null || end === null || end <= start) {
      return 'Each recurring commitment needs a title and a valid time range.'
    }
    groupedCommitments.set(period.day, [...(groupedCommitments.get(period.day) ?? []), period])
  }
  for (const [day, periods] of groupedCommitments) {
    const ordered = [...periods].sort((first, second) =>
      (minutesAt(first.start_time) ?? 0) - (minutesAt(second.start_time) ?? 0))
    for (let index = 1; index < ordered.length; index += 1) {
      if ((minutesAt(ordered[index].start_time) ?? 0) < (minutesAt(ordered[index - 1].end_time) ?? 0)) {
        return `Recurring commitments overlap on ${day}.`
      }
    }
  }

  if (input.preferred_min_session_minutes > input.preferred_max_session_minutes) {
    return 'Minimum session duration cannot exceed the maximum.'
  }
  if (input.preferred_max_session_minutes > input.max_continuous_study_minutes) {
    return 'Maximum session duration cannot exceed maximum continuous study time.'
  }
  if (
    input.max_continuous_study_minutes > input.max_daily_study_minutes ||
    input.preferred_max_session_minutes > input.max_daily_study_minutes
  ) {
    return 'Session limits cannot exceed the maximum daily study limit.'
  }

  const capacities = input.weekly_availability
    .filter((day) => day.enabled)
    .map((day) => {
      const slots = day.slots.map((slot) => ({
        start: minutesAt(slot.start_time) ?? 0,
        end: minutesAt(slot.end_time) ?? 0,
      }))
      const blocked = (groupedCommitments.get(day.day) ?? []).reduce((total, period) =>
        total + slots.reduce((slotTotal, slot) => slotTotal + Math.max(
          0,
          Math.min(slot.end, minutesAt(period.end_time) ?? 0) -
            Math.max(slot.start, minutesAt(period.start_time) ?? 0),
        ), 0), 0)
      return slots.reduce((total, slot) => total + slot.end - slot.start, 0) - blocked
    })
  if (!capacities.length || Math.max(...capacities) < input.max_daily_study_minutes) {
    return 'Daily study limit cannot exceed study time available on an enabled day.'
  }
  return null
}

export default function StudyAvailabilityPreferences({
  userId,
  events,
  onSelectEvent,
  onAddOneTimeCommitment,
}: Props) {
  const [draft, setDraft] = useState(emptyDraft)
  const [savedSnapshot, setSavedSnapshot] = useState('')
  const [loaded, setLoaded] = useState(false)
  const [expanded, setExpanded] = useState(true)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [retryCount, setRetryCount] = useState(0)
  const [commitmentDraft, setCommitmentDraft] = useState<CommitmentDraft>({
    title: '',
    day: '',
    start_time: '',
    end_time: '',
  })
  const [editingCommitmentId, setEditingCommitmentId] = useState<string | null>(null)
  const [commitmentError, setCommitmentError] = useState('')
  const dirty = loaded && JSON.stringify(draft) !== savedSnapshot
  const blockedEvents = useMemo(() => events.filter((event) => event.blocks_study === true), [events])
  const availableDaysCount = draft.weekly_availability.filter((day) => day.enabled && day.slots.length > 0).length

  useEffect(() => {
    let active = true
    setLoaded(false)
    setLoading(true)
    setError('')
    setSuccess('')
    getStudyAvailabilityPreferences()
      .then((preferences) => {
        if (!active) return
        const nextDraft = preferences ? draftFromPreferences(preferences) : emptyDraft()
        setDraft(nextDraft)
        setSavedSnapshot(JSON.stringify(nextDraft))
        setExpanded(!preferences)
        setLoaded(true)
      })
      .catch((loadError: unknown) => {
        if (active) {
          setError(getPlannerErrorMessage(loadError, 'Study availability preferences could not be loaded.'))
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [userId, retryCount])

  useEffect(() => {
    setCommitmentDraft({ title: '', day: '', start_time: '', end_time: '' })
    setEditingCommitmentId(null)
    setCommitmentError('')
  }, [userId])

  useEffect(() => {
    if (!dirty) return
    const warnBeforeExit = (event: BeforeUnloadEvent) => {
      event.preventDefault()
      event.returnValue = ''
    }
    window.addEventListener('beforeunload', warnBeforeExit)
    return () => window.removeEventListener('beforeunload', warnBeforeExit)
  }, [dirty])

  const updateDraft = <K extends keyof AvailabilityDraft>(key: K, value: AvailabilityDraft[K]) => {
    setDraft((current) => ({ ...current, [key]: value }))
    setError('')
    setSuccess('')
  }

  const updateDay = (dayName: PlannerWeekday, change: (day: PlannerDayAvailability) => PlannerDayAvailability) => {
    updateDraft('weekly_availability', draft.weekly_availability.map((day) =>
      day.day === dayName ? change(day) : day))
  }

  const save = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError('')
    setSuccess('')
    let input: StudyAvailabilityPreferencesInput
    try {
      input = toPreferences(draft)
    } catch (validationError) {
      setError(validationError instanceof Error ? validationError.message : 'Review the availability values.')
      return
    }
    const validationError = validatePreferences(input)
    if (validationError) {
      setError(validationError)
      return
    }

    setSaving(true)
    try {
      const saved = await saveStudyAvailabilityPreferences(input)
      const nextDraft = draftFromPreferences(saved)
      setDraft(nextDraft)
      setSavedSnapshot(JSON.stringify(nextDraft))
      setSuccess('Your study availability and preferences have been saved.')
      setExpanded(false)
    } catch (saveError) {
      setError(getPlannerErrorMessage(saveError, 'Study availability preferences could not be saved. Your changes are still here.'))
    } finally {
      setSaving(false)
    }
  }

  const cancelCommitmentEdit = () => {
    setCommitmentDraft({ title: '', day: '', start_time: '', end_time: '' })
    setEditingCommitmentId(null)
    setCommitmentError('')
  }

  const saveCommitment = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setCommitmentError('')
    const title = commitmentDraft.title.trim()
    const start = minutesAt(commitmentDraft.start_time)
    const end = minutesAt(commitmentDraft.end_time)
    if (!title || !commitmentDraft.day || start === null || end === null || end <= start) {
      setCommitmentError('Enter a title, day, and valid start and end times.')
      return
    }
    const collision = draft.recurring_unavailable_periods.find((period) =>
      period.id !== editingCommitmentId &&
      period.day === commitmentDraft.day &&
      start < (minutesAt(period.end_time) ?? 0) &&
      (minutesAt(period.start_time) ?? 0) < end)
    if (collision) {
      setCommitmentError(`This overlaps with "${collision.title}" on ${collision.day}.`)
      return
    }

    const period: PlannerRecurringUnavailablePeriod = {
      id: editingCommitmentId ?? crypto.randomUUID(),
      title,
      day: commitmentDraft.day,
      start_time: commitmentDraft.start_time,
      end_time: commitmentDraft.end_time,
    }
    updateDraft(
      'recurring_unavailable_periods',
      editingCommitmentId
        ? draft.recurring_unavailable_periods.map((item) => item.id === editingCommitmentId ? period : item)
        : [...draft.recurring_unavailable_periods, period],
    )
    cancelCommitmentEdit()
  }

  const beginCommitmentEdit = (period: PlannerRecurringUnavailablePeriod) => {
    setEditingCommitmentId(period.id)
    setCommitmentDraft({
      title: period.title,
      day: period.day,
      start_time: period.start_time,
      end_time: period.end_time,
    })
    setCommitmentError('')
  }

  return (
    <section className="comic-panel space-y-4 p-5 sm:p-6" aria-labelledby="availability-title">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 id="availability-title" className="flex items-center gap-2 font-comic text-2xl">
            <Clock size={24} className="text-teal" />
            Study availability &amp; preferences
          </h2>
          <p className="text-sm text-ink-light">
            Set the time windows and limits a future study timetable should respect.
          </p>
        </div>
        <div className="flex items-center gap-3">
          {dirty && <span className="rounded-full border border-tomato px-3 py-1 text-sm font-bold text-tomato">Unsaved changes</span>}
          {loaded && (
            <button
              type="button"
              className="btn-comic-secondary flex items-center gap-1 px-3 py-2 text-sm"
              aria-expanded={expanded}
              disabled={expanded && dirty}
              title={expanded && dirty ? 'Save your changes before minimizing.' : undefined}
              onClick={() => setExpanded((current) => !current)}
            >
              {expanded ? <>Minimize <ChevronUp size={16} /></> : <>Edit preferences <ChevronDown size={16} /></>}
            </button>
          )}
        </div>
      </div>

      {loaded && !expanded && (
        <p className="rounded-lg border-2 border-ink/15 bg-paper-dark/50 px-4 py-3 text-sm text-ink-light">
          {availableDaysCount} available {availableDaysCount === 1 ? 'day' : 'days'} per week
          {' · '}up to {draft.max_daily_study_hours} study hours per day
          {' · '}{draft.recurring_unavailable_periods.length} recurring commitments
          {' · '}{blockedEvents.length} one-time commitments
        </p>
      )}

      {loading && (
        <p className="rounded-lg border-2 border-ink/15 p-4 text-ink-light" role="status">
          Loading your saved availability…
        </p>
      )}
      {error && (
        <div className="rounded-lg border-2 border-tomato p-4 text-tomato" role="alert">
          <p>{error}</p>
          {!loaded && (
            <button type="button" className="btn-comic-secondary mt-3 px-3 py-1 text-sm"
              onClick={() => setRetryCount((count) => count + 1)}>
              Retry loading
            </button>
          )}
        </div>
      )}
      {success && <p className="rounded-lg border-2 border-teal p-3 text-teal" role="status">{success}</p>}

      {loaded && expanded && (
        <form className="space-y-6" onSubmit={save}>
          <section aria-labelledby="weekly-availability-title">
            <h3 id="weekly-availability-title" className="mb-3 font-comic text-xl">Weekly availability</h3>
            <div className="space-y-3">
              {draft.weekly_availability.map((day) => (
                <div key={day.day} className="rounded-lg border-2 border-ink/15 p-3">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <label className="flex items-center gap-2 font-bold">
                      <input
                        type="checkbox"
                        className="h-4 w-4 accent-teal"
                        checked={day.enabled}
                        disabled={saving}
                        onChange={(changeEvent) => updateDay(day.day, (current) => ({
                          ...current,
                          enabled: changeEvent.target.checked,
                        }))}
                      />
                      {weekdays.find((item) => item.value === day.day)?.label}
                    </label>
                    {day.enabled && (
                      <button type="button" className="btn-comic-secondary flex items-center gap-1 px-2 py-1 text-sm"
                        disabled={saving}
                        onClick={() => updateDay(day.day, (current) => ({
                          ...current,
                          slots: [...current.slots, { start_time: '', end_time: '' }],
                        }))}>
                        <Plus size={15} /> Add time slot
                      </button>
                    )}
                  </div>
                  {day.enabled && (
                    <div className="mt-3 space-y-2">
                      {day.slots.length === 0 && (
                        <p className="text-sm text-ink-light">No available times added for this day.</p>
                      )}
                      {day.slots.map((slot, index) => (
                        <div key={`${day.day}-${index}`} className="flex flex-wrap items-end gap-2">
                          <label className="min-w-32 flex-1">
                            <span className="mb-1 block text-xs font-bold">Start</span>
                            <input className="input-comic" type="time" required value={slot.start_time}
                              disabled={saving}
                              onChange={(changeEvent) => updateDay(day.day, (current) => ({
                                ...current,
                                slots: current.slots.map((item, slotIndex) => slotIndex === index
                                  ? { ...item, start_time: changeEvent.target.value }
                                  : item),
                              }))} />
                          </label>
                          <label className="min-w-32 flex-1">
                            <span className="mb-1 block text-xs font-bold">End</span>
                            <input className="input-comic" type="time" required value={slot.end_time}
                              disabled={saving}
                              onChange={(changeEvent) => updateDay(day.day, (current) => ({
                                ...current,
                                slots: current.slots.map((item, slotIndex) => slotIndex === index
                                  ? { ...item, end_time: changeEvent.target.value }
                                  : item),
                              }))} />
                          </label>
                          <button type="button" className="rounded p-2 text-tomato hover:bg-paper-dark"
                            disabled={saving} aria-label={`Remove ${day.day} time slot`}
                            onClick={() => updateDay(day.day, (current) => ({
                              ...current,
                              slots: current.slots.filter((_, slotIndex) => slotIndex !== index),
                            }))}>
                            <Trash2 size={18} />
                          </button>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </section>

          <section aria-labelledby="study-limits-title">
            <h3 id="study-limits-title" className="mb-3 font-comic text-xl">Daily limits &amp; session preferences</h3>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              <label>
                <span className="mb-1 block text-sm font-bold">Maximum study hours per day *</span>
                <input className="input-comic" type="number" min="0.25" max="24" step="0.25" required
                  value={draft.max_daily_study_hours} disabled={saving}
                  onChange={(event) => updateDraft('max_daily_study_hours', event.target.value)} />
              </label>
              <label>
                <span className="mb-1 block text-sm font-bold">Minimum session (minutes) *</span>
                <input className="input-comic" type="number" min="1" max="1440" step="1" required
                  value={draft.preferred_min_session_minutes} disabled={saving}
                  onChange={(event) => updateDraft('preferred_min_session_minutes', event.target.value)} />
              </label>
              <label>
                <span className="mb-1 block text-sm font-bold">Maximum session (minutes) *</span>
                <input className="input-comic" type="number" min="1" max="1440" step="1" required
                  value={draft.preferred_max_session_minutes} disabled={saving}
                  onChange={(event) => updateDraft('preferred_max_session_minutes', event.target.value)} />
              </label>
              <label>
                <span className="mb-1 block text-sm font-bold">Break between sessions (minutes) *</span>
                <input className="input-comic" type="number" min="0" max="1440" step="1" required
                  value={draft.break_duration_minutes} disabled={saving}
                  onChange={(event) => updateDraft('break_duration_minutes', event.target.value)} />
              </label>
              <label>
                <span className="mb-1 block text-sm font-bold">Maximum continuous study (minutes) *</span>
                <input className="input-comic" type="number" min="1" max="1440" step="1" required
                  value={draft.max_continuous_study_minutes} disabled={saving}
                  onChange={(event) => updateDraft('max_continuous_study_minutes', event.target.value)} />
              </label>
            </div>
          </section>

          <section aria-labelledby="preferred-times-title">
            <h3 id="preferred-times-title" className="mb-3 font-comic text-xl">Preferred study periods</h3>
            <p className="mb-3 text-sm text-ink-light">These are preferences, not requirements; availability takes priority.</p>
            <div className="flex flex-wrap gap-3">
              {preferredPeriods.map((period) => (
                <label key={period.value} className="flex items-center gap-2 rounded-lg border-2 border-ink/15 px-3 py-2 font-bold">
                  <input type="checkbox" className="h-4 w-4 accent-cobalt"
                    checked={draft.preferred_study_periods.includes(period.value)} disabled={saving}
                    onChange={(event) => updateDraft(
                      'preferred_study_periods',
                      event.target.checked
                        ? [...draft.preferred_study_periods, period.value]
                        : draft.preferred_study_periods.filter((value) => value !== period.value),
                    )} />
                  {period.label}
                </label>
              ))}
            </div>
          </section>

          <section aria-labelledby="commitments-title">
            <h3 id="commitments-title" className="mb-1 font-comic text-xl">Unavailable periods &amp; commitments</h3>
            <p className="mb-3 text-sm text-ink-light">
              Add recurring weekly commitments here. One-time commitments use calendar events marked “Unavailable for study.”
            </p>
            <div className="space-y-2">
              {draft.recurring_unavailable_periods.length === 0 ? (
                <p className="rounded-lg border-2 border-dashed border-ink/20 p-3 text-sm text-ink-light">
                  No recurring commitments configured.
                </p>
              ) : (
                draft.recurring_unavailable_periods.map((period) => (
                  <div key={period.id} className="flex flex-wrap items-center justify-between gap-2 rounded-lg border-2 border-ink/15 p-3">
                    <p className="min-w-0 flex-1">
                      <span className="font-bold">{period.title}</span>
                      <span className="ml-2 text-sm text-ink-light">
                        {weekdays.find((item) => item.value === period.day)?.label} · {period.start_time}–{period.end_time}
                      </span>
                    </p>
                    <div className="flex gap-2">
                      <button type="button" className="btn-comic-secondary px-2 py-1 text-sm"
                        disabled={saving} onClick={() => beginCommitmentEdit(period)}>Edit</button>
                      <button type="button" className="rounded p-2 text-tomato hover:bg-paper-dark"
                        disabled={saving} aria-label={`Remove ${period.title}`}
                        onClick={() => {
                          updateDraft('recurring_unavailable_periods',
                            draft.recurring_unavailable_periods.filter((item) => item.id !== period.id))
                          if (editingCommitmentId === period.id) cancelCommitmentEdit()
                        }}>
                        <Trash2 size={18} />
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>

            <form className="mt-4 grid gap-3 rounded-lg border-2 border-ink/15 p-3 sm:grid-cols-2 lg:grid-cols-5"
              onSubmit={saveCommitment}>
              <label className="lg:col-span-2">
                <span className="mb-1 block text-sm font-bold">Commitment title *</span>
                <input className="input-comic" maxLength={160} required value={commitmentDraft.title} disabled={saving}
                  onChange={(event) => setCommitmentDraft((current) => ({ ...current, title: event.target.value }))} />
              </label>
              <label>
                <span className="mb-1 block text-sm font-bold">Day *</span>
                <select className="input-comic" required value={commitmentDraft.day} disabled={saving}
                  onChange={(event) => setCommitmentDraft((current) => ({
                    ...current,
                    day: event.target.value as PlannerWeekday | '',
                  }))}>
                  <option value="">Choose day</option>
                  {weekdays.map((day) => <option key={day.value} value={day.value}>{day.label}</option>)}
                </select>
              </label>
              <label>
                <span className="mb-1 block text-sm font-bold">Start *</span>
                <input className="input-comic" type="time" required value={commitmentDraft.start_time} disabled={saving}
                  onChange={(event) => setCommitmentDraft((current) => ({ ...current, start_time: event.target.value }))} />
              </label>
              <label>
                <span className="mb-1 block text-sm font-bold">End *</span>
                <input className="input-comic" type="time" required value={commitmentDraft.end_time} disabled={saving}
                  onChange={(event) => setCommitmentDraft((current) => ({ ...current, end_time: event.target.value }))} />
              </label>
              {commitmentError && <p className="text-sm text-tomato sm:col-span-2 lg:col-span-5" role="alert">{commitmentError}</p>}
              <div className="flex gap-2 sm:col-span-2 lg:col-span-5">
                <button type="submit" className="btn-comic-sm" disabled={saving}>
                  {editingCommitmentId ? 'Save commitment' : 'Add recurring commitment'}
                </button>
                {editingCommitmentId && (
                  <button type="button" className="btn-comic-secondary px-3 py-2 text-sm" onClick={cancelCommitmentEdit}>
                    Cancel edit
                  </button>
                )}
              </div>
            </form>

            <div className="mt-5 rounded-lg border-2 border-ink/15 p-3">
              <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                <h4 className="flex items-center gap-2 font-bold">
                  <CalendarClock size={18} className="text-cobalt" /> One-time calendar commitments
                </h4>
                <button type="button" className="btn-comic-secondary flex items-center gap-1 px-2 py-1 text-sm"
                  disabled={!loaded} onClick={onAddOneTimeCommitment}>
                  <Plus size={15} /> Add commitment
                </button>
              </div>
              {blockedEvents.length === 0 ? (
                <p className="text-sm text-ink-light">No one-time commitments marked as unavailable.</p>
              ) : (
                <ul className="space-y-2">
                  {blockedEvents.map((event) => (
                    <li key={event.id}>
                      <button type="button" className="w-full rounded border border-ink/15 p-2 text-left hover:bg-paper-dark"
                        onClick={() => onSelectEvent(event)}>
                        <span className="block font-bold">{event.title}</span>
                        <span className="text-sm text-ink-light">
                          {format(parseISO(event.date), 'EEE, MMM d, yyyy')} ·
                          {' '}{event.all_day
                            ? 'All day'
                            : event.start_time && event.end_time
                              ? `${event.start_time}–${event.end_time}`
                              : 'Time not set'}
                        </span>
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </section>

          <section aria-labelledby="revision-title">
            <h3 id="revision-title" className="mb-3 font-comic text-xl">Revision preferences</h3>
            <div className="grid gap-4 sm:grid-cols-2">
              <label>
                <span className="mb-1 block text-sm font-bold">Revision window before exam (days) *</span>
                <input className="input-comic" type="number" min="0" max="30" step="1" required
                  value={draft.revision_days_before_exam} disabled={saving}
                  onChange={(event) => updateDraft('revision_days_before_exam', event.target.value)} />
              </label>
              <label>
                <span className="mb-1 block text-sm font-bold">Preferred revision sessions per topic</span>
                <input className="input-comic" type="number" min="1" max="20" step="1"
                  value={draft.revision_sessions_per_topic} disabled={saving}
                  onChange={(event) => updateDraft('revision_sessions_per_topic', event.target.value)} />
              </label>
              <label className="flex items-center gap-2 font-bold">
                <input type="checkbox" className="h-4 w-4 accent-cobalt" checked={draft.reserve_day_before_exam}
                  disabled={saving} onChange={(event) => updateDraft('reserve_day_before_exam', event.target.checked)} />
                Reserve the day before an exam mainly for revision
              </label>
              <label className="flex items-center gap-2 font-bold">
                <input type="checkbox" className="h-4 w-4 accent-cobalt" checked={draft.buffer_between_major_sessions}
                  disabled={saving} onChange={(event) => updateDraft('buffer_between_major_sessions', event.target.checked)} />
                Include buffer time between major study sessions
              </label>
            </div>
          </section>

          <div className="flex flex-wrap items-center justify-between gap-3 border-t-2 border-ink/10 pt-4">
            <p className="text-sm text-ink-light">Your settings are private to your account.</p>
            <button type="submit" className="btn-comic" disabled={saving || !loaded}>
              {saving ? 'Saving…' : 'Save preferences'}
            </button>
          </div>
        </form>
      )}
    </section>
  )
}
