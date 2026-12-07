import { useEffect, useState } from 'react'
import { useParams, useSearchParams, useNavigate } from 'react-router-dom'
import { getSchedule, getSeats, createBooking } from '../api'

export default function Seats() {
  const { id } = useParams()
  const [query] = useSearchParams()
  const navigate = useNavigate()
  const [schedule, setSchedule] = useState(null)
  const [seats, setSeats] = useState([])
  const [selected, setSelected] = useState(null)
  const [boarding, setBoarding] = useState('')
  const [dropping, setDropping] = useState('')
  const [pickupNote, setPickupNote] = useState(query.get('pickup') || '')
  const [error, setError] = useState('')

  function load() {
    getSchedule(id).then((s) => {
      setSchedule(s)
      const wanted = (query.get('from') || '').toLowerCase()
      const match = s.stops.find((x) => wanted && x.stop.toLowerCase().includes(wanted))
      setBoarding(match ? String(match.id) : String(s.stops[0].id))
      const wantedTo = (query.get('to') || '').toLowerCase()
      const matchTo = s.stops.find((x) => wantedTo && x.stop.toLowerCase().includes(wantedTo))
      setDropping(matchTo ? String(matchTo.id) : String(s.stops[s.stops.length - 1].id))
    })
    getSeats(id).then(setSeats)
  }

  useEffect(load, [id])

  async function book() {
    setError('')
    try {
      const booking = await createBooking({
        schedule: Number(id),
        seat_number: selected,
        boarding_stop: Number(boarding),
        dropping_stop: Number(dropping),
        pickup_note: pickupNote,
      })
      navigate('/pay/' + booking.id)
    } catch (err) {
      const data = err.response && err.response.data
      if (err.response && err.response.status === 403) setError('Only passengers can book seats.')
      else if (data) setError(JSON.stringify(data))
      else setError('Something went wrong')
    }
  }

  if (!schedule) return <p className="p-6">Loading...</p>

  return (
    <div className="max-w-5xl mx-auto px-4 py-6 grid gap-6 md:grid-cols-2">
      <div className="bg-white border border-line rounded-xl p-5">
        <h2 className="font-semibold mb-1">{schedule.route}</h2>
        <p className="text-sm text-gray-500 mb-4">{schedule.bus} ({schedule.bus_type_label})</p>

        <div className="flex gap-4 text-xs mb-4">
          <span className="flex items-center gap-1"><i className="w-4 h-4 border border-brand rounded inline-block" /> Free</span>
          <span className="flex items-center gap-1"><i className="w-4 h-4 bg-accent rounded inline-block" /> Selected</span>
          <span className="flex items-center gap-1"><i className="w-4 h-4 bg-gray-300 rounded inline-block" /> Booked</span>
        </div>

        <div className="inline-grid grid-cols-5 gap-2 bg-surface border border-line rounded-xl p-4">
          {seats.map((s, i) => {
            const col = i % 4
            const cls = s.booked
              ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
              : selected === s.seat
                ? 'bg-accent text-ink font-bold'
                : 'bg-white border border-brand text-brand'
            return (
              <div key={s.seat} className="contents">
                {col === 2 && <div />}
                <button
                  disabled={s.booked}
                  onClick={() => setSelected(s.seat)}
                  className={'w-10 h-10 rounded-md text-sm ' + cls}
                >
                  {s.seat}
                </button>
              </div>
            )
          })}
        </div>
      </div>

      <div className="bg-white border border-line rounded-xl p-5 flex flex-col gap-3 h-fit">
        <h3 className="font-semibold">Your trip</h3>
        <label className="text-sm">Boarding stop
          <select className="w-full border border-line rounded-lg p-2 mt-1" value={boarding} onChange={(e) => setBoarding(e.target.value)}>
            {schedule.stops.map((x) => <option key={x.id} value={x.id}>{x.stop} ({x.time})</option>)}
          </select>
        </label>
        <label className="text-sm">Exact pickup spot (optional)
          <input
            className="w-full border border-line rounded-lg p-2 mt-1"
            maxLength={120}
            placeholder="Example: In front of FutureOn Academy"
            value={pickupNote}
            onChange={(e) => setPickupNote(e.target.value)}
          />
          <span className="text-xs text-gray-500">
            If you board away from the stop, write the place here. The bus operator will see it on your ticket. The time above is for the stop, so be ready a little early.
          </span>
        </label>
        <label className="text-sm">Dropping stop
          <select className="w-full border border-line rounded-lg p-2 mt-1" value={dropping} onChange={(e) => setDropping(e.target.value)}>
            {schedule.stops.map((x) => <option key={x.id} value={x.id}>{x.stop} ({x.time})</option>)}
          </select>
        </label>
        <p className="text-sm">Seat: <b>{selected || 'not selected'}</b></p>
        <p className="text-sm">Fare: <b>{schedule.fare} Tk</b></p>
        <button
          disabled={!selected}
          onClick={book}
          className="bg-brand text-white rounded-lg py-2 font-medium disabled:opacity-40"
        >
          Book Seat
        </button>
        {error && <p className="text-red-600 text-sm break-words">{error}</p>}
      </div>
    </div>
  )
}