import { FormEvent, useEffect, useState } from 'react'
import { isValid, parse, format } from 'date-fns'
import { X } from 'lucide-react'
import {
  PLANNER_EVENT_TYPES,
  PLANNER_PRIORITIES,
  PlannerEvent,
  PlannerEventInput,
  PlannerEventType,
  PlannerPriority,
} from '@/types/planner'

interface Props {
  event: PlannerEvent | null
  initialDate: string
  onSave: (event: PlannerEventInput) => void
  onDelete?: () => void
  onClose: () => void
  defaultBlocksStudy?: boolean
  defaultEventType?: PlannerEventType
}

interface EventForm {
  title: string
  event_type: PlannerEventType
  subject: string
  date: string
  start_time: string
  end_time: string
  all_day: boolean
  description: string
  priority: PlannerPriority
  blocks_study: boolean
}

function formFromEvent(
  event: PlannerEvent | null,
  initialDate: string,
  defaultBlocksStudy: boolean,
  defaultEventType: PlannerEventType,
): EventForm {
  return {
    title: event?.title ?? '',
    event_type: event?.event_type ?? defaultEventType,
    subject: event?.subject ?? '',
    date: event?.date ?? initialDate,
    start_time: event?.start_time ?? '09:00',
    end_time: event?.end_time ?? '10:00',
    all_day: event?.all_day ?? false,
    description: event?.description ?? '',
    priority: event?.priority ?? 'medium',
    blocks_study: event?.blocks_study ?? defaultBlocksStudy,
  }
}

export default function PlannerEventModal({
  event,
  initialDate,
  onSave,
  onDelete,
  onClose,
  defaultBlocksStudy = false,
  defaultEventType = 'university_exam',
}: Props) {
  const [form, setForm] = useState(() =>
    formFromEvent(event, initialDate, defaultBlocksStudy, defaultEventType))
  const [error, setError] = useState('')

  useEffect(() => {
    const handleKeyDown = (keyboardEvent: KeyboardEvent) => {
      if (keyboardEvent.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [onClose])

  const update = <K extends keyof EventForm>(key: K, value: EventForm[K]) => {
    setForm((current) => ({ ...current, [key]: value }))
  }

  const save = (submitEvent: FormEvent<HTMLFormElement>) => {
    submitEvent.preventDefault()
    setError('')

    const date = parse(form.date, 'yyyy-MM-dd', new Date())
    if (!isValid(date) || format(date, 'yyyy-MM-dd') !== form.date) {
      setError('Enter a valid event date.')
      return
    }

    if (!form.title.trim()) {
      setError('Enter an event title.')
      return
    }

    if (form.event_type !== 'personal_study_target' && !form.subject.trim()) {
      setError('Enter the subject for this academic event.')
      return
    }

    if (!form.all_day) {
      const validTime = (value: string) => {
        const parsed = parse(value, 'HH:mm', new Date())
        return isValid(parsed) && format(parsed, 'HH:mm') === value
      }
      if (!validTime(form.start_time) || !validTime(form.end_time)) {
        setError('Enter valid start and end times.')
        return
      }
      if (form.end_time <= form.start_time) {
        setError('End time must be later than start time.')
        return
      }
    }

    onSave({
      title: form.title.trim(),
      event_type: form.event_type,
      subject: form.subject.trim() || undefined,
      date: form.date,
      start_time: form.all_day ? undefined : form.start_time,
      end_time: form.all_day ? undefined : form.end_time,
      all_day: form.all_day,
      description: form.description.trim() || undefined,
      priority: form.priority,
      blocks_study: form.blocks_study,
    })
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-ink/60 p-4"
      onMouseDown={(mouseEvent) => {
        if (mouseEvent.target === mouseEvent.currentTarget) onClose()
      }}
    >
      <section
        className="comic-panel w-full max-w-2xl max-h-[90vh] overflow-y-auto p-5 sm:p-7"
        role="dialog"
        aria-modal="true"
        aria-labelledby="planner-event-modal-title"
      >
        <div className="mb-5 flex items-start justify-between gap-4">
          <div>
            <h2 id="planner-event-modal-title" className="font-comic text-3xl">
              {event ? 'Edit calendar event' : defaultBlocksStudy ? 'Add one-time commitment' : 'Add academic event'}
            </h2>
            <p className="text-sm text-ink-light">Add it to your calendar and upcoming events.</p>
          </div>
          <button type="button" className="rounded-md p-2 hover:bg-paper-dark" onClick={onClose} aria-label="Close">
            <X size={22} />
          </button>
        </div>

        <form className="space-y-4" onSubmit={save}>
          <label className="block">
            <span className="mb-1 block text-sm font-bold">Event title *</span>
            <input
              className="input-comic"
              required
              maxLength={160}
              value={form.title}
              onChange={(changeEvent) => update('title', changeEvent.target.value)}
              autoFocus
            />
          </label>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="mb-1 block text-sm font-bold">Event type *</span>
              <select
                className="input-comic"
                value={form.event_type}
                onChange={(changeEvent) => update('event_type', changeEvent.target.value as PlannerEventType)}
              >
                {PLANNER_EVENT_TYPES.map((type) => (
                  <option key={type.value} value={type.value}>{type.label}</option>
                ))}
              </select>
            </label>
            <label className="block">
              <span className="mb-1 block text-sm font-bold">
                Subject {form.event_type !== 'personal_study_target' ? '*' : '(optional)'}
              </span>
              <input
                className="input-comic"
                required={form.event_type !== 'personal_study_target'}
                maxLength={120}
                value={form.subject}
                onChange={(changeEvent) => update('subject', changeEvent.target.value)}
              />
            </label>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="mb-1 block text-sm font-bold">Date *</span>
              <input
                className="input-comic"
                type="date"
                required
                value={form.date}
                onChange={(changeEvent) => update('date', changeEvent.target.value)}
              />
            </label>
            <label className="block">
              <span className="mb-1 block text-sm font-bold">Priority *</span>
              <select
                className="input-comic"
                value={form.priority}
                onChange={(changeEvent) => update('priority', changeEvent.target.value as PlannerPriority)}
              >
                {PLANNER_PRIORITIES.map((priority) => (
                  <option key={priority} value={priority}>
                    {priority.charAt(0).toUpperCase() + priority.slice(1)}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <label className="flex items-center gap-3 font-bold">
            <input
              type="checkbox"
              checked={form.all_day}
              onChange={(changeEvent) => update('all_day', changeEvent.target.checked)}
              className="h-5 w-5 accent-cobalt"
            />
            All-day event
          </label>

          <label className="flex items-start gap-3 rounded-lg border-2 border-ink/15 p-3 font-bold">
            <input
              type="checkbox"
              checked={form.blocks_study}
              onChange={(changeEvent) => update('blocks_study', changeEvent.target.checked)}
              className="mt-0.5 h-5 w-5 accent-tomato"
            />
            <span>
              Unavailable for study
              <span className="mt-1 block text-sm font-normal text-ink-light">
                The timetable should treat this calendar event as a blocked period.
              </span>
            </span>
          </label>

          {!form.all_day && (
            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block">
                <span className="mb-1 block text-sm font-bold">Start time *</span>
                <input
                  className="input-comic"
                  type="time"
                  required
                  value={form.start_time}
                  onChange={(changeEvent) => update('start_time', changeEvent.target.value)}
                />
              </label>
              <label className="block">
                <span className="mb-1 block text-sm font-bold">End time *</span>
                <input
                  className="input-comic"
                  type="time"
                  required
                  value={form.end_time}
                  onChange={(changeEvent) => update('end_time', changeEvent.target.value)}
                />
              </label>
            </div>
          )}

          <label className="block">
            <span className="mb-1 block text-sm font-bold">Description</span>
            <textarea
              className="input-comic min-h-24"
              maxLength={2000}
              value={form.description}
              onChange={(changeEvent) => update('description', changeEvent.target.value)}
            />
          </label>

          {error && (
            <p className="rounded-lg border-2 border-tomato p-3 text-sm text-tomato" role="alert">{error}</p>
          )}

          <div className="flex flex-wrap justify-between gap-3 border-t-2 border-ink/10 pt-4">
            <div>
              {event && onDelete && (
                <button type="button" className="btn-comic-secondary text-tomato" onClick={onDelete}>
                  Delete event
                </button>
              )}
            </div>
            <div className="flex flex-wrap justify-end gap-3">
              <button type="button" className="btn-comic-secondary" onClick={onClose}>Cancel</button>
              <button type="submit" className="btn-comic">{event ? 'Save changes' : 'Add event'}</button>
            </div>
          </div>
        </form>
      </section>
    </div>
  )
}
