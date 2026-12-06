import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getSchedules, getStops } from '../api'

function TypeBadge({ type, label }) {
  const color = type === 'ac' ? 'bg-blue-100 text-brand' : 'bg-gray-100 text-gray-600'
  return <span className={'text-xs font-medium px-2 py-0.5 rounded-full ' + color}>{label}</span>
}

function ScheduleCard({ s, from, to }) {
  const times = Object.fromEntries(s.stops.map((x) => [x.stop.toLowerCase(), x.time]))
  const key = Object.keys(times).find((k) => from && k.includes(from.toLowerCase()))
  const boardTime = key ? times[key] : null
  const dep = new Date(s.departure_time)
  const depDate = dep.toLocaleDateString('en-GB', {
    weekday: 'short', day: 'numeric', month: 'short', year: 'numeric',
  })
  const link = '/schedule/' + s.id + '?from=' + encodeURIComponent(from || '') + '&to=' + encodeURIComponent(to || '')

  return (
    <div className="bg-white border border-line rounded-xl p-4">
      <div className="flex justify-between items-start gap-2">
        <div>
          <h3 className="font-semibold">{s.route}</h3>
          <p className="text-sm text-gray-500 flex items-center gap-2">
            {s.bus} <TypeBadge type={s.bus_type} label={s.bus_type_label} />
          </p>
          <p className="text-sm font-medium text-brand">{depDate}</p>
        </div>
        <p className="text-lg font-bold text-brand whitespace-nowrap">{s.fare} Tk</p>
      </div>
      {boardTime && (
        <p className="mt-2 text-sm bg-surface rounded-lg px-3 py-2">
          Your boarding time at <b>{from}</b>: <span className="text-accent font-semibold">{boardTime}</span>
        </p>
      )}
      <ul className="mt-3 text-sm text-gray-600 flex flex-wrap gap-x-4 gap-y-1">
        {s.stops.map((st) => <li key={st.stop}>{st.stop}: {st.time}</li>)}
      </ul>
      <Link to={link} className="inline-block mt-3 bg-accent text-ink font-semibold rounded-lg px-4 py-2">
        Select Seats
      </Link>
    </div>
  )
}

const FEATURES = [
  { title: 'Board from any stop', text: 'Search by your own stop and see your exact boarding time, not just the starting time.' },
  { title: 'Encrypted personal data', text: 'Phone and NID are stored encrypted, never as plain text.' },
  { title: 'Tamper-proof QR ticket', text: 'Every ticket is digitally signed. Fake or reused tickets are rejected.' },
  { title: 'AI-assisted planning', text: 'Demand prediction helps admins plan buses before the rush.' },
]

export default function Home() {
  const [stops, setStops] = useState([])
  const [from, setFrom] = useState('')
  const [to, setTo] = useState('')
  const [date, setDate] = useState(new Date().toISOString().slice(0, 10))
  const [busType, setBusType] = useState('')
  const [filters, setFilters] = useState({})
  const [list, setList] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    getStops().then(setStops).catch(() => {})
  }, [])

  useEffect(() => {
    const params = {}
    if (filters.from) params.from = filters.from
    if (filters.to) params.to = filters.to
    if (filters.date) params.date = filters.date
    if (filters.busType) params.bus_type = filters.busType
    setLoading(true)
    setError('')
    getSchedules(params)
      .then(setList)
      .catch(() => setError('Could not reach the server. Please try again.'))
      .finally(() => setLoading(false))
  }, [filters])

  const box = 'border border-line rounded-lg p-3 w-full bg-white'

  return (
    <div>
      <div className="bg-brand text-white">
        <div className="max-w-5xl mx-auto px-4 py-12">
          <h1 className="text-3xl font-bold">Book Easy. Travel Smart.</h1>
          <p className="mt-1 opacity-90">Find your bus from any stop, with your exact boarding time.</p>
        </div>
      </div>

      <div className="max-w-5xl mx-auto px-4 -mt-6 pb-10">
        <div className="bg-white border border-line rounded-2xl shadow-sm p-5 grid gap-3 md:grid-cols-5">
          <datalist id="stops">
            {stops.map((s) => <option key={s.id} value={s.name} />)}
          </datalist>
          <input list="stops" className={box} placeholder="From" value={from} onChange={(e) => setFrom(e.target.value)} />
          <input list="stops" className={box} placeholder="To" value={to} onChange={(e) => setTo(e.target.value)} />
          <input type="date" className={box} value={date} onChange={(e) => setDate(e.target.value)} />
          <select className={box} value={busType} onChange={(e) => setBusType(e.target.value)}>
            <option value="">All bus types</option>
            <option value="ac">AC</option>
            <option value="non_ac">Non-AC</option>
          </select>
          <button
            onClick={() => setFilters({ from, to, date, busType })}
            className="bg-accent text-ink font-semibold rounded-lg p-3"
          >
            Search Bus
          </button>
        </div>

        {stops.length > 0 && (
          <div className="mt-4 flex flex-wrap gap-2 items-center">
            <span className="text-sm text-gray-500">Stops:</span>
            {stops.map((s) => (
              <button
                key={s.id}
                onClick={() => setFrom(s.name)}
                className="text-sm border border-line bg-white rounded-full px-3 py-1 hover:border-brand"
              >
                {s.name}
              </button>
            ))}
          </div>
        )}

        <div className="mt-6 grid gap-3">
          {loading && <p className="text-gray-500">Searching...</p>}
          {error && <p className="text-red-600">{error}</p>}
          {!loading && !error && list.length === 0 && (
            <p className="text-gray-500">No bus found. Try another stop, date or bus type.</p>
          )}
          {!loading && list.map((s) => <ScheduleCard key={s.id} s={s} from={filters.from} to={filters.to} />)}
        </div>

        <h2 className="text-xl font-semibold mt-12 mb-4">Why EasyTicket</h2>
        <div className="grid gap-3 sm:grid-cols-2 md:grid-cols-4">
          {FEATURES.map((f) => (
            <div key={f.title} className="bg-white border border-line rounded-xl p-4">
              <div className="w-8 h-1 bg-accent rounded mb-3" />
              <h3 className="font-semibold text-sm">{f.title}</h3>
              <p className="text-sm text-gray-600 mt-1">{f.text}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}