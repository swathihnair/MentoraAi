import api from './api'

class ATSService {
  /**
   * Extract job description data
   */
  async extractJobDescription(jobDescription: string) {
    const response = await api.client.post('/ats/extract-jd', {
      job_description: jobDescription
    })
    return response.data
  }

  /**
   * Perform ATS analysis
   */
  async analyzeResume(
    resumePath: string,
    jobDescription: string,
    targetRole?: string
  ) {
    const response = await api.client.post('/ats/analyze', {
      resume_path: resumePath,
      job_description: jobDescription,
      target_role: targetRole
    })
    return response.data
  }

  /**
   * Generate improvement suggestions
   */
  async generateSuggestions(analysisId: string) {
    const response = await api.client.post(`/ats/suggestions/${analysisId}`)
    return response.data
  }

  /**
   * Get suggestions for an analysis
   */
  async getSuggestions(analysisId: string) {
    const response = await api.client.get(`/ats/suggestions/${analysisId}`)
    return response.data
  }

  /**
   * Accept a suggestion
   */
  async acceptSuggestion(suggestionId: string) {
    const response = await api.client.patch(`/ats/suggestions/${suggestionId}`, {
      is_accepted: true
    })
    return response.data
  }

  /**
   * Reject a suggestion
   */
  async rejectSuggestion(suggestionId: string) {
    const response = await api.client.patch(`/ats/suggestions/${suggestionId}`, {
      is_accepted: false
    })
    return response.data
  }

  /**
   * Get analysis history
   */
  async getHistory(limit: number = 20) {
    const response = await api.client.get('/ats/history', {
      params: { limit }
    })
    return response.data
  }

  /**
   * Get specific analysis
   */
  async getAnalysis(analysisId: string) {
    const response = await api.client.get(`/ats/${analysisId}`)
    return response.data
  }

  /**
   * Download corrected resume
   */
  async downloadResume(analysisId: string, format: 'pdf' | 'docx') {
    const response = await api.client.get(
      `/ats/download/${analysisId}`,
      {
        params: { format },
        responseType: 'blob'
      }
    )
    return response.data
  }
}

export default new ATSService()
