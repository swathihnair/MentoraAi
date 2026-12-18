import { useState } from 'react'
import { AlertCircle, CheckCircle, FileUp, Trash2 } from 'lucide-react'
import academicApi, { AcademicCourse, ExtractionResult, GradeCard } from '@/services/academicApi'

interface Props {
  gradeCards: GradeCard[]
  onChanged: () => Promise<void> | void
}

const grades = ['S', 'A+', 'A', 'B+', 'B', 'C+', 'C', 'D', 'P', 'F', 'FE', 'AB', 'I', 'WH', 'W']

export default function SemesterGradeUpload({ gradeCards, onChanged }: Props) {
  const [semester, setSemester] = useState(1)
  const [file, setFile] = useState<File | null>(null)
  const [extracting, setExtracting] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [extraction, setExtraction] = useState<ExtractionResult | null>(null)

  const extract = async () => {
    if (!file) {
      setError('Select a PDF grade card first.')
      return
    }
    setError('')
    setSuccess('')
    setExtracting(true)
    try {
      setExtraction(await academicApi.extractGradeCard(semester, file))
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not process the grade card.')
    } finally {
      setExtracting(false)
    }
  }

  const updateCourse = (index: number, field: keyof AcademicCourse, value: string | number | boolean) => {
    if (!extraction) return
    setExtraction({
      ...extraction,
      courses: extraction.courses.map((course, courseIndex) =>
        courseIndex === index ? { ...course, [field]: value } : course
      ),
    })
  }

  const save = async () => {
    if (!extraction) return
    setError('')
    setSuccess('')
    setSaving(true)
    try {
      await academicApi.saveGradeCard({
        semester: extraction.semester,
        file_name: extraction.file_name,
        file_path: extraction.file_path,
        file_size: extraction.file_size,
        sgpa: extraction.sgpa,
        total_credits: extraction.total_credits,
        courses: extraction.courses,
      })
      setSuccess(`S${extraction.semester} grade card saved and verified.`)
      setExtraction(null)
      setFile(null)
      await onChanged()
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not save the grade card.')
    } finally {
      setSaving(false)
    }
  }

  const removeCard = async (cardSemester: number) => {
    setError('')
    setSuccess('')
    try {
      await academicApi.deleteGradeCard(cardSemester)
      setSuccess(`S${cardSemester} grade card removed.`)
      await onChanged()
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not remove the grade card.')
    }
  }

  return (
    <div className="grid xl:grid-cols-2 gap-6">
      <div className="comic-panel p-6">
        <h2 className="font-comic text-2xl mb-4">Upload Grade Card</h2>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-bold mb-2">Semester</label>
            <select className="input-comic" value={semester} onChange={(event) => setSemester(Number(event.target.value))}>
              {Array.from({ length: 8 }, (_, index) => (
                <option key={index + 1} value={index + 1}>S{index + 1}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-bold mb-2">KTU B.Tech PDF Grade Card</label>
            <input
              className="input-comic"
              type="file"
              accept="application/pdf,.pdf"
              onChange={(event) => setFile(event.target.files?.[0] || null)}
            />
          </div>
          <button className="btn-comic w-full flex items-center justify-center gap-2" onClick={extract} disabled={extracting}>
            <FileUp size={18} />
            {extracting ? 'Extracting…' : 'Extract Grade Card'}
          </button>
        </div>

        {error && (
          <div className="mt-4 flex gap-2 items-start border-2 border-tomato rounded-lg p-3 text-tomato">
            <AlertCircle size={18} className="shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}
        {success && (
          <div className="mt-4 flex gap-2 items-center border-2 border-teal rounded-lg p-3 text-teal">
            <CheckCircle size={18} />
            <span>{success}</span>
          </div>
        )}

        {extraction && (
          <div className="mt-6">
            {extraction.warnings.length > 0 && (
              <div className="mb-4 border-2 border-mustard rounded-lg p-3 text-sm">
                <p className="font-bold mb-1">Please verify extraction</p>
                {extraction.warnings.map((warning, index) => <p key={index}>• {warning}</p>)}
              </div>
            )}
            <div className="grid grid-cols-2 gap-3 mb-4">
              <label>
                <span className="text-sm font-bold">SGPA</span>
                <input
                  className="input-comic mt-1"
                  type="number"
                  min="0"
                  max="10"
                  step="0.01"
                  value={extraction.sgpa ?? ''}
                  onChange={(event) => setExtraction({ ...extraction, sgpa: event.target.value ? Number(event.target.value) : undefined })}
                />
              </label>
              <label>
                <span className="text-sm font-bold">Total credits</span>
                <input
                  className="input-comic mt-1"
                  type="number"
                  min="0"
                  step="0.5"
                  value={extraction.total_credits ?? ''}
                  onChange={(event) => setExtraction({ ...extraction, total_credits: event.target.value ? Number(event.target.value) : undefined })}
                />
              </label>
            </div>
            <button className="btn-comic w-full" onClick={save} disabled={saving || extraction.courses.length === 0}>
              {saving ? 'Saving…' : 'Verify and Save'}
            </button>
          </div>
        )}
      </div>

      <div className="space-y-6">
        {extraction && extraction.courses.length > 0 && (
          <div className="comic-panel p-6 overflow-x-auto">
            <h2 className="font-comic text-2xl mb-4">Verify Extracted Subjects</h2>
            <table className="w-full min-w-[760px] border-collapse text-sm">
              <thead>
                <tr className="border-b-2 border-ink">
                  <th className="text-left p-2">Course code</th>
                  <th className="text-left p-2">Subject</th>
                  <th className="text-left p-2">Credits</th>
                  <th className="text-left p-2">Grade</th>
                  <th className="text-left p-2">Repeated</th>
                  <th className="text-left p-2">Supplementary</th>
                </tr>
              </thead>
              <tbody>
                {extraction.courses.map((course, index) => (
                  <tr key={index} className="border-b border-ink/20">
                    <td className="p-2">
                      <input className="input-comic py-2" value={course.course_code || ''} onChange={(event) => updateCourse(index, 'course_code', event.target.value)} />
                    </td>
                    <td className="p-2">
                      <input className="input-comic py-2" value={course.subject_name} onChange={(event) => updateCourse(index, 'subject_name', event.target.value)} />
                    </td>
                    <td className="p-2">
                      <input className="input-comic py-2" type="number" min="0" max="20" step="0.5" value={course.credits} onChange={(event) => updateCourse(index, 'credits', Number(event.target.value))} />
                    </td>
                    <td className="p-2">
                      <select className="input-comic py-2" value={course.awarded_grade} onChange={(event) => updateCourse(index, 'awarded_grade', event.target.value)}>
                        {grades.map((grade) => <option key={grade} value={grade}>{grade}</option>)}
                      </select>
                    </td>
                    <td className="p-2 text-center">
                      <input type="checkbox" checked={Boolean(course.is_repeated)} onChange={(event) => updateCourse(index, 'is_repeated', event.target.checked)} />
                    </td>
                    <td className="p-2 text-center">
                      <input type="checkbox" checked={Boolean(course.is_supplementary)} onChange={(event) => updateCourse(index, 'is_supplementary', event.target.checked)} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        <div className="comic-panel p-6">
          <h2 className="font-comic text-2xl mb-4">Saved Semester Records</h2>
          {gradeCards.length === 0 ? (
            <p className="text-ink-light">No verified semester grade cards yet.</p>
          ) : (
            <div className="space-y-2">
              {gradeCards.map((card) => (
                <div key={card.id} className="flex items-center justify-between gap-3 border-2 border-ink rounded-lg p-3">
                  <div>
                    <p className="font-bold">S{card.semester} · {card.file_name}</p>
                    <p className="text-sm text-ink-light">
                      SGPA: {card.sgpa ?? 'Not set'} · Credits: {card.total_credits ?? 'Not set'}
                    </p>
                  </div>
                  <button className="p-2 text-tomato hover:bg-tomato/10 rounded-md" title="Delete semester record" onClick={() => removeCard(card.semester)}>
                    <Trash2 size={18} />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
