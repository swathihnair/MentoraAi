import {
  eachDayOfInterval,
  endOfMonth,
  endOfWeek,
  isBefore,
  parseISO,
  startOfDay,
  startOfMonth,
  startOfWeek,
} from 'date-fns'
import { isPlannerEvent, PlannerEvent, PlannerEventInput } from '@/types/planner'

export interface PlannerStorage {
  getItem: (key: string) => string | null
  setItem: (key: string, value: string) => void
}

export function getCalendarDays(month: Date): Date[] {
  return eachDayOfInterval({
    start: startOfWeek(startOfMonth(month), { weekStartsOn: 1 }),
    end: endOfWeek(endOfMonth(month), { weekStartsOn: 1 }),
  })
}

export function groupPlannerEventsByDate(events: PlannerEvent[]): Record<string, PlannerEvent[]> {
  return events.reduce<Record<string, PlannerEvent[]>>((grouped, event) => {
    grouped[event.date] = [...(grouped[event.date] || []), event]
    return grouped
  }, {})
}

export function getUpcomingPlannerEvents(events: PlannerEvent[], today = new Date()): PlannerEvent[] {
  return events
    .filter((event) => !isBefore(parseISO(event.date), startOfDay(today)))
    .sort((first, second) =>
      first.date.localeCompare(second.date) ||
      (first.start_time ?? '').localeCompare(second.start_time ?? '')
    )
}

export function findUnavailableEventConflict(
  events: PlannerEvent[],
  input: PlannerEventInput,
  ignoredEventId?: string,
): PlannerEvent | undefined {
  if (!input.blocks_study) return undefined
  return events.find((event) => {
    if (event.id === ignoredEventId || !event.blocks_study || event.date !== input.date) return false
    if (input.all_day || event.all_day) return true
    if (!input.start_time || !input.end_time || !event.start_time || !event.end_time) return false
    return input.start_time < event.end_time && event.start_time < input.end_time
  })
}

export function createPlannerEvent(
  events: PlannerEvent[],
  input: PlannerEventInput,
  id: string,
  now: string,
): PlannerEvent[] {
  return [...events, { ...input, id, created_at: now, updated_at: now }]
}

export function updatePlannerEvent(
  events: PlannerEvent[],
  id: string,
  input: PlannerEventInput,
  now: string,
): PlannerEvent[] {
  return events.map((event) =>
    event.id === id ? { ...event, ...input, updated_at: now } : event
  )
}

export function deletePlannerEvent(events: PlannerEvent[], id: string): PlannerEvent[] {
  return events.filter((event) => event.id !== id)
}

export function loadPlannerEvents(storage: PlannerStorage, key: string): PlannerEvent[] {
  const stored = storage.getItem(key)
  if (stored === null) return []

  const parsed: unknown = JSON.parse(stored)
  if (!Array.isArray(parsed) || !parsed.every(isPlannerEvent)) {
    throw new Error('Saved planner events have an invalid format.')
  }
  return parsed
}

export function savePlannerEvents(storage: PlannerStorage, key: string, events: PlannerEvent[]): void {
  storage.setItem(key, JSON.stringify(events))
}
