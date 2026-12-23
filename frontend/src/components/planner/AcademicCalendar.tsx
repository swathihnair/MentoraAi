import { useState } from 'react'
import {
  addMonths,
  format,
  isSameDay,
  isSameMonth,
  isToday,
  parseISO,
  startOfMonth,
  subMonths,
} from 'date-fns'
import { CalendarDays, ChevronLeft, ChevronRight, Plus } from 'lucide-react'
import { getCalendarDays, groupPlannerEventsByDate } from '@/services/plannerEvents'
import {
  PLANNER_EVENT_COLORS,
  PLANNER_EVENT_TYPES,
  PlannerEvent,
} from '@/types/planner'

interface Props {
  events: PlannerEvent[]
  selectedDate: string
  onSelectDate: (date: string) => void
  onAddEvent: (date: string) => void
  onSelectEvent: (event: PlannerEvent) => void
}

const weekdays = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

export default function AcademicCalendar({
  events,
  selectedDate,
  onSelectDate,
  onAddEvent,
  onSelectEvent,
}: Props) {
  const [displayMonth, setDisplayMonth] = useState(() => startOfMonth(new Date()))
  const days = getCalendarDays(displayMonth)
  const eventsByDate = groupPlannerEventsByDate(events)
  const selectedDateValue = parseISO(selectedDate)

  return (
    <section className="comic-panel p-4 sm:p-6" aria-label="Academic calendar">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <button
            type="button"
            className="rounded-md border-2 border-ink p-2 hover:bg-paper-dark"
            aria-label="Previous month"
            onClick={() => setDisplayMonth((current) => subMonths(current, 1))}
          >
            <ChevronLeft size={20} />
          </button>
          <h2 className="min-w-40 text-center font-comic text-2xl sm:text-3xl" aria-live="polite">
            {format(displayMonth, 'MMMM yyyy')}
          </h2>
          <button
            type="button"
            className="rounded-md border-2 border-ink p-2 hover:bg-paper-dark"
            aria-label="Next month"
            onClick={() => setDisplayMonth((current) => addMonths(current, 1))}
          >
            <ChevronRight size={20} />
          </button>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            className="btn-comic-secondary px-3 py-2 text-sm"
            onClick={() => {
              const today = new Date()
              setDisplayMonth(startOfMonth(today))
              onSelectDate(format(today, 'yyyy-MM-dd'))
            }}
          >
            Today
          </button>
          <button
            type="button"
            className="btn-comic-sm flex items-center gap-2 px-3 py-2"
            onClick={() => onAddEvent(selectedDate)}
          >
            <Plus size={17} />
            Add event
          </button>
        </div>
      </div>

      <div className="overflow-x-auto">
        <div className="min-w-[760px]">
          <div className="grid grid-cols-7 border-b-2 border-ink">
            {weekdays.map((weekday) => (
              <div key={weekday} className="py-2 text-center text-sm font-bold">{weekday}</div>
            ))}
          </div>
          <div className="grid grid-cols-7">
            {days.map((day) => {
              const dateKey = format(day, 'yyyy-MM-dd')
              const dayEvents = eventsByDate[dateKey] || []
              const currentMonth = isSameMonth(day, displayMonth)
              const selected = isSameDay(day, selectedDateValue)
              return (
                <div
                  key={dateKey}
                  className={`min-h-32 border-b border-r border-ink/20 p-1.5 sm:p-2 ${
                    currentMonth ? 'bg-paper' : 'bg-paper-dark/60 text-ink-light'
                  } ${selected ? 'ring-2 ring-inset ring-cobalt' : ''}`}
                >
                  <div className="mb-1 flex items-center justify-between">
                    <button
                      type="button"
                      className={`flex h-8 w-8 items-center justify-center rounded-full text-sm font-bold ${
                        isToday(day) ? 'bg-mustard text-ink ring-2 ring-ink' : 'hover:bg-cobalt/10'
                      } ${selected && !isToday(day) ? 'bg-cobalt text-white' : ''}`}
                      aria-label={`Add event on ${format(day, 'EEEE, MMMM d, yyyy')}`}
                      onClick={() => {
                        onSelectDate(dateKey)
                        onAddEvent(dateKey)
                      }}
                    >
                      {format(day, 'd')}
                    </button>
                    {dayEvents.length > 0 && (
                      <span className="text-xs text-ink-light">{dayEvents.length} event{dayEvents.length === 1 ? '' : 's'}</span>
                    )}
                  </div>
                  <div className="max-h-24 space-y-1 overflow-y-auto">
                    {dayEvents.map((event) => {
                      const eventType = PLANNER_EVENT_TYPES.find((type) => type.value === event.event_type)
                      return (
                        <button
                          key={event.id}
                          type="button"
                          title={`${eventType?.label ?? 'Academic event'}: ${event.title}${event.blocks_study ? ' (Unavailable for study)' : ''}`}
                          className={`block w-full truncate rounded border px-1.5 py-1 text-left text-xs font-bold ${PLANNER_EVENT_COLORS[event.event_type]}`}
                          onClick={() => onSelectEvent(event)}
                        >
                          {event.title}{event.blocks_study ? ' · Blocked' : ''}
                        </button>
                      )
                    })}
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      </div>
      <p className="mt-3 flex items-center gap-2 text-xs text-ink-light">
        <CalendarDays size={14} />
        Select a date to add an event. Event colours identify their category.
      </p>
    </section>
  )
}
