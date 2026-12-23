import { useEffect, useState } from 'react'
import { AlertTriangle, Plus, Trash2 } from 'lucide-react'
import academicApi, { GradeCard } from '@/services/academicApi'

interface SubjectRow {
  subject_name: string
  course_code: string
  credits: number
}

interface Recommendation {
  subject_name: string
  course_code?: string
  credits: number
  recommended_grade: string
  grade_point: number
  minimum_marks: number
}

interface Prediction {
  target_cgpa: number
  current_cgpa?: number
  current_credits: number
  remaining_credits: number
  required_remaining_grade_points: number
  required_remaining_gpa?: number
  achievable: boolean
  maximum_possible_cgpa?: number
  alternative_targets: number[]
  incomplete_reason?: string
  semesters: Array<{ semester: number; required_sgpa: number; subjects: Recommendation[] }>
}

const gradeOptions = ['P', 'D', 'C', 'C+', 'B', 'B+', 'A', 'A+', 'S']
const gradePoints: Record<string, number> = {
  P: 5.5,
  D: 6,
  C: 6.5,
  'C+': 7,
  B: 7.5,
  'B+': 8,
  A: 8.5,
  'A+': 9,
  S: 10,
}

interface Props {
  gradeCards: GradeCard[]
}

export default function TargetCGPAPredictor({ gradeCards }: Props) {
  const [target, setTarget] = useState(8)
  const [selectedSemesters, setSelectedSemesters] = useState<number[]>([5])
  const [subjects, setSubjects] = useState<Record<number, SubjectRow[]>>({
    5: [{ subject_name: '', course_code: '', credits: 4 }],
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [prediction, setPrediction] = useState<Prediction | null>(null)
  const [plannedGrades, setPlannedGrades] = useState<Record<string, string>>({})
  const recordedSemesters = new Set(gradeCards.map((card) => card.semester))
  const availableSemesters = Array.from({ length: 8 }, (_, index) => index + 1)
    .filter((semester) => !recordedSemesters.has(semester))

  useEffect(() => {
    setSelectedSemesters((current) => {
      const remaining = current.filter((semester) => availableSemesters.includes(semester))
      return remaining.length > 0 ? remaining : availableSemesters.slice(0, 1)
    })
  }, [gradeCards])

  useEffect(() => {
    setSubjects((current) => {
      if (selectedSemesters.every((semester) => current[semester])) return current
      const next = { ...current }
      selectedSemesters.forEach((semester) => {
        if (!next[semester]) {
          next[semester] = [{ subject_name: '', course_code: '', credits: 4 }]
        }
      })
      return next
    })
  }, [selectedSemesters])

  const toggleSemester = (semester: number) => {
    setSelectedSemesters((current) => {
      if (current.includes(semester)) {
        setSubjects((all) => {
          const next = { ...all }
          delete next[semester]
          return next
        })
        return current.filter((item) => item !== semester)
      }
      setSubjects((all) => ({
        ...all,
        [semester]: all[semester] || [{ subject_name: '', course_code: '', credits: 4 }],
      }))
      return [...current, semester].sort((a, b) => a - b)
    })
  }

  const updateSubject = (semester: number, index: number, field: keyof SubjectRow, value: string | number) => {
    setSubjects((all) => ({
      ...all,
      [semester]: (all[semester] || []).map((row, rowIndex) =>
        rowIndex === index ? { ...row, [field]: value } : row
      ),
    }))
  }

  const addSubject = (semester: number) => {
    setSubjects((all) => ({
      ...all,
      [semester]: [...(all[semester] || []), { subject_name: '', course_code: '', credits: 4 }],
    }))
  }

  const removeSubject = (semester: number, index: number) => {
    setSubjects((all) => ({
      ...all,
      [semester]: (all[semester] || []).filter((_, rowIndex) => rowIndex !== index),
    }))
  }

  const calculate = async () => {
    setError('')
    setPrediction(null)
    if (!Number.isFinite(target) || target < 0 || target > 10) {
      setError('Desired final CGPA must be between 0 and 10.')
      return
    }
    if (selectedSemesters.length === 0) {
      setError('Select at least one remaining semester.')
      return
    }
    const remaining_semesters = selectedSemesters.map((semester) => ({
      semester,
      subjects: (subjects[semester] || [])
        .filter((subject) => subject.subject_name.trim())
        .map((subject) => ({
          subject_name: subject.subject_name.trim(),
          course_code: subject.course_code.trim() || undefined,
          credits: Number(subject.credits),
        })),
    })).filter((semester) => semester.subjects.length > 0)

    if (remaining_semesters.length === 0) {
      setError('Add at least one subject with a name.')
      return
    }
    if (remaining_semesters.some((semester) =>
      semester.subjects.some((subject) =>
        !Number.isFinite(subject.credits) ||
        subject.credits <= 0 ||
        subject.credits > 5 ||
        !Number.isInteger(subject.credits)
      )
    )) {
      setError('Every subject credit must be a whole number between 1 and 5.')
      return
    }

    setLoading(true)
    try {
      const nextPrediction = await academicApi.predictTarget({ target_cgpa: Number(target), remaining_semesters })
      const initialGrades: Record<string, string> = {}
      nextPrediction.semesters.forEach((semester: any) => {
        semester.subjects.forEach((subject: Recommendation, index: number) => {
          initialGrades[`${semester.semester}-${index}`] = subject.recommended_grade
        })
      })
      setPlannedGrades(initialGrades)
      setPrediction(nextPrediction)
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not calculate the target CGPA.')
    } finally {
      setLoading(false)
    }
  }

  const projectedCgpa = prediction
    ? (() => {
        let remainingPoints = 0
        let remainingCredits = 0
        prediction.semesters.forEach((semester) => {
          semester.subjects.forEach((subject, index) => {
            const key = `${semester.semester}-${index}`
            const grade = plannedGrades[key] || subject.recommended_grade
            remainingPoints += subject.credits * gradePoints[grade]
            remainingCredits += subject.credits
          })
        })
        const currentCredits = prediction.current_credits
        const currentCgpa = prediction.current_cgpa ?? 0
        const totalCredits = currentCredits + remainingCredits
        return totalCredits > 0
          ? Math.min(10, (currentCredits * currentCgpa + remainingPoints) / totalCredits)
          : 0
      })()
    : null

  return (
    <div className="grid xl:grid-cols-2 gap-6">
      <div className="comic-panel p-6">
        <h2 className="font-comic text-2xl mb-4">Target CGPA Predictor</h2>
        <label className="block mb-4">
          <span className="block text-sm font-bold mb-2">Desired final CGPA</span>
          <input className="input-comic" type="number" min="0" max="10" step="0.01" value={target} onChange={(event) => setTarget(Number(event.target.value))} />
        </label>

        <div className="mb-5">
          <p className="text-sm font-bold mb-2">Remaining semesters</p>
          <div className="flex flex-wrap gap-2">
            {availableSemesters.map((semester) => (
              <button
                key={semester}
                type="button"
                onClick={() => toggleSemester(semester)}
                className={`px-3 py-2 border-2 border-ink rounded-md font-bold ${
                  selectedSemesters.includes(semester) ? 'bg-cobalt text-white shadow-comic-sm' : 'bg-paper'
                }`}
              >
                S{semester}
              </button>
            ))}
          </div>
          {availableSemesters.length === 0 && (
            <p className="mt-3 text-sm text-ink-light">
              All semesters have saved grade cards. Remove a grade card to include that semester in a prediction.
            </p>
          )}
        </div>

        <div className="space-y-5">
          {selectedSemesters.map((semester) => (
            <div key={semester} className="border-2 border-ink rounded-lg p-4">
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-bold">S{semester} Subjects</h3>
                <button className="btn-comic-sm flex items-center gap-1" onClick={() => addSubject(semester)}>
                  <Plus size={16} /> Add
                </button>
              </div>
              <div className="space-y-2">
                {(subjects[semester] || []).map((subject, index) => (
                  <div key={index} className="grid sm:grid-cols-[1.2fr_0.8fr_0.5fr_auto] gap-2">
                    <input className="input-comic py-2" placeholder="Subject name" value={subject.subject_name} onChange={(event) => updateSubject(semester, index, 'subject_name', event.target.value)} />
                    <input className="input-comic py-2" placeholder="Course code" value={subject.course_code} onChange={(event) => updateSubject(semester, index, 'course_code', event.target.value)} />
                    <select
                      className="input-comic py-2"
                      value={subject.credits}
                      onChange={(event) => updateSubject(semester, index, 'credits', Number(event.target.value))}
                    >
                      {Array.from({ length: 5 }, (_, index) => index + 1).map((credit) => (
                        <option key={credit} value={credit}>{credit}</option>
                      ))}
                    </select>
                    <button className="p-2 text-tomato" title="Remove subject" onClick={() => removeSubject(semester, index)} disabled={(subjects[semester] || []).length === 1}>
                      <Trash2 size={18} />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
        {error && (
          <div className="mt-4 flex gap-2 items-start border-2 border-tomato rounded-lg p-3 text-tomato">
            <AlertTriangle size={18} className="shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}
        <button className="btn-comic w-full mt-5" onClick={calculate} disabled={loading}>
          {loading ? 'Calculating…' : 'Calculate Target'}
        </button>
      </div>

      <div className="comic-panel p-6">
        <h2 className="font-comic text-2xl mb-4">Prediction</h2>
        {!prediction ? (
          <p className="text-ink-light">Enter upcoming subjects and calculate a target.</p>
        ) : (
          <div className="space-y-5">
            <div className={`border-2 border-ink rounded-lg p-4 ${prediction.achievable ? 'bg-teal/10' : 'bg-tomato/10'}`}>
              <p className="font-bold text-lg">
                {prediction.achievable ? 'Target is mathematically achievable' : 'Target is not achievable'}
              </p>
              <p className="text-sm text-ink-light mt-1">
                Maximum possible final CGPA: {prediction.maximum_possible_cgpa?.toFixed(2) ?? 'Unavailable'}
              </p>
              {prediction.required_remaining_gpa !== undefined && (
                <p className="mt-2">
                  Minimum remaining GPA needed across all entered subjects: <strong>{prediction.required_remaining_gpa.toFixed(2)}</strong>
                </p>
              )}
              <p>
                Required remaining credit points: <strong>{prediction.required_remaining_grade_points.toFixed(2)}</strong>
              </p>
              {prediction.alternative_targets.length > 0 && (
                <p className="mt-2 text-sm">
                  Alternative achievable targets: {prediction.alternative_targets.map((value) => value.toFixed(1)).join(', ')}
                </p>
              )}
            </div>

            {prediction.incomplete_reason && (
              <p className="text-sm text-tomato">Prediction is provisional because: {prediction.incomplete_reason}</p>
            )}

            {projectedCgpa !== null && (
              <div className={`border-2 border-ink rounded-lg p-4 ${projectedCgpa >= prediction.target_cgpa ? 'bg-teal/10' : 'bg-mustard/10'}`}>
                <p className="font-bold text-lg">Your planned final CGPA: {projectedCgpa.toFixed(2)}</p>
                <p className="text-sm text-ink-light">
                  Toggle grades below to see how each subject plan changes the final CGPA.
                </p>
              </div>
            )}

            {prediction.semesters.map((semester) => (
              <div key={semester.semester}>
                <h3 className="font-bold mb-2">S{semester.semester} · Required SGPA {semester.required_sgpa.toFixed(2)}</h3>
                <div className="overflow-x-auto">
                  <table className="w-full min-w-[700px] border-collapse text-sm">
                    <thead>
                      <tr className="border-b-2 border-ink">
                        <th className="text-left p-2">Subject</th>
                        <th className="text-left p-2">Course code</th>
                        <th className="text-left p-2">Credits</th>
                        <th className="text-left p-2">Recommended grade</th>
                        <th className="text-left p-2">Plan grade</th>
                        <th className="text-left p-2">Grade point</th>
                        <th className="text-left p-2">Minimum marks</th>
                      </tr>
                    </thead>
                    <tbody>
                      {semester.subjects.map((subject, index) => (
                        <tr key={index} className="border-b border-ink/20">
                          <td className="p-2 font-medium">{subject.subject_name}</td>
                          <td className="p-2">{subject.course_code || '—'}</td>
                          <td className="p-2">{subject.credits}</td>
                          <td className="p-2 font-bold text-cobalt">{subject.recommended_grade}</td>
                          <td className="p-2">
                            <select
                              className="input-comic py-2"
                              value={plannedGrades[`${semester.semester}-${index}`] || subject.recommended_grade}
                              onChange={(event) => setPlannedGrades((current) => ({
                                ...current,
                                [`${semester.semester}-${index}`]: event.target.value,
                              }))}
                            >
                              {gradeOptions.map((grade) => (
                                <option key={grade} value={grade}>{grade}</option>
                              ))}
                            </select>
                          </td>
                          <td className="p-2">
                            {gradePoints[plannedGrades[`${semester.semester}-${index}`] || subject.recommended_grade].toFixed(1)}
                          </td>
                          <td className="p-2">{subject.minimum_marks}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            ))}
            <p className="text-xs text-ink-light">
              Grade thresholds are minimum marks; these are academic planning recommendations, not predicted examination marks.
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
