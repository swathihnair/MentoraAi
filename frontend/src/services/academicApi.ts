import axios, { AxiosInstance } from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export interface AcademicCourse {
  id?: string
  course_code?: string
  subject_name: string
  credits: number
  awarded_grade: string
  grade_point?: number
  course_status?: string
  is_supplementary?: boolean
  is_repeated?: boolean
  attempt_number?: number
}

export interface GradeCard {
  id: string
  semester: number
  file_name: string
  extraction_status: string
  extraction_warnings?: string
  sgpa?: number
  total_credits?: number
  verified: boolean
  verified_at?: string
  courses: AcademicCourse[]
}

export interface SemesterStatus {
  semester: number
  status: 'pending' | 'verified' | 'incomplete'
  sgpa?: number
  total_credits?: number
  grade_card_id?: string
}

export interface AcademicDashboard {
  semester_cards: SemesterStatus[]
  completed_credits: number
  cgpa_credits: number
  credit_points: number
  current_cgpa?: number
  is_official: boolean
  incomplete_reason?: string
  semesters: Array<{ semester: string; sgpa: number; credits: number }>
}

export interface ExtractionResult {
  semester: number
  file_name: string
  file_size: number
  file_path: string
  extracted_text_preview?: string
  sgpa?: number
  total_credits?: number
  courses: AcademicCourse[]
  warnings: string[]
  extraction_status: string
}

class AcademicApiService {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: `${API_URL}/api/v1/academic`,
      headers: { 'Content-Type': 'application/json' },
    })
    this.client.interceptors.request.use((config) => {
      const token = localStorage.getItem('token')
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    })
  }

  setAuthToken(token: string | null) {
    if (token) {
      this.client.defaults.headers.common['Authorization'] = `Bearer ${token}`
    } else {
      delete this.client.defaults.headers.common['Authorization']
    }
  }

  async extractGradeCard(semester: number, file: File): Promise<ExtractionResult> {
    const form = new FormData()
    form.append('semester', String(semester))
    form.append('file', file)
    const response = await this.client.post('/grade-cards/extract', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return response.data
  }

  async saveGradeCard(payload: {
    semester: number
    file_name: string
    file_path: string
    file_size: number
    sgpa?: number
    total_credits?: number
    courses: AcademicCourse[]
  }): Promise<GradeCard> {
    const response = await this.client.post('/grade-cards', payload)
    return response.data
  }

  async getGradeCards(): Promise<GradeCard[]> {
    const response = await this.client.get('/grade-cards')
    return response.data
  }

  async deleteGradeCard(semester: number) {
    const response = await this.client.delete(`/grade-cards/${semester}`)
    return response.data
  }

  async getDashboard(): Promise<AcademicDashboard> {
    const response = await this.client.get('/dashboard')
    return response.data
  }

  async predictTarget(payload: {
    target_cgpa: number
    remaining_semesters: Array<{
      semester: number
      subjects: Array<{ subject_name: string; course_code?: string; credits: number }>
    }>
  }) {
    const response = await this.client.post('/target-predictor', payload)
    return response.data
  }
}

export default new AcademicApiService()
