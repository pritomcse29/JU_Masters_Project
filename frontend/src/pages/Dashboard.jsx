import { useEffect, useState } from 'react'
import { getDashboard } from '../api'

function Stat({ label, value, color }) {
  return (
    <div className="bg-white border border-line rounded-xl p-4">
      <p className="text-sm text-gray-500">{label}</p>
      <p className={'text-2xl font-bold ' + color}>{value}</p>
    </div>
  )
}

function Bar({ label, value, max, color }) {
  const width = max ? Math.round((value / max) * 100) : 0
  return (
    <div className="flex items-center gap-2 text-sm">
      <span className="w-20">{label}</span>
      <div className="flex-1 bg-surface rounded h-4">
        <div className={'h-4 rounded ' + color} style={{ width: width + '%' }} />
      </div>
      <span className="w-8 text-right">{value}</span>
    </div>
  )
}

export default function Dashboard() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    getDashboard()
      .then(setData)
      .catch(() => setError('Could not load dashboard (admin only).'))
  }, [])

  if (error) return <p className="p-6 text-red-600">{error}</p>
  if (!data) return <p className="p-6">Loading...</p>

  const b = data.bookings
  const max = Math.max(b.pending, b.confirmed, b.cancelled, 1)

  return (
    <div className="max-w-5xl mx-auto px-4 py-6 flex flex-col gap-6">
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold">Admin Dashboard</h2>
        <a
          href="http://127.0.0.1:8000/admin/"
          target="_blank"
          rel="noreferrer"
          className="bg-accent text-ink font-semibold rounded-lg px-4 py-2 text-sm"
        >
          Manage routes and schedules
        </a>
      </div>

      <div className="grid gap-3 md:grid-cols-4">
        <Stat label="Confirmed" value={b.confirmed} color="text-green-600" />
        <Stat label="Pending" value={b.pending} color="text-yellow-600" />
        <Stat label="Cancelled" value={b.cancelled} color="text-gray-500" />
        <Stat label="Revenue (Tk)" value={data.revenue} color="text-brand" />
      </div>

      <div className="bg-white border border-line rounded-xl p-4 flex flex-col gap-2">
        <h3 className="font-semibold">Bookings by status</h3>
        <Bar label="Confirmed" value={b.confirmed} max={max} color="bg-green-500" />
        <Bar label="Pending" value={b.pending} max={max} color="bg-yellow-400" />
        <Bar label="Cancelled" value={b.cancelled} max={max} color="bg-gray-400" />
      </div>

      <div className="bg-white border border-line rounded-xl p-4">
        <h3 className="font-semibold">Upcoming buses: AI prediction vs actual booking</h3>
        <p className="text-xs text-gray-500 mb-3">
          The prediction model is trained on synthetic (fake) data. It shows the pipeline works, not real accuracy.
        </p>
        {data.upcoming.length === 0 && <p className="text-sm text-gray-500">No upcoming schedule.</p>}
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead>
              <tr className="border-b border-line text-gray-500">
                <th className="py-2">Route</th>
                <th>Departure</th>
                <th>Booked</th>
                <th>Predicted</th>
              </tr>
            </thead>
            <tbody>
              {data.upcoming.map((u) => (
                <tr key={u.id} className="border-b border-line">
                  <td className="py-2">{u.route}</td>
                  <td>{new Date(u.departure_time).toLocaleString('en-GB')}</td>
                  <td>{u.booked} / {u.total_seats}</td>
                  <td>{u.predicted === null ? 'n/a' : u.predicted}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}