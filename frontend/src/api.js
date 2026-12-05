import axios from 'axios'

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('access')
  if (token) config.headers.Authorization = 'Bearer ' + token
  return config
})

export async function login(username, password) {
  const res = await api.post('/auth/login/', { username, password })
  sessionStorage.setItem('access', res.data.access)
  sessionStorage.setItem('refresh', res.data.refresh)
}

export function logout() {
  sessionStorage.clear()
}

export function isLoggedIn() {
  return !!sessionStorage.getItem('access')
}

export async function getSchedules(stop) {
  const res = await api.get('/transport/schedules/', { params: { stop } })
  return res.data
}

export default api