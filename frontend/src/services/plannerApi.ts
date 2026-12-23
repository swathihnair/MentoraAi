import axios from 'axios'
import api from '@/services/api'
import {
  PlannerDifficulty,
  PlannerExamEventType,
  PlannerExamConfiguration,
  PlannerSubject,
  PlannerSubjectUnit,
  PlannerTopic,
  PlannerTopicStatus,
  StudyAvailabilityPreferences,
  StudyAvailabilityPreferencesInput,
} from '@/types/planner'

export function getPlannerErrorMessage(error: unknown, fallback: string): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail)) {
      const messages = detail
        .map((item) => typeof item === 'object' && item !== null && 'msg' in item && typeof item.msg === 'string'
          ? item.msg
          : null)
        .filter((message): message is string => message !== null)
      if (messages.length > 0) return messages.join(' ')
    }
  }
  return fallback
}

export interface PlannerSubjectInput {
  name: string
  code?: string | null
  semester: number
  credits?: number | null
  difficulty_level: PlannerDifficulty
  description?: string | null
}

export interface PlannerTopicInput {
  name: string
  description?: string
  difficulty_level: PlannerDifficulty
}

export interface ExamConfigurationInput {
  title: string
  event_type: PlannerExamEventType
  event_date: string
  start_time?: string
  end_time?: string
  all_day: boolean
  subject_ids: string[]
  topic_ids: string[]
}

export async function getPlannerSubjects(semester: number): Promise<PlannerSubject[]> {
  const response = await api.client.get<PlannerSubject[]>('/planner/subjects', { params: { semester } })
  return response.data
}

export async function createPlannerSubject(input: PlannerSubjectInput): Promise<PlannerSubject> {
  const response = await api.client.post<PlannerSubject>('/planner/subjects', input)
  return response.data
}

export async function updatePlannerSubject(
  subjectId: string,
  input: Partial<PlannerSubjectInput>,
): Promise<PlannerSubject> {
  const response = await api.client.put<PlannerSubject>(`/planner/subjects/${subjectId}`, input)
  return response.data
}

export async function deletePlannerSubject(subjectId: string): Promise<void> {
  await api.client.delete(`/planner/subjects/${subjectId}`)
}

export async function createPlannerUnit(subjectId: string, name: string): Promise<PlannerSubjectUnit> {
  const response = await api.client.post<PlannerSubjectUnit>(`/planner/subjects/${subjectId}/units`, { name })
  return response.data
}

export async function createPlannerTopic(unitId: string, input: PlannerTopicInput): Promise<PlannerTopic> {
  const response = await api.client.post<PlannerTopic>(`/planner/units/${unitId}/topics`, input)
  return response.data
}

export async function updatePlannerTopic(
  topicId: string,
  input: Partial<Pick<PlannerTopic, 'name' | 'description' | 'difficulty_level' | 'status' | 'is_weak_area'>>,
): Promise<PlannerTopic> {
  const response = await api.client.put<PlannerTopic>(`/planner/topics/${topicId}`, input)
  return response.data
}

export async function deletePlannerTopic(topicId: string): Promise<void> {
  await api.client.delete(`/planner/topics/${topicId}`)
}

export async function getExamConfigurations(): Promise<PlannerExamConfiguration[]> {
  const response = await api.client.get<PlannerExamConfiguration[]>('/planner/exam-configurations')
  return response.data
}

export async function saveExamConfiguration(
  calendarEventId: string,
  input: ExamConfigurationInput,
): Promise<PlannerExamConfiguration> {
  const response = await api.client.put<PlannerExamConfiguration>(
    `/planner/calendar-events/${calendarEventId}/exam-configuration`,
    input,
  )
  return response.data
}

export async function deleteExamConfiguration(calendarEventId: string): Promise<void> {
  await api.client.delete(`/planner/calendar-events/${calendarEventId}/exam-configuration`)
}

export async function getStudyAvailabilityPreferences(): Promise<StudyAvailabilityPreferences | null> {
  const response = await api.client.get<StudyAvailabilityPreferences | null>('/planner/availability')
  return response.data
}

export async function saveStudyAvailabilityPreferences(
  input: StudyAvailabilityPreferencesInput,
): Promise<StudyAvailabilityPreferences> {
  const response = await api.client.put<StudyAvailabilityPreferences>('/planner/availability', input)
  return response.data
}
