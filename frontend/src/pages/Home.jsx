import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getSchedules, getStops, getBuses } from '../api'

function TypeBadge({ type, label }) {
  const color = type === 'ac' ? 'bg-blue-100 text-brand' : 'bg-gray-100 text-gray-600'
  return <span className={'text-xs font-medium px-2 py-0.5 rounded-full ' + color}>{label}</span>
}

function ScheduleCard({ s, from, to, pickup }) {
  const times = Object.fromEntries(s.stops.map((x) => [x.stop.toLowerCase(), x.time]))
  const key = Object.keys(times).find((k) => from && k.includes(from.toLowerCase()))
  const boardTime = key ? times[key] : null
  const dep = new Date(s.departure_time)
  const depDate = dep.toLocaleDateString('en-GB', {
    weekday: 'short', day: 'numeric', month: 'short', year: 'numeric',
  })
  const link =
    '/schedule/' + s.id +
    '?from=' + encodeURIComponent(from || '') +
    '&to=' + encodeURIComponent(to || '') +
    '&pickup=' + encodeURIComponent(pickup || '')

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
          {pickup ? 'Nearest stop ' : 'Your boarding time at '}<b>{from}</b>:{' '}
          <span className="text-accent font-semibold">{boardTime}</span>
          {pickup && <span className="text-gray-500"> (approximate for your pickup spot)</span>}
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

function Sidebar({ busType, setBusType, busName, setBusName, buses, onReset }) {
  const visible = buses.filter((b) => !busType || b.bus_type === busType)
  const names = []
  visible.forEach((b) => {
    if (!names.find((n) => n.name === b.name)) names.push(b)
  })

  const radio = 'flex items-center gap-2 text-sm cursor-pointer py-1'

  return (
    <aside className="bg-white border border-line rounded-xl p-4 h-fit md:sticky md:top-4">
      <div className="flex justify-between items-center mb-3">
        <h3 className="font-semibold">Filter</h3>
        <button onClick={onReset} className="text-xs text-brand font-medium">Reset</button>
      </div>

      <p className="text-xs uppercase tracking-wide text-gray-500 mb-1">Bus type</p>
      {[['', 'All'], ['ac', 'AC'], ['non_ac', 'Non-AC']].map(([value, label]) => (
        <label key={label} className={radio}>
          <input
            type="radio"
            name="bustype"
            checked={busType === value}
            onChange={() => { setBusType(value); setBusName('') }}
          />
          {label}
        </label>
      ))}

      <hr className="border-line my-3" />

      <p className="text-xs uppercase tracking-wide text-gray-500 mb-1">Bus name</p>
      <label className={radio}>
        <input type="radio" name="busname" checked={busName === ''} onChange={() => setBusName('')} />
        All buses
      </label>
      {names.map((b) => (
        <label key={b.name} className={radio}>
          <input type="radio" name="busname" checked={busName === b.name} onChange={() => setBusName(b.name)} />
          <span className="flex-1">{b.name}</span>
          <TypeBadge type={b.bus_type} label={b.bus_type_label} />
        </label>
      ))}
      {names.length === 0 && <p className="text-sm text-gray-500">No bus found.</p>}
    </aside>
  )
}

const FEATURES = [
  { title: 'Board from any place', text: 'Not at a counter? Write your own pickup spot and the operator will see it on your ticket.' },
  { title: 'Encrypted personal data', text: 'Phone and NID are stored encrypted, never as plain text.' },
  { title: 'Tamper-proof QR ticket', text: 'Every ticket is digitally signed. Fake or reused tickets are rejected.' },
  { title: 'AI-assisted planning', text: 'Demand prediction helps admins plan buses before the rush.' },
]

function matchesStop(stops, text) {
  const t = text.trim().toLowerCase()
  return !t || stops.some((s) => s.name.toLowerCase().includes(t))
}

export default function Home() {
  const [stops, setStops] = useState([])
  const [buses, setBuses] = useState([])
  const [from, setFrom] = useState('')
  const [to, setTo] = useState('')
  const [date, setDate] = useState(new Date().toISOString().slice(0, 10))
  const [search, setSearch] = useState({})
  const [customText, setCustomText] = useState('')
  const [nearest, setNearest] = useState('')
  const [warn, setWarn] = useState('')
  const [busType, setBusType] = useState('')
  const [busName, setBusName] = useState('')
  const [list, setList] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    getStops().then(setStops).catch(() => {})
    getBuses().then(setBuses).catch(() => {})
  }, [])

  useEffect(() => {
    const params = {}
    if (search.from) params.from = search.from
    if (search.to) params.to = search.to
    if (search.date) params.date = search.date
    if (busType) params.bus_type = busType
    if (busName) params.bus = busName
    setLoading(true)
    setError('')
    getSchedules(params)
      .then(setList)
      .catch(() => setError('Could not reach the server. Please try again.'))
      .finally(() => setLoading(false))
  }, [search, busType, busName])

  function runSearch() {
    setWarn('')
    if (!matchesStop(stops, to)) {
      setWarn('Destination "' + to + '" is not a listed stop. Please choose a destination from the suggestions.')
      return
    }
    if (!matchesStop(stops, from)) {
      setCustomText(from.trim())
      setNearest(stops.length ? stops[0].name : '')
      return
    }
    setCustomText('')
    setSearch({ from: from.trim(), to: to.trim(), date, pickup: '' })
  }

  function useCustomPickup() {
    setSearch({ from: nearest, to: to.trim(), date, pickup: customText })
    setCustomText('')
  }

  function resetAll() {
    setBusType('')
    setBusName('')
  }

  const box = 'border border-line rounded-lg p-3 w-full bg-white'

  return (
    <div>
      <div className="bg-brand text-white">
        <div className="max-w-6xl mx-auto px-4 py-12">
          <h1 className="text-3xl font-bold">Book Easy. Travel Smart.</h1>
          <p className="mt-1 opacity-90">Board from a bus stop, or from any place you write yourself.</p>
        </div>
      </div>

      <div className="max-w-6xl mx-auto px-4 -mt-6 pb-10">
        <div className="bg-white border border-line rounded-2xl shadow-sm p-5 grid gap-3 md:grid-cols-4">
          <datalist id="stops">
            {stops.map((s) => <option key={s.id} value={s.name} />)}
          </datalist>
          <input list="stops" className={box} placeholder="From (stop or any place)" value={from} onChange={(e) => setFrom(e.target.value)} />
          <input list="stops" className={box} placeholder="To" value={to} onChange={(e) => setTo(e.target.value)} />
          <input type="date" className={box} value={date} onChange={(e) => setDate(e.target.value)} />
          <button onClick={runSearch} className="bg-accent text-ink font-semibold rounded-lg p-3">
            Search Bus
          </button>
        </div>

        {warn && <p className="mt-3 text-red-600 text-sm">{warn}</p>}

        {customText && (
          <div className="mt-4 bg-white border border-accent rounded-xl p-4 flex flex-col gap-3">
            <p className="text-sm">
              <b>"{customText}"</b> is not a listed bus stop. You can still board from there.
              Choose the <b>nearest listed stop</b>, so we can find the buses that pass nearby:
            </p>
            <div className="flex flex-col sm:flex-row gap-2">
              <select className="border border-line rounded-lg p-2 flex-1" value={nearest} onChange={(e) => setNearest(e.target.value)}>
                {stops.map((s) => <option key={s.id} value={s.name}>{s.name}</option>)}
              </select>
              <button onClick={useCustomPickup} className="bg-brand text-white rounded-lg px-4 py-2 font-medium">
                Use this pickup spot
              </button>
              <button onClick={() => setCustomText('')} className="text-sm text-gray-500 px-2">Cancel</button>
            </div>
          </div>
        )}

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

        {search.pickup && (
          <p className="mt-4 text-sm bg-white border border-line rounded-lg px-3 py-2">
            Your pickup spot: <b>{search.pickup}</b> (nearest stop: {search.from}).
            Times below are for the nearest stop, your spot may be a few minutes earlier or later.
          </p>
        )}

        <div className="mt-6 grid gap-6 md:grid-cols-[240px_1fr]">
          <Sidebar
            busType={busType}
            setBusType={setBusType}
            busName={busName}
            setBusName={setBusName}
            buses={buses}
            onReset={resetAll}
          />

          <div className="grid gap-3 content-start">
            {!loading && !error && (
              <p className="text-sm text-gray-500">
                {list.length} schedule{list.length === 1 ? '' : 's'} found
                {busName ? ' for ' + busName : ''}
              </p>
            )}
            {loading && <p className="text-gray-500">Searching...</p>}
            {error && <p className="text-red-600">{error}</p>}
            {!loading && !error && list.length === 0 && (
              <p className="text-gray-500">No bus found. Try another stop, date or filter.</p>
            )}
            {!loading && list.map((s) => (
              <ScheduleCard key={s.id} s={s} from={search.from} to={search.to} pickup={search.pickup} />
            ))}
          </div>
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