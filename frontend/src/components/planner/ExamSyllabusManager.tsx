import { useEffect, useMemo, useState } from 'react'
import { differenceInCalendarDays, format, parseISO, startOfDay } from 'date-fns'
import { CalendarDays, Clock3 } from 'lucide-react'
import {
  deleteExamConfiguration,
  getPlannerSubjects,
  getPlannerErrorMessage,
  saveExamConfiguration,
} from '@/services/plannerApi'
import {
  PLANNER_EVENT_TYPES,
  PLANNER_DIFFICULTY_ORDER,
  PlannerEvent,
  PlannerExamConfiguration,
  PlannerExamEventType,
  PlannerSubject,
} from '@/types/planner'

interface Props {
  events: PlannerEvent[]
  semester: number | null
  configurations: PlannerExamConfiguration[]
  configurationsLoading: boolean
  configurationsError: string
  onConfigurationChange: (configuration: PlannerExamConfiguration | null, eventId: string) => void
}

function isExamEvent(event: PlannerEvent): event is PlannerEvent & { event_type: PlannerExamEventType } {
  return ['university_exam', 'internal_exam', 'class_test', 'lab_exam'].includes(event.event_type)
}

export default function ExamSyllabusManager({
  events,
  semester,
  configurations,
  configurationsLoading,
  configurationsError,
  onConfigurationChange,
}: Props) {
  const examEvents = useMemo(
    () => events.filter(isExamEvent).sort((a, b) => a.date.localeCompare(b.date)),
    [events],
  )
  const [selectedEventId, setSelectedEventId] = useState('')
  const [subjects, setSubjects] = useState<PlannerSubject[]>([])
  const [selectedSubjectIds, setSelectedSubjectIds] = useState<string[]>([])
  const [selectedTopicIds, setSelectedTopicIds] = useState<string[]>([])
  const [loadingSubjects, setLoadingSubjects] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const selectedEvent = examEvents.find((event) => event.id === selectedEventId) ?? null
  const currentConfiguration = configurations.find(
    (configuration) => configuration.calendar_event_id === selectedEventId,
  )

  useEffect(() => {
    if (!examEvents.some((event) => event.id === selectedEventId)) {
      setSelectedEventId(examEvents[0]?.id ?? '')
    }
  }, [examEvents, selectedEventId])

  useEffect(() => {
    if (!semester) {
      setSubjects([])
      return
    }
    let active = true
    setSubjects([])
    setLoadingSubjects(true)
    setError('')
    getPlannerSubjects(semester)
      .then((result) => {
        if (active) setSubjects(result)
      })
      .catch((loadError: unknown) => {
        if (active) setError(getPlannerErrorMessage(loadError, 'Subjects could not be loaded for exam setup.'))
      })
      .finally(() => {
        if (active) setLoadingSubjects(false)
      })
    return () => {
      active = false
    }
  }, [semester])

  useEffect(() => {
    if (!selectedEventId) {
      setSelectedSubjectIds([])
      setSelectedTopicIds([])
      return
    }
    const configuration = configurations.find(
      (item) => item.calendar_event_id === selectedEventId,
    )
    setSelectedSubjectIds(configuration?.subject_ids ?? [])
    setSelectedTopicIds(configuration?.topic_ids ?? [])
    setError('')
    setMessage('')
  }, [configurations, selectedEventId])

  const availableUnits = useMemo(
    () => subjects
      .filter((subject) => selectedSubjectIds.includes(subject.id))
      .flatMap((subject) => subject.units.map((unit) => ({
        ...unit,
        subjectName: subject.name,
        topics: [...unit.topics]
          .sort((first, second) =>
            PLANNER_DIFFICULTY_ORDER[first.difficulty_level ?? 'medium'] -
            PLANNER_DIFFICULTY_ORDER[second.difficulty_level ?? 'medium'])
          .map((topic) => ({ ...topic, subjectName: subject.name, unitName: unit.name })),
      })))
      .filter((unit) => unit.topics.length > 0),
    [subjects, selectedSubjectIds],
  )
  const availableTopics = availableUnits.flatMap((unit) => unit.topics)
  const savedTopics = useMemo(
    () => subjects.flatMap((subject) => subject.units.flatMap((unit) =>
      unit.topics.map((topic) => ({ ...topic, subjectName: subject.name, unitName: unit.name })),
    )),
    [subjects],
  )

  const toggleSubject = (subjectId: string, checked: boolean) => {
    const nextIds = checked
      ? [...selectedSubjectIds, subjectId]
      : selectedSubjectIds.filter((id) => id !== subjectId)
    setSelectedSubjectIds(nextIds)
    if (!checked) {
      const subject = subjects.find((item) => item.id === subjectId)
      const removedTopicIds = new Set(subject?.units.flatMap((unit) => unit.topics.map((topic) => topic.id)) ?? [])
      setSelectedTopicIds((current) => current.filter((id) => !removedTopicIds.has(id)))
    }
  }

  const toggleTopic = (topicId: string, checked: boolean) => {
    setSelectedTopicIds((current) => checked
      ? [...current, topicId]
      : current.filter((id) => id !== topicId))
  }

  const toggleUnit = (topicIds: string[], checked: boolean) => {
    setSelectedTopicIds((current) => {
      const next = new Set(current)
      topicIds.forEach((topicId) => {
        if (checked) next.add(topicId)
        else next.delete(topicId)
      })
      return [...next]
    })
  }

  const save = async () => {
    if (!selectedEvent || selectedSubjectIds.length === 0 || selectedTopicIds.length === 0) return
    setSaving(true)
    setError('')
    setMessage('')
    try {
      const configuration = await saveExamConfiguration(selectedEvent.id, {
        title: selectedEvent.title,
        event_type: selectedEvent.event_type,
        event_date: selectedEvent.date,
        start_time: selectedEvent.start_time,
        end_time: selectedEvent.end_time,
        all_day: selectedEvent.all_day,
        subject_ids: selectedSubjectIds,
        topic_ids: selectedTopicIds,
      })
      onConfigurationChange(configuration, selectedEvent.id)
      setMessage('Exam syllabus saved.')
    } catch (saveError) {
      setError(getPlannerErrorMessage(saveError, 'Exam syllabus could not be saved.'))
    } finally {
      setSaving(false)
    }
  }

  const removeConfiguration = async () => {
    if (!selectedEvent || !currentConfiguration) return
    setSaving(true)
    setError('')
    setMessage('')
    try {
      await deleteExamConfiguration(selectedEvent.id)
      onConfigurationChange(null, selectedEvent.id)
      setSelectedSubjectIds([])
      setSelectedTopicIds([])
      setMessage('Exam syllabus configuration removed.')
    } catch (deleteError) {
      setError(getPlannerErrorMessage(deleteError, 'Exam syllabus configuration could not be removed.'))
    } finally {
      setSaving(false)
    }
  }

  return (
    <section className="comic-panel space-y-5 p-5 sm:p-6" aria-labelledby="exam-syllabus-title">
      <div>
        <h2 id="exam-syllabus-title" className="font-comic text-2xl">Exam subjects & syllabus</h2>
        <p className="text-sm text-ink-light">Connect exams from your calendar to the subjects and topics they cover.</p>
      </div>

      {configurationsError && (
        <p className="rounded-lg border-2 border-tomato p-3 text-sm text-tomato" role="alert">
          {configurationsError}
        </p>
      )}
      {error && <p className="rounded-lg border-2 border-tomato p-3 text-sm text-tomato" role="alert">{error}</p>}
      {message && <p className="rounded-lg border-2 border-teal p-3 text-sm text-teal" role="status">{message}</p>}

      {examEvents.length === 0 ? (
        <p className="rounded-lg border-2 border-dashed border-ink/30 p-5 text-center text-ink-light">
          Add a university exam, internal exam, class test, or lab examination to your calendar to configure its syllabus.
        </p>
      ) : (
        <>
          <label className="block">
            <span className="mb-1 block text-sm font-bold">Calendar exam *</span>
            <select className="input-comic" value={selectedEventId}
              onChange={(event) => setSelectedEventId(event.target.value)}>
              {examEvents.map((event) => {
                const typeLabel = PLANNER_EVENT_TYPES.find((type) => type.value === event.event_type)?.label
                return (
                  <option key={event.id} value={event.id}>
                    {format(parseISO(event.date), 'MMM d, yyyy')} · {event.title} · {typeLabel}
                  </option>
                )
              })}
            </select>
          </label>

          {selectedEvent && (
            <div className="rounded-lg border-2 border-cobalt/40 bg-cobalt/5 p-4">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <h3 className="font-bold">{selectedEvent.title}</h3>
                  <p className="mt-1 flex items-center gap-2 text-sm text-ink-light">
                    <CalendarDays size={15} />
                    {format(parseISO(selectedEvent.date), 'EEEE, MMM d, yyyy')}
                    <span aria-label="Days remaining">
                      {differenceInCalendarDays(parseISO(selectedEvent.date), startOfDay(new Date())) < 0
                        ? `· ${Math.abs(differenceInCalendarDays(parseISO(selectedEvent.date), startOfDay(new Date())))} days ago`
                        : differenceInCalendarDays(parseISO(selectedEvent.date), startOfDay(new Date())) === 0
                          ? '· Today'
                          : `· ${differenceInCalendarDays(parseISO(selectedEvent.date), startOfDay(new Date()))} days remaining`}
                    </span>
                  </p>
                  {!selectedEvent.all_day && selectedEvent.start_time && selectedEvent.end_time && (
                    <p className="mt-1 flex items-center gap-2 text-sm text-ink-light">
                      <Clock3 size={15} /> {selectedEvent.start_time}–{selectedEvent.end_time}
                    </p>
                  )}
                </div>
                {currentConfiguration && <span className="rounded-full bg-teal/10 px-3 py-1 text-xs font-bold text-teal">Configured</span>}
              </div>
            </div>
          )}

          {semester === null ? (
            <p className="text-sm text-ink-light">Select your current semester in Subjects & syllabus to choose exam subjects.</p>
          ) : loadingSubjects || configurationsLoading ? (
            <p className="text-sm text-ink-light">Loading exam configuration…</p>
          ) : subjects.length === 0 ? (
            <p className="rounded-lg border-2 border-dashed border-ink/30 p-4 text-sm text-ink-light">
              Add subjects and syllabus topics for semester {semester} before configuring an exam.
            </p>
          ) : (
            <>
              <fieldset className="space-y-2">
                <legend className="mb-2 font-bold">Subjects included *</legend>
                {subjects.map((subject) => (
                  <label key={subject.id} className="flex items-center gap-2 rounded border border-ink/15 p-2">
                    <input type="checkbox" className="h-4 w-4 accent-cobalt"
                      checked={selectedSubjectIds.includes(subject.id)}
                      onChange={(event) => toggleSubject(subject.id, event.target.checked)} />
                    <span>{subject.name}{subject.code ? ` · ${subject.code}` : ''}</span>
                  </label>
                ))}
              </fieldset>

              <fieldset className="space-y-2">
                <legend className="mb-2 font-bold">Syllabus topics *</legend>
                {availableTopics.length === 0 ? (
                  <p className="text-sm text-ink-light">
                    Select subjects with at least one configured topic.
                  </p>
                ) : (
                  <div className="space-y-3">
                    {availableUnits.map((unit) => {
                      const unitTopicIds = unit.topics.map((topic) => topic.id)
                      const allSelected = unitTopicIds.every((topicId) => selectedTopicIds.includes(topicId))
                      return (
                        <fieldset key={unit.id} className="rounded-lg border-2 border-ink/20 p-3">
                          <legend className="sr-only">{unit.subjectName} · {unit.name}</legend>
                          <label className="flex items-center gap-2 font-bold">
                            <input type="checkbox" className="h-4 w-4 accent-cobalt"
                              checked={allSelected}
                              onChange={(event) => toggleUnit(unitTopicIds, event.target.checked)} />
                            {unit.subjectName} · {unit.name} — select all topics
                          </label>
                          <div className="mt-2 space-y-2 pl-3 sm:pl-6">
                            {unit.topics.map((topic) => (
                              <label key={topic.id} className="flex items-start gap-2 rounded border border-ink/15 p-2">
                                <input type="checkbox" className="mt-1 h-4 w-4 accent-cobalt"
                                  checked={selectedTopicIds.includes(topic.id)}
                                  onChange={(event) => toggleTopic(topic.id, event.target.checked)} />
                                <span className="min-w-0">
                                  <span className="block font-bold">{topic.name}</span>
                                  <span className="block text-xs text-ink-light">
                                    {topic.difficulty_level ?? 'medium'}
                                    {topic.is_weak_area ? ' · Weak area' : ''}
                                    {topic.status === 'completed' ? ' · Completed' : ''}
                                  </span>
                                </span>
                              </label>
                            ))}
                          </div>
                        </fieldset>
                      )
                    })}
                  </div>
                )}
              </fieldset>

              <div className="flex flex-wrap gap-3">
                <button type="button" className="btn-comic-sm"
                  disabled={saving || configurationsLoading || Boolean(configurationsError) || Boolean(error) || !selectedSubjectIds.length || !selectedTopicIds.length}
                  onClick={() => void save()}>
                  {saving ? 'Saving…' : 'Save exam syllabus'}
                </button>
                {currentConfiguration && (
                  <button type="button" className="btn-comic-secondary px-3 py-2 text-sm text-tomato"
                    disabled={saving} onClick={() => void removeConfiguration()}>
                    Remove configuration
                  </button>
                )}
              </div>
            </>
          )}

          {currentConfiguration && (
            <div className="rounded-lg border-2 border-ink/20 p-4">
              <h3 className="mb-2 font-bold">Saved syllabus</h3>
              <ul className="list-inside list-disc space-y-1 text-sm">
                {savedTopics
                  .filter((topic) => currentConfiguration.topic_ids.includes(topic.id))
                  .map((topic) => (
                    <li key={topic.id}>{topic.subjectName} · {topic.unitName} · {topic.name}</li>
                  ))}
              </ul>
            </div>
          )}
        </>
      )}
    </section>
  )
}
