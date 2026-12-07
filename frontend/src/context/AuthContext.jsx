import React, { createContext, useContext, useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [token, setToken] = useState(localStorage.getItem('demandcast_token'))
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    const verifyToken = async () => {
      const storedToken = localStorage.getItem('demandcast_token')
      if (!storedToken) {
        setLoading(false)
        return
      }
      try {
        const res = await api.get('/auth/me')
        setUser(res.data)
        setToken(storedToken)
      } catch {
        localStorage.removeItem('demandcast_token')
        setToken(null)
        setUser(null)
      } finally {
        setLoading(false)
      }
    }
    verifyToken()
  }, [])

  const login = async (email, password) => {
    const res = await api.post('/auth/login', { email, password })
    const { access_token, user: userData } = res.data
    localStorage.setItem('demandcast_token', access_token)
    setToken(access_token)
    // Use user object from token response if available, otherwise fetch via /me
    if (userData) {
      setUser(userData)
    } else {
      try {
        const meRes = await api.get('/auth/me', {
          headers: { Authorization: `Bearer ${access_token}` }
        })
        setUser(meRes.data)
      } catch {
        setUser({ email })
      }
    }
    navigate('/dashboard')
    return res.data
  }

  const logout = () => {
    localStorage.removeItem('demandcast_token')
    setToken(null)
    setUser(null)
    navigate('/login')
  }

  const isAuthenticated = !!token && !!user

  return (
    <AuthContext.Provider value={{ user, token, login, logout, isAuthenticated, loading }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth must be used within AuthProvider')
  return context
}

export default AuthContext
