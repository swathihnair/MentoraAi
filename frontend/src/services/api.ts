import axios, { AxiosInstance } from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

class ApiService {
  public client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: `${API_URL}/api/v1`,
      headers: {
        'Content-Type': 'application/json',
      },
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

  // Auth
  async signUp(data: { 
    email: string
    full_name: string
    password: string
    student_id?: string
    dream_role?: string
    leetcode_username?: string
  }) {
    const response = await this.client.post('/auth/signup', data)
    return response.data
  }

  async signIn(data: { email: string; password: string }) {
    const response = await this.client.post('/auth/signin', data)
    return response.data
  }

  async getCurrentUser() {
    const response = await this.client.get('/auth/me')
    return response.data
  }

  // Profile
  async getProfile() {
    const response = await this.client.get('/profile')
    return response.data
  }

  async updateProfile(data: any) {
    const response = await this.client.put('/profile', data)
    return response.data
  }

  async completeOnboarding() {
    const response = await this.client.post('/profile/onboarding/complete')
    return response.data
  }

  async generateRoadmap() {
    const response = await this.client.post('/profile/generate-roadmap')
    return response.data
  }

  async getLeetCodeProfile() {
    const response = await this.client.get('/leetcode/profile')
    return response.data
  }

  async connectLeetCode(username: string) {
    const response = await this.client.post('/leetcode/connect', { username })
    return response.data
  }

  async syncLeetCode() {
    const response = await this.client.post('/leetcode/sync')
    return response.data
  }

  async disconnectLeetCode() {
    const response = await this.client.delete('/leetcode/disconnect')
    return response.data
  }

  async analyzeLeetCode() {
    const response = await this.client.post('/leetcode/analyze')
    return response.data
  }

  async getLeetCodeTopics() {
    const response = await this.client.get('/leetcode/topics')
    return response.data
  }

  async getLeetCodeAssessment() {
    const response = await this.client.get('/leetcode/assessment')
    return response.data
  }

  async getLeetCodeRoadmap() {
    const response = await this.client.get('/leetcode/roadmap')
    return response.data
  }

  async generateLeetCodeRoadmap() {
    const response = await this.client.post('/leetcode/roadmap/generate')
    return response.data
  }

  async updateLeetCodeProgress(problemSlug: string, completed: boolean) {
    const response = await this.client.patch('/leetcode/roadmap/progress', {
      problem_slug: problemSlug,
      completed,
    })
    return response.data
  }
}

export default new ApiService()
