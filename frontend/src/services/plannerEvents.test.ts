import { format } from 'date-fns'
import { describe, expect, it } from 'vitest'
import {
  createPlannerEvent,
  deletePlannerEvent,
  findUnavailableEventConflict,
  getCalendarDays,
  getUpcomingPlannerEvents,
  groupPlannerEventsByDate,
  loadPlannerEvents,
  savePlannerEvents,
  updatePlannerEvent,
} from '@/services/plannerEvents'
import { PlannerEvent, PlannerEventInput } from '@/types/planner'

const eventInput: PlannerEventInput = {
  title: 'Algorithms exam',
  event_type: 'university_exam',
  subject: 'Algorithms',
  date: '2026-12-24',
  start_time: '09:00',
  end_time: '11:00',
  all_day: false,
  priority: 'high',
}

function makeEvent(id: string, input = eventInput): PlannerEvent {
  return {
    ...input,
    id,
    created_at: '2026-12-01T00:00:00.000Z',
    updated_at: '2026-12-01T00:00:00.000Z',
  }
}

describe('planner event helpers', () => {
  it('aligns every month grid to Monday and includes complete weeks', () => {
    const days = getCalendarDays(new Date(2026, 2, 1))

    expect(days).toHaveLength(42)
    expect(days[0].getDay()).toBe(1)
    expect(format(days[0], 'yyyy-MM-dd')).toBe('2026-02-23')
    expect(format(days[days.length - 1], 'yyyy-MM-dd')).toBe('2026-04-05')
  })

  it('groups multiple events under their calendar date', () => {
    const grouped = groupPlannerEventsByDate([
      makeEvent('exam'),
      makeEvent('test', { ...eventInput, title: 'Class test' }),
    ])

    expect(grouped['2026-12-24']).toHaveLength(2)
    expect(grouped['2026-12-24'].map((event) => event.id)).toEqual(['exam', 'test'])
  })

  it('sorts upcoming events by date and then start time, excluding past dates', () => {
    const events = [
      makeEvent('later', { ...eventInput, date: '2026-12-27', start_time: '12:00' }),
      makeEvent('past', { ...eventInput, date: '2026-12-22' }),
      makeEvent('evening', { ...eventInput, date: '2026-12-23', start_time: '14:00' }),
      makeEvent('morning', { ...eventInput, date: '2026-12-23', start_time: '08:00' }),
    ]

    expect(getUpcomingPlannerEvents(events, new Date(2026, 11, 23)).map((event) => event.id))
      .toEqual(['morning', 'evening', 'later'])
  })

  it('adds, edits, and deletes events while preserving creation time', () => {
    const created = createPlannerEvent([], eventInput, 'event-1', '2026-12-01T00:00:00.000Z')
    const edited = updatePlannerEvent(
      created,
      'event-1',
      { ...eventInput, title: 'Updated exam' },
      '2026-12-02T00:00:00.000Z',
    )

    expect(edited[0].title).toBe('Updated exam')
    expect(edited[0].created_at).toBe('2026-12-01T00:00:00.000Z')
    expect(edited[0].updated_at).toBe('2026-12-02T00:00:00.000Z')
    expect(deletePlannerEvent(edited, 'event-1')).toEqual([])
  })

  it('detects overlapping one-time unavailable events without treating adjacent periods as overlaps', () => {
    const blocked = makeEvent('blocked', {
      ...eventInput,
      date: '2026-12-24',
      start_time: '09:00',
      end_time: '11:00',
      blocks_study: true,
    })
    const overlap = { ...eventInput, date: '2026-12-24', start_time: '10:30', end_time: '11:30', blocks_study: true }
    const adjacent = { ...eventInput, date: '2026-12-24', start_time: '11:00', end_time: '12:00', blocks_study: true }

    expect(findUnavailableEventConflict([blocked], overlap)?.id).toBe('blocked')
    expect(findUnavailableEventConflict([blocked], adjacent)).toBeUndefined()
    expect(findUnavailableEventConflict([blocked], overlap, 'blocked')).toBeUndefined()
  })

  it('persists events and restores them after a reload', () => {
    const values = new Map<string, string>()
    const storage = {
      getItem: (key: string) => values.get(key) ?? null,
      setItem: (key: string, value: string) => values.set(key, value),
    }
    const events = [makeEvent('event-1', { ...eventInput, blocks_study: true })]

    expect(loadPlannerEvents(storage, 'planner')).toEqual([])
    savePlannerEvents(storage, 'planner', events)
    expect(loadPlannerEvents(storage, 'planner')).toEqual(events)
  })
})
