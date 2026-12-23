import { useEffect, useMemo, useRef, useState } from 'react'
import { format, parseISO } from 'date-fns'
import { AlertTriangle, Calendar, Plus } from 'lucide-react'
import AcademicCalendar from '@/components/planner/AcademicCalendar'
import ExamSyllabusManager from '@/components/planner/ExamSyllabusManager'
import PlannerEventModal from '@/components/planner/PlannerEventModal'
import PlannerSubjects from '@/components/planner/PlannerSubjects'
import StudyAvailabilityPreferences from '@/components/planner/StudyAvailabilityPreferences'
import { useAuth } from '@/context/AuthContext'
import api from '@/services/api'
import {
  PLANNER_EVENT_COLORS,
  PLANNER_EVENT_TYPES,
  PLANNER_PRIORITY_COLORS,
  PlannerEvent,
  PlannerEventInput,
  PlannerExamEventType,
} from '@/types/planner'
import {
  deleteExamConfiguration,
  getExamConfigurations,
  getPlannerErrorMessage,
  saveExamConfiguration,
} from '@/services/plannerApi'
import {
  createPlannerEvent,
  deletePlannerEvent,
  findUnavailableEventConflict,
  getUpcomingPlannerEvents,
  loadPlannerEvents,
  savePlannerEvents,
  updatePlannerEvent,
} from '@/services/plannerEvents'

function isExamEventType(eventType: PlannerEvent['event_type']): eventType is PlannerExamEventType {
  return ['university_exam', 'internal_exam', 'class_test', 'lab_exam'].includes(eventType)
}

function getEventTypeLabel(eventType: PlannerEvent['event_type']) {
  return PLANNER_EVENT_TYPES.find((type) => type.value === eventType)?.label ?? 'Academic event'
}

export default function StudyPlanner() {
  const { user } = useAuth()
  const storageKey = user ? `mentora:planner-events:${user.id}` : null
  const [events, setEvents] = useState<PlannerEvent[]>([])
  const [loadedStorageKey, setLoadedStorageKey] = useState<string | null>(null)
  const [storageError, setStorageError] = useState('')
  const [selectedDate, setSelectedDate] = useState(() => format(new Date(), 'yyyy-MM-dd'))
  const [modalDate, setModalDate] = useState<string | null>(null)
  const [editingEvent, setEditingEvent] = useState<PlannerEvent | null>(null)
  const [newEventBlocksStudy, setNewEventBlocksStudy] = useState(false)
  const [semester, setSemester] = useState<number | null>(null)
  const [semesterProfileMessage, setSemesterProfileMessage] = useState('')
  const semesterManuallySelected = useRef(false)
  const [examConfigurations, setExamConfigurations] = useState<Awaited<ReturnType<typeof getExamConfigurations>>>([])
  const [examConfigurationsReady, setExamConfigurationsReady] = useState(false)
  const [examConfigurationsLoading, setExamConfigurationsLoading] = useState(false)
  const [examConfigurationsError, setExamConfigurationsError] = useState('')
  const [syncError, setSyncError] = useState('')

  useEffect(() => {
    if (!storageKey) {
      setEvents([])
      setLoadedStorageKey(null)
      return
    }

    setLoadedStorageKey(null)
    try {
      setEvents(loadPlannerEvents(localStorage, storageKey))
      setStorageError('')
      setLoadedStorageKey(storageKey)
    } catch {
      setStorageError('Saved calendar events could not be loaded. Your local planner data may be invalid or unavailable.')
    }
  }, [storageKey])

  useEffect(() => {
    if (!user) {
      setSemester(null)
      setSemesterProfileMessage('')
      semesterManuallySelected.current = false
      return
    }
    let active = true
    semesterManuallySelected.current = false
    api.getProfile()
      .then((profile: unknown) => {
        if (!active || semesterManuallySelected.current) return
        const profileSemester = (
          typeof profile === 'object' &&
          profile !== null &&
          'semester' in profile &&
          typeof profile.semester === 'number' &&
          Number.isInteger(profile.semester) &&
          profile.semester > 0
        ) ? profile.semester : null
        if (profileSemester !== null) {
          setSemester(profileSemester)
          setSemesterProfileMessage('')
        } else {
          setSemesterProfileMessage('Your profile has no current semester set. Select it below to manage subjects.')
        }
      })
      .catch(() => {
        if (active && !semesterManuallySelected.current) {
          setSemesterProfileMessage('Your profile semester could not be loaded. Select it below to continue.')
        }
      })
    return () => {
      active = false
    }
  }, [user?.id])

  useEffect(() => {
    if (!user) {
      setExamConfigurations([])
      setExamConfigurationsReady(false)
      return
    }
    let active = true
    setExamConfigurationsReady(false)
    setExamConfigurationsLoading(true)
    setExamConfigurationsError('')
    getExamConfigurations()
      .then((configurations) => {
        if (!active) return
        setExamConfigurations(configurations)
        setExamConfigurationsReady(true)
      })
      .catch((error: unknown) => {
        if (active) {
          setExamConfigurationsError(getPlannerErrorMessage(error, 'Exam configurations could not be loaded.'))
        }
      })
      .finally(() => {
        if (active) setExamConfigurationsLoading(false)
      })
    return () => {
      active = false
    }
  }, [user?.id])

  useEffect(() => {
    if (!storageKey || loadedStorageKey !== storageKey) return
    try {
      savePlannerEvents(localStorage, storageKey, events)
      setStorageError('')
    } catch {
      setStorageError('Your calendar changes are visible for now, but could not be saved in this browser.')
    }
  }, [events, loadedStorageKey, storageKey])

  const storageReady = storageKey !== null && loadedStorageKey === storageKey
  const visibleEvents = storageReady ? events : []
  const upcomingEvents = useMemo(
    () => getUpcomingPlannerEvents(visibleEvents),
    [visibleEvents],
  )

  const closeModal = () => {
    setModalDate(null)
    setEditingEvent(null)
    setNewEventBlocksStudy(false)
  }

  const openNewEvent = (date: string, blocksStudy = false) => {
    setSelectedDate(date)
    setEditingEvent(null)
    setNewEventBlocksStudy(blocksStudy)
    setModalDate(date)
  }

  const saveEvent = async (eventInput: PlannerEventInput) => {
    setSyncError('')
    const unavailableConflict = findUnavailableEventConflict(
      events,
      eventInput,
      editingEvent?.id,
    )
    if (unavailableConflict) {
      setSyncError(`This unavailable period overlaps with "${unavailableConflict.title}".`)
      return
    }
    const linkedConfiguration = editingEvent
      ? examConfigurations.find((configuration) => configuration.calendar_event_id === editingEvent.id)
      : undefined
    if (
      editingEvent &&
      (isExamEventType(editingEvent.event_type) || isExamEventType(eventInput.event_type)) &&
      !examConfigurationsReady
    ) {
      setSyncError('The exam configuration could not be verified. Try again before changing this calendar exam.')
      return
    }
    if (editingEvent && linkedConfiguration) {
      try {
        if (isExamEventType(eventInput.event_type)) {
          const editedEventId = editingEvent.id
          const updatedConfiguration = await saveExamConfiguration(editedEventId, {
            title: eventInput.title,
            event_type: eventInput.event_type,
            event_date: eventInput.date,
            start_time: eventInput.start_time,
            end_time: eventInput.end_time,
            all_day: eventInput.all_day,
            subject_ids: linkedConfiguration.subject_ids,
            topic_ids: linkedConfiguration.topic_ids,
          })
          setExamConfigurations((current) => current.map((configuration) =>
            configuration.calendar_event_id === editedEventId ? updatedConfiguration : configuration
          ))
        } else {
          await deleteExamConfiguration(editingEvent.id)
          setExamConfigurations((current) => current.filter(
            (configuration) => configuration.calendar_event_id !== editingEvent.id,
          ))
        }
      } catch (error) {
        setSyncError(getPlannerErrorMessage(error, 'The exam configuration could not be synchronized.'))
        return
      }
    }
    const now = new Date().toISOString()
    setSelectedDate(eventInput.date)
    if (editingEvent) {
      setEvents((current) => updatePlannerEvent(current, editingEvent.id, eventInput, now))
    } else {
      setEvents((current) => createPlannerEvent(current, eventInput, crypto.randomUUID(), now))
    }
    closeModal()
  }

  const deleteEvent = async () => {
    if (!editingEvent) return
    setSyncError('')
    if (isExamEventType(editingEvent.event_type) && !examConfigurationsReady) {
      setSyncError('The exam configuration could not be verified. Try again before deleting this calendar exam.')
      return
    }
    const linkedConfiguration = examConfigurations.find(
      (configuration) => configuration.calendar_event_id === editingEvent.id,
    )
    if (linkedConfiguration) {
      try {
        await deleteExamConfiguration(editingEvent.id)
        setExamConfigurations((current) => current.filter(
          (configuration) => configuration.calendar_event_id !== editingEvent.id,
        ))
      } catch (error) {
        setSyncError(getPlannerErrorMessage(error, 'The exam configuration could not be deleted.'))
        return
      }
    }
    setEvents((current) => deletePlannerEvent(current, editingEvent.id))
    closeModal()
  }

  const selectEvent = (event: PlannerEvent) => {
    setSyncError('')
    setNewEventBlocksStudy(false)
    setSelectedDate(event.date)
    setEditingEvent(event)
    setModalDate(event.date)
  }

  const updateExamConfiguration = (
    configuration: Awaited<ReturnType<typeof getExamConfigurations>>[number] | null,
    eventId: string,
  ) => {
    setExamConfigurations((current) => configuration
      ? [...current.filter((item) => item.calendar_event_id !== eventId), configuration]
      : current.filter((item) => item.calendar_event_id !== eventId))
    setExamConfigurationsReady(true)
    setExamConfigurationsError('')
  }

  const selectSemester = (value: number | null) => {
    semesterManuallySelected.current = true
    setSemester(value)
    setSemesterProfileMessage('')
  }

  return (
    <div className="space-y-6">
      <div className="comic-panel flex flex-wrap items-center justify-between gap-4 p-6">
        <div>
          <h1 className="mb-2 flex items-center gap-3 font-comic text-4xl">
            <Calendar size={40} className="text-cobalt" />
            Academic Calendar
          </h1>
          <p className="text-ink-light">Keep examinations, deadlines, and study targets in one place.</p>
        </div>
        <button
          type="button"
          className="btn-comic flex items-center gap-2"
          onClick={() => openNewEvent(selectedDate)}
          disabled={!storageReady}
        >
          <Plus size={18} />
          Add event
        </button>
      </div>

      {storageError && (
        <div className="comic-panel flex items-start gap-3 border-tomato p-4 text-tomato" role="alert">
          <AlertTriangle size={20} className="mt-0.5 shrink-0" />
          <p>{storageError}</p>
        </div>
      )}
      {syncError && (
        <div className="comic-panel flex items-start gap-3 border-tomato p-4 text-tomato" role="alert">
          <AlertTriangle size={20} className="mt-0.5 shrink-0" />
          <p>{syncError}</p>
        </div>
      )}

      {!storageReady ? (
        <div className="comic-panel p-8 text-center text-ink-light">
          {storageError ? 'Calendar editing is unavailable until saved data can be loaded.' : 'Loading your calendar…'}
        </div>
      ) : (
        <>
          <div className="grid items-stretch gap-6 xl:grid-cols-[minmax(0,2fr)_minmax(18rem,1fr)]">
            <AcademicCalendar
              events={visibleEvents}
              selectedDate={selectedDate}
              onSelectDate={setSelectedDate}
              onAddEvent={openNewEvent}
              onSelectEvent={selectEvent}
            />

            <section className="comic-panel flex min-h-0 flex-col p-5 sm:p-6" aria-labelledby="upcoming-events-title">
              <div className="mb-4 flex items-center justify-between gap-3">
                <div>
                  <h2 id="upcoming-events-title" className="font-comic text-2xl">Upcoming events</h2>
                  <p className="text-sm text-ink-light">Your nearest academic dates first.</p>
                </div>
                <span className="rounded-full border-2 border-ink bg-mustard px-3 py-1 text-sm font-bold">
                  {upcomingEvents.length}
                </span>
              </div>

              {upcomingEvents.length === 0 ? (
                <div className="flex-1 rounded-lg border-2 border-dashed border-ink/30 p-6 text-center text-ink-light xl:flex xl:items-center xl:justify-center">
                  {visibleEvents.length === 0
                    ? 'No events yet. Select a date on the calendar to add your first event.'
                    : 'No upcoming events. Past events remain visible on the calendar.'}
                </div>
              ) : (
                <ul className="min-h-0 space-y-3 overflow-y-auto xl:max-h-[70vh] xl:flex-1">
                  {upcomingEvents.map((event) => (
                    <li key={event.id}>
                      <button
                        type="button"
                        className="flex w-full flex-wrap items-center justify-between gap-3 rounded-lg border-2 border-ink p-3 text-left transition-colors hover:bg-paper-dark"
                        onClick={() => selectEvent(event)}
                      >
                        <span className="min-w-0 flex-1">
                          <span className="block truncate font-bold">{event.title}</span>
                          <span className="mt-1 block text-sm text-ink-light">
                            {event.subject ? `${event.subject} · ` : ''}
                            {format(parseISO(event.date), 'EEE, MMM d, yyyy')}
                            {' · '}
                            {event.all_day ? 'All day' : `${event.start_time}–${event.end_time}`}
                          </span>
                        </span>
                        <span className="flex flex-wrap items-center gap-2">
                          <span className={`rounded border px-2 py-1 text-xs font-bold ${PLANNER_EVENT_COLORS[event.event_type]}`}>
                            {getEventTypeLabel(event.event_type)}
                          </span>
                          {event.blocks_study && (
                            <span className="rounded border border-tomato px-2 py-1 text-xs font-bold text-tomato">
                              Unavailable
                            </span>
                          )}
                          <span className={`text-sm font-bold capitalize ${PLANNER_PRIORITY_COLORS[event.priority]}`}>
                            {event.priority}
                          </span>
                        </span>
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </div>

          {semesterProfileMessage && (
            <p className="text-sm text-ink-light" role="status">{semesterProfileMessage}</p>
          )}
          <PlannerSubjects semester={semester} onSemesterChange={selectSemester} />

          <ExamSyllabusManager
            events={visibleEvents}
            semester={semester}
            configurations={examConfigurations}
            configurationsLoading={examConfigurationsLoading}
            configurationsError={examConfigurationsError}
            onConfigurationChange={updateExamConfiguration}
          />

          {user && (
            <StudyAvailabilityPreferences
              userId={user.id}
              events={visibleEvents}
              onSelectEvent={selectEvent}
              onAddOneTimeCommitment={() => openNewEvent(selectedDate, true)}
            />
          )}
        </>
      )}

      {storageReady && modalDate && (
        <PlannerEventModal
          key={editingEvent?.id ?? `new-${modalDate}`}
          event={editingEvent}
          initialDate={modalDate}
          defaultBlocksStudy={newEventBlocksStudy}
          defaultEventType={newEventBlocksStudy ? 'personal_study_target' : undefined}
          onSave={saveEvent}
          onDelete={editingEvent ? deleteEvent : undefined}
          onClose={closeModal}
        />
      )}
    </div>
  )
}
