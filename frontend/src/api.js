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

export async function getSchedules(params) {
  const res = await api.get('/transport/schedules/', { params })
  return res.data
}

export async function getStops() {
  const res = await api.get('/transport/stops/')
  return res.data
}

export async function getSchedule(id) {
  const res = await api.get(`/transport/schedules/${id}/`)
  return res.data
}

export async function getSeats(scheduleId) {
  const res = await api.get(`/bookings/seats/${scheduleId}/`)
  return res.data
}

export async function createBooking(data) {
  const res = await api.post('/bookings/', data)
  return res.data
}

export async function getMyBookings() {
  const res = await api.get('/bookings/my/')
  return res.data
}

export async function payBooking(booking, outcome) {
  const res = await api.post('/payments/pay/', { booking, outcome })
  return res.data
}

export async function issueTicket(booking) {
  const res = await api.post('/tickets/issue/', { booking })
  return res.data
}

export async function cancelBooking(id) {
  const res = await api.post(`/bookings/${id}/cancel/`)
  return res.data
}

export async function getMe() {
  const res = await api.get('/auth/me/')
  return res.data
}

export async function verifyTicket(token) {
  const res = await api.post('/tickets/verify/', { token })
  return res.data
}

export async function register(username, email, password) {
  const res = await api.post('/auth/register/', { username, email, password })
  return res.data
}

export async function getProfile() {
  const res = await api.get('/auth/profile/')
  return res.data
}

export async function saveProfile(data) {
  const res = await api.put('/auth/profile/', data)
  return res.data
}

export async function getDashboard() {
  const res = await api.get('/forecast/dashboard/')
  return res.data
}
export async function getBuses() {
  const res = await api.get('/transport/buses/')
  return res.data
}
export default api