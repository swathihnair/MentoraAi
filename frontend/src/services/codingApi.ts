/**
 * Coding Workspace API Service
 * Handles all API calls for Codeforces, GitHub, Topics, Roadmap, and Analytics
 */

import axios, { AxiosInstance } from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

class CodingApiService {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: `${API_URL}/api/v1/coding`,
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

  // ===== CODEFORCES =====

  async connectCodeforces(handle: string) {
    const response = await this.client.post('/codeforces/connect', { handle })
    return response.data
  }

  async getCodeforcesProfile() {
    const response = await this.client.get('/codeforces/profile')
    return response.data
  }

  async syncCodeforcesData() {
    const response = await this.client.post('/codeforces/sync')
    return response.data
  }

  async disconnectCodeforces() {
    const response = await this.client.post('/codeforces/disconnect')
    return response.data
  }

  // ===== LEETCODE =====

  private getAuthHeaders() {
    return {
      'Content-Type': 'application/json',
      ...this.client.defaults.headers.common
    }
  }

  async connectLeetCode(username: string) {
    // Using test endpoint temporarily - no auth required for development
    const response = await axios.post(`${API_URL}/api/v1/leetcode/connect-test`, null, {
      params: { username },
      headers: this.getAuthHeaders()
    })
    return response.data
  }

  async getLeetCodeProfile() {
    // Using test endpoint temporarily - no auth required for development
    const response = await axios.get(`${API_URL}/api/v1/leetcode/test/swathi9633`, {
      headers: this.getAuthHeaders()
    })
    return response.data.profile_data
  }

  async syncLeetCodeProfile() {
    // Using test endpoint temporarily - no auth required for development
    // For now, just re-fetch the profile we already have
    const response = await axios.post(`${API_URL}/api/v1/leetcode/connect-test`, null, {
      params: { username: 'swathi9633' },  // TODO: Get from connected profile
      headers: this.getAuthHeaders()
    })
    return response.data
  }

  async disconnectLeetCode() {
    // Using test endpoint temporarily - no auth required for development
    const response = await axios.delete(`${API_URL}/api/v1/leetcode/disconnect-test`, {
      headers: this.getAuthHeaders()
    })
    return response.data
  }

  async getLeetCodeAnalysis() {
    // Using test endpoint temporarily - no auth required for development
    const response = await axios.get(`${API_URL}/api/v1/leetcode/analysis-test`, {
      headers: this.getAuthHeaders()
    })
    return response.data
  }

  async getCareerRecommendation(username?: string) {
    // Using authenticated endpoint if username provided, otherwise test endpoint
    if (username) {
      // This endpoint is in /api/v1/leetcode/ not /api/v1/coding/
      const response = await axios.get(`${API_URL}/api/v1/leetcode/career-recommendation`, {
        params: { username },
        headers: this.getAuthHeaders()
      })
      return response.data
    } else {
      // Fallback to test endpoint (no auth required)
      const response = await axios.get(`${API_URL}/api/v1/leetcode/career-recommendation-test`, {
        headers: this.getAuthHeaders()
      })
      return response.data
    }
  }

  async getProfileAnalysis() {
    // Groq AI-powered profile analysis
    const response = await axios.get(`${API_URL}/api/v1/leetcode/profile-analysis`, {
      headers: this.getAuthHeaders()
    })
    return response.data
  }

  async getStudyPlan(days: number = 60) {
    // Groq AI-powered personalized study plan
    const response = await axios.get(`${API_URL}/api/v1/leetcode/study-plan`, {
      params: { days },
      headers: this.getAuthHeaders()
    })
    return response.data
  }

  async getStrengthsWeaknesses() {
    // Groq AI analysis of strengths and weaknesses
    const response = await axios.get(`${API_URL}/api/v1/leetcode/strengths-weaknesses`, {
      headers: this.getAuthHeaders()
    })
    return response.data
  }

  async getInterviewPrepPlan() {
    const response = await axios.get(`${API_URL}/api/v1/leetcode/interview-prep`, {
      headers: this.getAuthHeaders()
    })
    return response.data
  }

  // ===== GITHUB =====

  async getGitHubAuthUrl() {
    const response = await this.client.get('/github/auth-url')
    return response.data
  }

  async getGitHubProfile() {
    const response = await this.client.get('/github/profile')
    return response.data
  }

  async disconnectGitHub() {
    const response = await this.client.post('/github/disconnect')
    return response.data
  }

  // ===== TOPICS =====

  async getAllTopics() {
    const response = await this.client.get('/topics')
    return response.data
  }

  async getTopicDetails(topicName: string) {
    const response = await this.client.get(`/topics/${topicName}`)
    return response.data
  }

  // ===== ROADMAP =====

  async generateRoadmap() {
    const response = await this.client.post('/roadmap/generate')
    return response.data
  }

  async getRoadmap() {
    const response = await this.client.get('/roadmap')
    return response.data
  }

  async getRoadmapProgress() {
    const response = await this.client.get('/roadmap/progress')
    return response.data
  }

  async updateRoadmapProgress(phaseId: string, data: {
    problems_completed: number
    is_completed?: boolean
    notes?: string
  }) {
    const response = await this.client.put(`/roadmap/${phaseId}/progress`, data)
    return response.data
  }

  // ===== ANALYTICS =====

  async getAnalyticsOverview() {
    const response = await this.client.get('/analytics/overview')
    return response.data
  }

  async getProblemsByTopic() {
    const response = await this.client.get('/analytics/problems-by-topic')
    return response.data
  }

  async getActivityChart(days: number = 30) {
    const response = await this.client.get(`/analytics/activity-chart?days=${days}`)
    return response.data
  }

  // ===== ACTIVITIES =====

  async addActivity(data: any) {
    const response = await this.client.post('/activities', data)
    return response.data
  }

  async getActivities() {
    const response = await this.client.get('/activities')
    return response.data
  }

  async deleteActivity(activityId: string) {
    const response = await this.client.delete(`/activities/${activityId}`)
    return response.data
  }
}

export default new CodingApiService()
