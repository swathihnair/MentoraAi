import React, { createContext, useContext, useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '@/services/api'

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
  signUp: (email: string, fullName: string, password: string) => Promise<void>
  signIn: (email: string, password: string) => Promise<void>
  signOut: () => void
  refreshUser: () => Promise<void>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    const token = localStorage.getItem('token')
    const userStr = localStorage.getItem('user')
    
    if (token && userStr) {
      try {
        const user = JSON.parse(userStr)
        setUser(user)
        api.setAuthToken(token)
      } catch (error) {
        console.error('Failed to parse user:', error)
        localStorage.removeItem('token')
        localStorage.removeItem('user')
      }
    }
    setLoading(false)
  }, [])

  const loadUser = async () => {
    try {
      const userData = await api.getCurrentUser()
      setUser(userData)
    } catch (error) {
      console.error('Failed to load user:', error)
      localStorage.removeItem('token')
    } finally {
      setLoading(false)
    }
  }

  const signUp = async (email: string, fullName: string, password: string) => {
    const response = await api.signUp({ email, full_name: fullName, password })
    localStorage.setItem('token', response.access_token)
    api.setAuthToken(response.access_token)
    setUser(response.user)
    navigate('/onboarding')
  }

  const signIn = async (email: string, password: string) => {
    const response = await api.signIn({ email, password })
    localStorage.setItem('token', response.access_token)
    api.setAuthToken(response.access_token)
    setUser(response.user)
    navigate('/dashboard')
  }

  const signOut = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    api.setAuthToken(null)
    setUser(null)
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
