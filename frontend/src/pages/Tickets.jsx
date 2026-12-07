import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getMyBookings, issueTicket, cancelBooking } from '../api'

const badge = {
  pending: 'bg-yellow-100 text-yellow-800',
  confirmed: 'bg-green-100 text-green-800',
  cancelled: 'bg-gray-200 text-gray-600',
}

export default function Tickets() {
  const [list, setList] = useState([])
  const [qr, setQr] = useState({})
  const [error, setError] = useState('')

  function load() {
    getMyBookings().then(setList)
  }

  useEffect(load, [])

  async function showTicket(id) {
    setError('')
    try {
      const res = await issueTicket(id)
      setQr((old) => ({ ...old, [id]: res }))
    } catch {
      setError('Could not create ticket')
    }
  }

  async function cancel(id) {
    if (!window.confirm('Cancel this booking?')) return
    await cancelBooking(id)
    load()
  }

  return (
    <div className="max-w-3xl mx-auto px-4 py-6">
      <h2 className="text-xl font-semibold mb-4">My Tickets</h2>
      {error && <p className="text-red-600 text-sm mb-2">{error}</p>}
      {list.length === 0 && <p className="text-gray-500">No booking yet.</p>}
      <div className="grid gap-3">
        {list.map((b) => (
          <div key={b.id} className="bg-white border border-line rounded-xl p-4">
            <div className="flex justify-between items-start">
              <div>
                <h3 className="font-semibold">{b.route}</h3>
                <p className="text-sm text-gray-500">{new Date(b.departure_time).toLocaleString('en-GB')}</p>
                
              <p className="text-sm">{b.boarding_name} to {b.dropping_name} | Seat <b>{b.seat_number}</b></p>
                              {b.pickup_note && <p className="text-sm text-gray-600">Pickup spot: {b.pickup_note}</p>}
              </div>
              <span className={'text-xs px-2 py-1 rounded-full ' + badge[b.status]}>{b.status}</span>
            </div>

            <div className="flex gap-2 mt-3">
              {b.status === 'pending' && (
                <Link to={'/pay/' + b.id} className="bg-accent text-ink font-semibold rounded-lg px-4 py-2 text-sm">
                  Pay now
                </Link>
              )}
              {b.status === 'confirmed' && (
                <button onClick={() => showTicket(b.id)} className="bg-brand text-white rounded-lg px-4 py-2 text-sm">
                  Show QR Ticket
                </button>
              )}
              {b.status !== 'cancelled' && (
                <button onClick={() => cancel(b.id)} className="text-red-600 text-sm px-2">Cancel</button>
              )}
            </div>

                       {qr[b.id] && (
              <div className="mt-3 flex flex-col items-center gap-2">
                <img src={qr[b.id].qr} alt="Ticket QR" className="w-48 h-48" />
                <p className="text-xs text-gray-500">Show this QR to the bus operator</p>
                <textarea
                  readOnly
                  className="w-full border border-line rounded-lg p-2 text-xs h-16"
                  value={qr[b.id].token}
                />
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}