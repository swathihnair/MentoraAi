export const PLANNER_EVENT_TYPES = [
  { value: 'university_exam', label: 'University examination' },
  { value: 'internal_exam', label: 'Internal examination' },
  { value: 'class_test', label: 'Class test' },
  { value: 'assignment_deadline', label: 'Assignment deadline' },
  { value: 'lab_exam', label: 'Lab examination' },
  { value: 'seminar', label: 'Seminar' },
  { value: 'project_review', label: 'Project review' },
  { value: 'personal_study_target', label: 'Personal study target' },
] as const

export type PlannerEventType = typeof PLANNER_EVENT_TYPES[number]['value']

export const PLANNER_PRIORITIES = ['low', 'medium', 'high'] as const
export type PlannerPriority = typeof PLANNER_PRIORITIES[number]

export interface PlannerEventInput {
  title: string
  event_type: PlannerEventType
  subject?: string
  date: string
  start_time?: string
  end_time?: string
  all_day: boolean
  description?: string
  priority: PlannerPriority
  blocks_study?: boolean
}

export interface PlannerEvent extends PlannerEventInput {
  id: string
  created_at: string
  updated_at: string
}

export type PlannerDifficulty = 'easy' | 'medium' | 'hard'
export const PLANNER_DIFFICULTY_ORDER: Record<PlannerDifficulty, number> = {
  hard: 0,
  medium: 1,
  easy: 2,
}
export type PlannerTopicStatus = 'not_started' | 'in_progress' | 'completed'
export type PlannerExamEventType = Extract<
  PlannerEventType,
  'university_exam' | 'internal_exam' | 'class_test' | 'lab_exam'
>

export interface PlannerTopic {
  id: string
  unit_id: string | null
  name: string
  description: string | null
  difficulty_level: PlannerDifficulty | null
  status: PlannerTopicStatus
  is_weak_area: boolean
}

export interface PlannerSubjectUnit {
  id: string
  name: string
  topics: PlannerTopic[]
}

export interface PlannerSubject {
  id: string
  name: string
  code: string | null
  semester: number | null
  credits: number | null
  difficulty_level: PlannerDifficulty | null
  description: string | null
  units: PlannerSubjectUnit[]
}

export interface PlannerExamConfiguration {
  id: string
  calendar_event_id: string
  title: string
  event_type: PlannerExamEventType
  event_date: string
  subject_ids: string[]
  topic_ids: string[]
}

export type PlannerWeekday =
  | 'monday'
  | 'tuesday'
  | 'wednesday'
  | 'thursday'
  | 'friday'
  | 'saturday'
  | 'sunday'

export type PreferredStudyPeriod = 'morning' | 'afternoon' | 'evening' | 'night'

export interface PlannerAvailabilitySlot {
  start_time: string
  end_time: string
}

export interface PlannerDayAvailability {
  day: PlannerWeekday
  enabled: boolean
  slots: PlannerAvailabilitySlot[]
}

export interface PlannerRecurringUnavailablePeriod {
  id: string
  title: string
  day: PlannerWeekday
  start_time: string
  end_time: string
}

export interface StudyAvailabilityPreferencesInput {
  weekly_availability: PlannerDayAvailability[]
  recurring_unavailable_periods: PlannerRecurringUnavailablePeriod[]
  max_daily_study_minutes: number
  preferred_min_session_minutes: number
  preferred_max_session_minutes: number
  break_duration_minutes: number
  max_continuous_study_minutes: number
  preferred_study_periods: PreferredStudyPeriod[]
  revision_days_before_exam: number
  reserve_day_before_exam: boolean
  revision_sessions_per_topic: number | null
  buffer_between_major_sessions: boolean
}

export interface StudyAvailabilityPreferences extends StudyAvailabilityPreferencesInput {
  id: string
  created_at: string
  updated_at: string
}

export const PLANNER_EVENT_COLORS: Record<PlannerEventType, string> = {
  university_exam: 'border-tomato bg-tomato text-white',
  internal_exam: 'border-tomato bg-tomato/10 text-tomato',
  class_test: 'border-mustard bg-mustard/20 text-ink',
  assignment_deadline: 'border-cobalt bg-cobalt/10 text-cobalt',
  lab_exam: 'border-cobalt bg-cobalt text-white',
  seminar: 'border-teal bg-teal/10 text-teal',
  project_review: 'border-teal bg-teal text-white',
  personal_study_target: 'border-ink bg-paper-dark text-ink',
}

export const PLANNER_PRIORITY_COLORS: Record<PlannerPriority, string> = {
  low: 'text-teal',
  medium: 'text-ink',
  high: 'text-tomato',
}

export function isPlannerEvent(value: unknown): value is PlannerEvent {
  if (typeof value !== 'object' || value === null) return false
  const event = value as Partial<PlannerEvent>
  const eventTypes: readonly string[] = PLANNER_EVENT_TYPES.map(({ value: type }) => type)
  const priorities: readonly string[] = PLANNER_PRIORITIES

  return typeof event.id === 'string' &&
    typeof event.title === 'string' &&
    typeof event.event_type === 'string' &&
    eventTypes.includes(event.event_type) &&
    typeof event.date === 'string' &&
    /^\d{4}-\d{2}-\d{2}$/.test(event.date) &&
    typeof event.all_day === 'boolean' &&
    typeof event.priority === 'string' &&
    priorities.includes(event.priority) &&
    typeof event.created_at === 'string' &&
    typeof event.updated_at === 'string' &&
    (event.subject === undefined || typeof event.subject === 'string') &&
    (event.start_time === undefined || typeof event.start_time === 'string') &&
    (event.end_time === undefined || typeof event.end_time === 'string') &&
    (event.description === undefined || typeof event.description === 'string') &&
    (event.blocks_study === undefined || typeof event.blocks_study === 'boolean')
}
