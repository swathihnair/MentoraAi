import { FormEvent, useCallback, useEffect, useState } from 'react'
import { Pencil, Plus, Trash2 } from 'lucide-react'
import {
  createPlannerSubject,
  createPlannerTopic,
  createPlannerUnit,
  deletePlannerSubject,
  deletePlannerTopic,
  getPlannerErrorMessage,
  getPlannerSubjects,
  PlannerSubjectInput,
  PlannerTopicInput,
  updatePlannerSubject,
  updatePlannerTopic,
} from '@/services/plannerApi'
import {
  PlannerDifficulty,
  PLANNER_DIFFICULTY_ORDER,
  PlannerSubject,
  PlannerTopic,
} from '@/types/planner'

interface Props {
  semester: number | null
  onSemesterChange: (semester: number | null) => void
}

interface SubjectForm {
  name: string
  code: string
  credits: string
  difficulty_level: PlannerDifficulty
  description: string
}

const emptySubjectForm: SubjectForm = {
  name: '',
  code: '',
  credits: '',
  difficulty_level: 'medium',
  description: '',
}

export default function PlannerSubjects({ semester, onSemesterChange }: Props) {
  const [subjects, setSubjects] = useState<PlannerSubject[]>([])
  const [loading, setLoading] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [subjectForm, setSubjectForm] = useState<SubjectForm>(emptySubjectForm)
  const [editingSubject, setEditingSubject] = useState<string | null>(null)
  const [expandedSubjects, setExpandedSubjects] = useState<Set<string>>(new Set())
  const [unitSubjectId, setUnitSubjectId] = useState<string | null>(null)
  const [unitName, setUnitName] = useState('')
  const [topicUnitId, setTopicUnitId] = useState<string | null>(null)
  const [topicForm, setTopicForm] = useState<PlannerTopicInput>({
    name: '',
    difficulty_level: 'medium',
  })
  const [editingTopic, setEditingTopic] = useState<PlannerTopic | null>(null)

  const loadSubjects = useCallback(async () => {
    if (semester === null) {
      setSubjects([])
      setLoading(false)
      return
    }
    setLoading(true)
    setError('')
    try {
      setSubjects(await getPlannerSubjects(semester))
    } catch (loadError) {
      setError(getPlannerErrorMessage(loadError, 'Subjects could not be loaded.'))
    } finally {
      setLoading(false)
    }
  }, [semester])

  useEffect(() => {
    void loadSubjects()
  }, [loadSubjects])

  const runAction = async (action: () => Promise<void>, fallback: string) => {
    setBusy(true)
    setError('')
    try {
      await action()
      await loadSubjects()
    } catch (actionError) {
      setError(getPlannerErrorMessage(actionError, fallback))
    } finally {
      setBusy(false)
    }
  }

  const submitSubject = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (semester === null || !subjectForm.name.trim()) return
    const input: PlannerSubjectInput = {
      name: subjectForm.name.trim(),
      code: subjectForm.code.trim() || null,
      semester,
      credits: subjectForm.credits ? Number(subjectForm.credits) : null,
      difficulty_level: subjectForm.difficulty_level,
      description: subjectForm.description.trim() || null,
    }
    void runAction(async () => {
      if (editingSubject) {
        await updatePlannerSubject(editingSubject, input)
      } else {
        const created = await createPlannerSubject(input)
        setExpandedSubjects((current) => new Set(current).add(created.id))
      }
      setSubjectForm(emptySubjectForm)
      setEditingSubject(null)
    }, 'The subject could not be saved.')
  }

  const editSubject = (subject: PlannerSubject) => {
    setEditingSubject(subject.id)
    setSubjectForm({
      name: subject.name,
      code: subject.code ?? '',
      credits: subject.credits?.toString() ?? '',
      difficulty_level: subject.difficulty_level ?? 'medium',
      description: subject.description ?? '',
    })
  }

  const submitUnit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!unitSubjectId || !unitName.trim()) return
    void runAction(async () => {
      await createPlannerUnit(unitSubjectId, unitName.trim())
      setUnitName('')
      setUnitSubjectId(null)
    }, 'The unit could not be added.')
  }

  const submitTopic = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!topicUnitId || !topicForm.name.trim()) return
    void runAction(async () => {
      if (editingTopic) {
        await updatePlannerTopic(editingTopic.id, {
          name: topicForm.name.trim(),
          description: topicForm.description?.trim() || null,
          difficulty_level: topicForm.difficulty_level,
        })
      } else {
        await createPlannerTopic(topicUnitId, {
          ...topicForm,
          name: topicForm.name.trim(),
          description: topicForm.description?.trim() || undefined,
        })
      }
      setTopicForm({ name: '', difficulty_level: 'medium' })
      setEditingTopic(null)
      setTopicUnitId(null)
    }, 'The topic could not be saved.')
  }

  const updateTopic = (topic: PlannerTopic, patch: Partial<PlannerTopic>) => {
    void runAction(async () => {
      await updatePlannerTopic(topic.id, patch)
    }, 'The topic could not be updated.')
  }

  const beginTopicEdit = (topic: PlannerTopic, unitId: string) => {
    setEditingTopic(topic)
    setTopicUnitId(unitId)
    setTopicForm({
      name: topic.name,
      description: topic.description ?? '',
      difficulty_level: topic.difficulty_level ?? 'medium',
    })
  }

  return (
    <section className="comic-panel space-y-5 p-5 sm:p-6" aria-labelledby="planner-subjects-title">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h2 id="planner-subjects-title" className="font-comic text-2xl">Subjects & syllabus</h2>
          <p className="text-sm text-ink-light">Organize your subjects into units and track each topic.</p>
        </div>
        <label className="w-full sm:w-52">
          <span className="mb-1 block text-sm font-bold">Current semester</span>
          <input
            type="number"
            min="1"
            step="1"
            className="input-comic"
            value={semester ?? ''}
            onChange={(event) => {
              const value = event.target.value
              onSemesterChange(value ? Number(value) : null)
              setEditingSubject(null)
              setSubjectForm(emptySubjectForm)
            }}
            aria-label="Current semester"
          />
        </label>
      </div>

      {error && <p className="rounded-lg border-2 border-tomato p-3 text-sm text-tomato" role="alert">{error}</p>}

      {semester !== null && (
        <form className="grid gap-3 rounded-lg border-2 border-ink/20 p-4 sm:grid-cols-2" onSubmit={submitSubject}>
          <h3 className="font-bold sm:col-span-2">{editingSubject ? 'Edit subject' : 'Add a subject'}</h3>
          <label>
            <span className="mb-1 block text-sm font-bold">Subject name *</span>
            <input className="input-comic" required maxLength={255} value={subjectForm.name}
              onChange={(event) => setSubjectForm({ ...subjectForm, name: event.target.value })} />
          </label>
          <label>
            <span className="mb-1 block text-sm font-bold">Subject code</span>
            <input className="input-comic" maxLength={255} value={subjectForm.code}
              onChange={(event) => setSubjectForm({ ...subjectForm, code: event.target.value })} />
          </label>
          <label>
            <span className="mb-1 block text-sm font-bold">Credits</span>
            <input className="input-comic" type="number" min="1" step="1" value={subjectForm.credits}
              onChange={(event) => setSubjectForm({ ...subjectForm, credits: event.target.value })} />
          </label>
          <label>
            <span className="mb-1 block text-sm font-bold">Difficulty</span>
            <select className="input-comic" value={subjectForm.difficulty_level}
              onChange={(event) => setSubjectForm({ ...subjectForm, difficulty_level: event.target.value as PlannerDifficulty })}>
              <option value="easy">Easy</option>
              <option value="medium">Medium</option>
              <option value="hard">Hard</option>
            </select>
          </label>
          <label className="sm:col-span-2">
            <span className="mb-1 block text-sm font-bold">Description</span>
            <textarea className="input-comic min-h-20" value={subjectForm.description}
              onChange={(event) => setSubjectForm({ ...subjectForm, description: event.target.value })} />
          </label>
          <div className="flex gap-2 sm:col-span-2">
            <button className="btn-comic-sm" type="submit" disabled={busy}>
              {editingSubject ? 'Save subject' : 'Add subject'}
            </button>
            {editingSubject && (
              <button className="btn-comic-secondary px-3 py-2 text-sm" type="button" onClick={() => {
                setEditingSubject(null)
                setSubjectForm(emptySubjectForm)
              }}>Cancel</button>
            )}
          </div>
        </form>
      )}

      {semester === null ? (
        <p className="rounded-lg border-2 border-dashed border-ink/30 p-5 text-center text-ink-light">
          Select your current semester to manage its subjects.
        </p>
      ) : loading ? (
        <p className="p-4 text-center text-ink-light">Loading your subjects…</p>
      ) : subjects.length === 0 ? (
        <p className="rounded-lg border-2 border-dashed border-ink/30 p-5 text-center text-ink-light">
          No subjects configured for semester {semester}. Add your first subject above.
        </p>
      ) : (
        <div className="space-y-3">
          {subjects.map((subject) => {
            const expanded = expandedSubjects.has(subject.id)
            return (
              <article key={subject.id} className="rounded-lg border-2 border-ink/25 p-4">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <button type="button" className="min-w-0 flex-1 text-left" aria-expanded={expanded}
                    onClick={() => setExpandedSubjects((current) => {
                      const next = new Set(current)
                      if (next.has(subject.id)) next.delete(subject.id)
                      else next.add(subject.id)
                      return next
                    })}>
                    <span className="block font-bold">{subject.name}{subject.code ? ` · ${subject.code}` : ''}</span>
                    <span className="text-sm text-ink-light">
                      {[subject.credits === null ? '' : `${subject.credits} credits`, subject.difficulty_level, `${subject.units.length} units`]
                        .filter(Boolean).join(' · ')}
                    </span>
                  </button>
                  <div className="flex gap-2">
                    <button type="button" className="btn-comic-secondary flex items-center gap-1 px-2 py-1 text-sm"
                      onClick={() => editSubject(subject)} aria-label={`Edit ${subject.name}`}>
                      <Pencil size={14} /> Edit
                    </button>
                    <button type="button" className="btn-comic-secondary flex items-center gap-1 px-2 py-1 text-sm text-tomato"
                      disabled={busy} onClick={() => {
                        if (window.confirm(`Delete ${subject.name} and its units and topics?`)) {
                          void runAction(() => deletePlannerSubject(subject.id), 'The subject could not be deleted.')
                        }
                      }} aria-label={`Delete ${subject.name}`}>
                      <Trash2 size={14} /> Delete
                    </button>
                  </div>
                </div>

                {expanded && (
                  <div className="mt-4 space-y-4 border-t border-ink/15 pt-4">
                    {subject.description && <p className="text-sm text-ink-light">{subject.description}</p>}
                    {subject.units.map((unit) => (
                      <section key={unit.id} className="rounded-md bg-paper-dark/60 p-3">
                        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                          <h4 className="font-bold">{unit.name}</h4>
                          <button type="button" className="btn-comic-secondary flex items-center gap-1 px-2 py-1 text-sm"
                            onClick={() => {
                              setEditingTopic(null)
                              setTopicForm({ name: '', difficulty_level: 'medium' })
                              setTopicUnitId(unit.id)
                            }}>
                            <Plus size={14} /> Add topic
                          </button>
                        </div>
                        {unit.topics.length === 0 ? (
                          <p className="text-sm text-ink-light">No topics in this unit yet.</p>
                        ) : (
                          <ul className="space-y-3">
                            {[...unit.topics]
                              .sort((first, second) =>
                                PLANNER_DIFFICULTY_ORDER[first.difficulty_level ?? 'medium'] -
                                PLANNER_DIFFICULTY_ORDER[second.difficulty_level ?? 'medium'])
                              .map((topic) => (
                              <li key={topic.id} className="rounded-md border border-ink/15 bg-paper p-3">
                                <div className="flex flex-wrap items-start justify-between gap-2">
                                  <div>
                                    <p className="font-bold">{topic.name}</p>
                                    {topic.description && <p className="text-sm text-ink-light">{topic.description}</p>}
                                  </div>
                                  <div className="flex gap-2">
                                    <button type="button" className="rounded p-1 hover:bg-paper-dark"
                                      onClick={() => beginTopicEdit(topic, unit.id)} aria-label={`Edit ${topic.name}`}>
                                      <Pencil size={16} />
                                    </button>
                                    <button type="button" className="rounded p-1 text-tomato hover:bg-paper-dark"
                                      disabled={busy} onClick={() => {
                                        if (window.confirm(`Delete topic ${topic.name}?`)) {
                                          void runAction(() => deletePlannerTopic(topic.id), 'The topic could not be deleted.')
                                        }
                                      }} aria-label={`Delete ${topic.name}`}>
                                      <Trash2 size={16} />
                                    </button>
                                  </div>
                                </div>
                                <div className="mt-3 flex flex-wrap items-center gap-3">
                                  <label className="text-sm">
                                    <span className="sr-only">Difficulty for {topic.name}</span>
                                    <select className="input-comic py-1" value={topic.difficulty_level ?? 'medium'}
                                      disabled={busy}
                                      onChange={(event) => updateTopic(topic, { difficulty_level: event.target.value as PlannerDifficulty })}>
                                      <option value="easy">Easy</option><option value="medium">Medium</option><option value="hard">Hard</option>
                                    </select>
                                  </label>
                                  <label className="flex items-center gap-2 text-sm font-bold">
                                    <input type="checkbox" className="h-4 w-4 accent-teal"
                                      checked={topic.status === 'completed'} disabled={busy}
                                      onChange={(event) => updateTopic(topic, {
                                        status: event.target.checked ? 'completed' : 'in_progress',
                                      })} />
                                    Completed
                                  </label>
                                  {topic.status === 'in_progress' && (
                                    <span className="text-xs text-ink-light">In progress</span>
                                  )}
                                  <label className="flex items-center gap-2 text-sm font-bold">
                                    <input type="checkbox" className="h-4 w-4 accent-tomato" checked={topic.is_weak_area}
                                      disabled={busy}
                                      onChange={(event) => updateTopic(topic, { is_weak_area: event.target.checked })} />
                                    Weak area
                                  </label>
                                </div>
                              </li>
                              ))}
                          </ul>
                        )}
                        {topicUnitId === unit.id && (
                          <form className="mt-3 grid gap-2 rounded border border-ink/20 p-3 sm:grid-cols-2" onSubmit={submitTopic}>
                            <label>
                              <span className="mb-1 block text-sm font-bold">Topic name *</span>
                              <input className="input-comic" required maxLength={255} value={topicForm.name}
                                onChange={(event) => setTopicForm({ ...topicForm, name: event.target.value })} />
                            </label>
                            <label>
                              <span className="mb-1 block text-sm font-bold">Difficulty</span>
                              <select className="input-comic" value={topicForm.difficulty_level}
                                onChange={(event) => setTopicForm({ ...topicForm, difficulty_level: event.target.value as PlannerDifficulty })}>
                                <option value="easy">Easy</option><option value="medium">Medium</option><option value="hard">Hard</option>
                              </select>
                            </label>
                            <label className="sm:col-span-2">
                              <span className="mb-1 block text-sm font-bold">Description</span>
                              <textarea className="input-comic min-h-16" value={topicForm.description ?? ''}
                                onChange={(event) => setTopicForm({ ...topicForm, description: event.target.value })} />
                            </label>
                            <div className="flex gap-2 sm:col-span-2">
                              <button type="submit" className="btn-comic-sm" disabled={busy}>
                                {editingTopic ? 'Save topic' : 'Add topic'}
                              </button>
                              <button type="button" className="btn-comic-secondary px-3 py-2 text-sm" onClick={() => {
                                setTopicUnitId(null)
                                setEditingTopic(null)
                              }}>Cancel</button>
                            </div>
                          </form>
                        )}
                      </section>
                    ))}
                    {unitSubjectId === subject.id ? (
                      <form className="flex flex-wrap items-end gap-2" onSubmit={submitUnit}>
                        <label className="min-w-48 flex-1">
                          <span className="mb-1 block text-sm font-bold">Unit name *</span>
                          <input className="input-comic" required maxLength={255} value={unitName}
                            onChange={(event) => setUnitName(event.target.value)} />
                        </label>
                        <button type="submit" className="btn-comic-sm" disabled={busy}>Add unit</button>
                        <button type="button" className="btn-comic-secondary px-3 py-2 text-sm" onClick={() => setUnitSubjectId(null)}>Cancel</button>
                      </form>
                    ) : (
                      <button type="button" className="btn-comic-secondary flex items-center gap-2 px-3 py-2 text-sm"
                        onClick={() => setUnitSubjectId(subject.id)}>
                        <Plus size={15} /> Add unit
                      </button>
                    )}
                  </div>
                )}
              </article>
            )
          })}
        </div>
      )}
    </section>
  )
}
