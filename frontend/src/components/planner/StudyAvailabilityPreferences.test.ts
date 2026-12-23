import { describe, expect, it } from 'vitest'
import { minutesAt } from '@/components/planner/StudyAvailabilityPreferences'

describe('study availability time parsing', () => {
  it('accepts minute values serialized with zero seconds by the API', () => {
    expect(minutesAt('09:00')).toBe(540)
    expect(minutesAt('09:00:00')).toBe(540)
    expect(minutesAt('09:00:00.000000')).toBe(540)
  })

  it('rejects invalid times and non-zero seconds unsupported by the form', () => {
    expect(minutesAt('24:00')).toBeNull()
    expect(minutesAt('09:00:01')).toBeNull()
  })
})
