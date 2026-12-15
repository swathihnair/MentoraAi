import axios, { AxiosInstance } from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

class ApiService {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: `${API_URL}/api/v1`,
      headers: {
        'Content-Type': 'application/json',
      },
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
}

export default new ApiService()
