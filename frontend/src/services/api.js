import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' }
})

// Add JWT token to every request
api.interceptors.request.use(config => {
  const token = localStorage.getItem('demandcast_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Handle 401 globally (but not for auth endpoints themselves)
api.interceptors.response.use(
  res => res,
  err => {
    if (err.response?.status === 401) {
      const url = err.config?.url || ''
      // Don't redirect on login/register calls — let the caller handle the error
      if (!url.includes('/auth/login') && !url.includes('/auth/register')) {
        localStorage.removeItem('demandcast_token')
        window.location.href = '/login'
      }
    }
    return Promise.reject(err)
  }
)

export default api
