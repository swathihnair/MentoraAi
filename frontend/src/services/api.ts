import axios, { AxiosInstance } from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

class ApiService {
  public client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: `${API_URL}/api/v1`,
      headers: { 'Content-Type': 'application/json' },
    })
    this.client.interceptors.request.use((config) => {
      const token = localStorage.getItem('token')
      if (token) config.headers.Authorization = `Bearer ${token}`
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

  // ── Auth ──────────────────────────────────────────────────────────────────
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
    const r = await this.client.post('/auth/signin', data)
    return r.data
  }

  async getCurrentUser() {
    const r = await this.client.get('/auth/me')
    return r.data
  }

  // ── Profile ───────────────────────────────────────────────────────────────
  async getProfile() {
    const r = await this.client.get('/profile')
    return r.data
  }

  async updateProfile(data: any) {
    const r = await this.client.put('/profile', data)
    return r.data
  }

  async completeOnboarding() {
    const r = await this.client.post('/profile/onboarding/complete')
    return r.data
  }

  async generateRoadmap() {
    const response = await this.client.post('/profile/generate-roadmap')
    return response.data
  }

  // ── LeetCode ──────────────────────────────────────────────────────────────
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

  // ── AI Tutor (Module 1) ───────────────────────────────────────────────────
  async sendChat(data: {
    message: string
    conversation_id?: string | null
    subject?: string | null
    topic?: string | null
    resource_id?: string | null
  }) {
    const r = await this.client.post('/tutor/chat', data)
    return r.data
  }

  async listConversations() {
    const r = await this.client.get('/tutor/conversations')
    return r.data
  }

  async getConversation(id: string) {
    const r = await this.client.get(`/tutor/conversations/${id}`)
    return r.data
  }

  async createConversation(data: { title?: string; subject?: string; topic?: string }) {
    const r = await this.client.post('/tutor/conversations', data)
    return r.data
  }

  async updateConversation(id: string, data: { title?: string; subject?: string; topic?: string }) {
    const r = await this.client.patch(`/tutor/conversations/${id}`, data)
    return r.data
  }

  async deleteConversation(id: string) {
    await this.client.delete(`/tutor/conversations/${id}`)
  }

  async messageFeedback(messageId: string, data: { was_helpful: boolean; feedback_text?: string }) {
    const r = await this.client.post(`/tutor/messages/${messageId}/feedback`, data)
    return r.data
  }

  async getLearningMemory() {
    const r = await this.client.get('/tutor/memory')
    return r.data
  }

  async dismissWeakTopic(topic: string) {
    await this.client.delete(`/tutor/memory/weak-topics/${encodeURIComponent(topic)}`)
  }

  // ── Study Hub ─────────────────────────────────────────────────────────────
  async uploadResource(formData: FormData) {
    const response = await this.client.post('/study/resources/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return response.data
  }

  async listResources() {
    const response = await this.client.get('/study/resources')
    return response.data
  }

  async getResource(id: string) {
    const response = await this.client.get(`/study/resources/${id}`)
    return response.data
  }

  async recordResourceAccess(id: string) {
    const response = await this.client.post(`/study/resources/${id}/access`)
    return response.data
  }

  async getResourceFile(id: string, download = false) {
    return this.client.get(`/study/resources/${id}/file`, {
      params: { download },
      responseType: 'blob',
    })
  }

  async getResourcePreview(id: string) {
    const response = await this.client.get(`/study/resources/${id}/preview`)
    return response.data
  }

  async deleteResource(id: string) {
    const response = await this.client.delete(`/study/resources/${id}`)
    return response.data
  }

  async processResource(id: string) {
    const response = await this.client.post(`/study/resources/${id}/process`)
    return response.data
  }

  async ragSearch(question: string, resourceId?: string, limit = 20) {
    const response = await this.client.post('/study/rag/search', {
      question,
      resource_id: resourceId || null,
      limit,
    })
    return response.data
  }

  async ragSearchSuggestions(prefix: string, resourceId?: string) {
    const response = await this.client.get('/study/rag/suggestions', {
      params: { prefix, resource_id: resourceId || undefined },
    })
    return response.data
  }

  async getSummary(resourceId: string, regenerate = false) {
    const response = await this.client.post(
      `/study/resources/${resourceId}/summary?regenerate=${regenerate}`
    )
    return response.data
  }

  async generateFlashcards(resourceId: string, count = 10) {
    const response = await this.client.post(`/study/resources/${resourceId}/flashcards`, { count })
    return response.data
  }

  async listFlashcards(resourceId: string) {
    const response = await this.client.get(`/study/resources/${resourceId}/flashcards`)
    return response.data
  }

  async generateQuiz(resourceId: string, questionCount = 5, difficulty = 'medium') {
    const response = await this.client.post(`/study/resources/${resourceId}/quiz`, {
      question_count: questionCount,
      difficulty,
    })
    return response.data
  }

  async listQuizzes(resourceId: string) {
    const response = await this.client.get(`/study/resources/${resourceId}/quizzes`)
    return response.data
  }

  async getAdaptiveDashboard(resourceId: string) {
    const response = await this.client.get('/study/adaptive/dashboard', {
      params: { resource_id: resourceId },
    })
    return response.data
  }

  async getRecommendations(topic: string, subject = '', types = 'youtube,course,book', count = 8) {
    const response = await this.client.get('/study/recommendations', {
      params: { topic, subject, types, count },
    })
    return response.data
  }

  // ── Quiz Attempts ─────────────────────────────────────────────────────────

  async submitQuizAttempt(quizId: string, answers: Record<string, string>, timeTakenSeconds?: number) {
    const response = await this.client.post(`/study/quizzes/${quizId}/submit`, {
      answers,
      time_taken_seconds: timeTakenSeconds,
    })
    return response.data
  }

  async getQuizAttempts(quizId: string) {
    const response = await this.client.get(`/study/quizzes/${quizId}/attempts`)
    return response.data
  }

  // ── Flashcard Review (spaced repetition) ─────────────────────────────────

  async reviewFlashcard(flashcardId: string, wasCorrect: boolean) {
    const response = await this.client.post(`/study/flashcards/${flashcardId}/review`, {
      was_correct: wasCorrect,
    })
    return response.data
  }

  // ── AI Tutor ──────────────────────────────────────────────────────────────

  async tutorChat(data: {
    message: string
    conversation_id?: string
    subject?: string
    topic?: string
    resource_id?: string
  }) {
    const response = await this.client.post('/tutor/chat', data)
    return response.data
  }

  async listTutorConversations() {
    const response = await this.client.get('/tutor/conversations')
    return response.data
  }

  async getTutorConversation(conversationId: string) {
    const response = await this.client.get(`/tutor/conversations/${conversationId}`)
    return Array.isArray(response.data) ? response.data : response.data.messages
  }

  async deleteTutorConversation(conversationId: string) {
    const response = await this.client.delete(`/tutor/conversations/${conversationId}`)
    return response.data
  }

  async submitTutorFeedback(messageId: string, wasHelpful: boolean, feedbackText?: string) {
    const response = await this.client.post(`/tutor/feedback/${messageId}`, {
      was_helpful: wasHelpful,
      feedback_text: feedbackText,
    })
    return response.data
  }
}

export default new ApiService()
