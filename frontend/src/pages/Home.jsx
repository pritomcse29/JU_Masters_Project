import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getSchedules, getStops } from '../api'

function SearchCard({ stops, onSearch }) {
  const [from, setFrom] = useState('')
  const [to, setTo] = useState('')
  const [date, setDate] = useState(new Date().toISOString().slice(0, 10))

  return (
    <div className="bg-white border border-line rounded-2xl shadow-sm p-5 grid gap-3 md:grid-cols-4">
      <datalist id="stops">
        {stops.map((s) => <option key={s.id} value={s.name} />)}
      </datalist>
      <input list="stops" className="border border-line rounded-lg p-3" placeholder="From" value={from} onChange={(e) => setFrom(e.target.value)} />
      <input list="stops" className="border border-line rounded-lg p-3" placeholder="To" value={to} onChange={(e) => setTo(e.target.value)} />
      <input type="date" className="border border-line rounded-lg p-3" value={date} onChange={(e) => setDate(e.target.value)} />
      <button onClick={() => onSearch({ from, to, date })} className="bg-accent text-ink font-semibold rounded-lg p-3">
        Search Bus
      </button>
    </div>
  )
}

function ScheduleCard({ s, from }) {
  const times = Object.fromEntries(s.stops.map((x) => [x.stop.toLowerCase(), x.time]))
  const key = Object.keys(times).find((k) => from && k.includes(from.toLowerCase()))
  const boardTime = key ? times[key] : null
  const dep = new Date(s.departure_time)
  const depDate = dep.toLocaleDateString('en-GB', {
    weekday: 'short', day: 'numeric', month: 'short', year: 'numeric',
  })

  return (
    <div className="bg-white border border-line rounded-xl p-4">
      <div className="flex justify-between items-start">
        <div>
          <h3 className="font-semibold">{s.route}</h3>
          <p className="text-sm text-gray-500">{s.bus}</p>
          <p className="text-sm font-medium text-brand">{depDate}</p>
        </div>
        <p className="text-lg font-bold text-brand">{s.fare} Tk</p>
      </div>
      {boardTime && (
        <p className="mt-2 text-sm">
          Your boarding time at <b>{from}</b>: <span className="text-accent font-semibold">{boardTime}</span>
        </p>
      )}
      <ul className="mt-3 text-sm text-gray-600 flex flex-wrap gap-x-4">
        {s.stops.map((st) => <li key={st.stop}>{st.stop}: {st.time}</li>)}
      </ul>
      <Link
        to={`/schedule/${s.id}?from=${encodeURIComponent(from || '')}&to=${encodeURIComponent('')}`}
        className="inline-block mt-3 bg-accent text-ink font-semibold rounded-lg px-4 py-2"
      >
        Select Seats
      </Link>
    </div>
  )
}

export default function Home() {
  const [stops, setStops] = useState([])
  const [filters, setFilters] = useState({})
  const [list, setList] = useState([])

  useEffect(() => { getStops().then(setStops) }, [])
  useEffect(() => {
    const params = {}
    if (filters.from) params.from = filters.from
    if (filters.to) params.to = filters.to
    if (filters.date) params.date = filters.date
    getSchedules(params).then(setList)
  }, [filters])

  return (
    <div>
      <div className="bg-brand text-white">
        <div className="max-w-5xl mx-auto px-4 py-12">
          <h1 className="text-3xl font-bold">Book Easy. Travel Smart.</h1>
          <p className="mt-1 opacity-90">Find your bus from any stop, with your exact boarding time.</p>
        </div>
      </div>
      <div className="max-w-5xl mx-auto px-4 -mt-6 pb-10">
        <SearchCard stops={stops} onSearch={setFilters} />
        <div className="mt-6 grid gap-3">
          {list.length === 0 && <p className="text-gray-500">No bus found.</p>}
          {list.map((s) => <ScheduleCard key={s.id} s={s} from={filters.from} />)}
        </div>
      </div>
    </div>
  )
}