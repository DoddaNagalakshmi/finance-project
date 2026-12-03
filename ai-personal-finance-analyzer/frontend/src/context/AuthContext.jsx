import React, { createContext, useContext, useEffect, useState } from 'react'
import { api } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let sessionId = localStorage.getItem('finance_session_id')
    if (!sessionId) {
      sessionId = crypto.randomUUID ? crypto.randomUUID() : String(Date.now())
      localStorage.setItem('finance_session_id', sessionId)
    }
    fetch((import.meta.env.VITE_API_URL || 'http://localhost:5000') + '/api/analytics/visit', {
      method: 'POST',
      headers: {
        'X-Session-ID': sessionId,
        ...(localStorage.getItem('finance_token') ? { Authorization: `Bearer ${localStorage.getItem('finance_token')}` } : {}),
      },
    }).catch(() => {})
    const handleUnauthorized = () => setUser(null)
    window.addEventListener('finance:unauthorized', handleUnauthorized)
    const token = localStorage.getItem('finance_token')
    if (!token) {
      setLoading(false)
      return () => window.removeEventListener('finance:unauthorized', handleUnauthorized)
    }
    api.get('/api/auth/profile').then(data => setUser(data.user)).catch(() => localStorage.removeItem('finance_token')).finally(() => setLoading(false))
    return () => window.removeEventListener('finance:unauthorized', handleUnauthorized)
  }, [])

  const login = async (email, password) => {
    const data = await api.post('/api/auth/login', { email, password })
    localStorage.setItem('finance_token', data.access_token)
    setUser(data.user)
    return data
  }

  const register = async (name, email, password) => {
    const data = await api.post('/api/auth/register', { name, email, password })
    localStorage.setItem('finance_token', data.access_token)
    setUser(data.user)
    return data
  }

  const logout = () => {
    localStorage.removeItem('finance_token')
    setUser(null)
  }

  return <AuthContext.Provider value={{ user, setUser, loading, login, register, logout }}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)
