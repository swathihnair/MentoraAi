import React, { createContext, useContext, useState, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '@/services/api'
import academicApi from '@/services/academicApi'

interface User {
  id: string
  email: string
  full_name: string
  is_active: boolean
  is_verified: boolean
  created_at: string
}

interface AuthContextType {
  user: User | null
  loading: boolean
  signUp: (email: string, fullName: string, password: string, profileData?: { studentId?: string; dreamRole?: string; leetcodeUsername?: string }) => Promise<void>
  signIn: (email: string, password: string) => Promise<void>
  signOut: () => void
  refreshUser: () => Promise<void>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  const clearSession = useCallback(() => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    api.setAuthToken(null)
    academicApi.setAuthToken(null)
    setUser(null)
  }, [])

  useEffect(() => {
    const token = localStorage.getItem('token')
    const userStr = localStorage.getItem('user')

    if (!token) {
      clearSession()
      setLoading(false)
      return
    }

    let cachedUser: User | null = null
    try {
      cachedUser = userStr ? JSON.parse(userStr) : null
    } catch (error) {
      console.error('Failed to parse cached user:', error)
      localStorage.removeItem('user')
    }

    api.setAuthToken(token)
    academicApi.setAuthToken(token)
    api.getCurrentUser()
      .then((userData) => {
        localStorage.setItem('user', JSON.stringify(userData))
        setUser(userData)
      })
      .catch((error: any) => {
        if (error?.response?.status === 401) {
          clearSession()
          return
        }

        console.error('Failed to validate saved session:', error)
        setUser(cachedUser)
      })
      .finally(() => setLoading(false))
  }, [clearSession])

  const loadUser = async () => {
    try {
      const userData = await api.getCurrentUser()
      setUser(userData)
    } catch (error: any) {
      console.error('Failed to load user:', error)
      if (error?.response?.status === 401) clearSession()
    } finally {
      setLoading(false)
    }
  }

  const signUp = async (email: string, fullName: string, password: string, profileData?: { studentId?: string; dreamRole?: string; leetcodeUsername?: string }) => {
    const response = await api.signUp({ 
      email, 
      full_name: fullName, 
      password,
      student_id: profileData?.studentId,
      dream_role: profileData?.dreamRole,
      leetcode_username: profileData?.leetcodeUsername
    })
    localStorage.setItem('token', response.access_token)
    localStorage.setItem('user', JSON.stringify(response.user))
    api.setAuthToken(response.access_token)
    academicApi.setAuthToken(response.access_token)
    setUser(response.user)
    navigate('/dashboard')
  }

  const signIn = async (email: string, password: string) => {
    try {
      console.log('AuthContext.signIn: Calling API...')
      const response = await api.signIn({ email, password })
      console.log('AuthContext.signIn: API response received:', response)
      
      localStorage.setItem('token', response.access_token)
      localStorage.setItem('user', JSON.stringify(response.user))
      console.log('AuthContext.signIn: Token and user stored')
      
      api.setAuthToken(response.access_token)
      academicApi.setAuthToken(response.access_token)
      console.log('AuthContext.signIn: Auth headers set')
      
      setUser(response.user)
      console.log('AuthContext.signIn: User set:', response.user)
      
      // Small delay to ensure state update before navigation
      await new Promise(resolve => setTimeout(resolve, 100))
      console.log('AuthContext.signIn: Navigating...')
      navigate('/dashboard')
    } catch (error) {
      console.error('AuthContext.signIn: Error:', error)
      throw error
    }
  }

  const signOut = () => {
    clearSession()
    navigate('/')
  }

  const refreshUser = async () => {
    await loadUser()
  }

  return (
    <AuthContext.Provider value={{ user, loading, signUp, signIn, signOut, refreshUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
