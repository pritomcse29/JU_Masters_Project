import { useState } from 'react'
import { verifyTicket } from '../api'

export default function Verify() {
  const [token, setToken] = useState('')
  const [result, setResult] = useState(null)

  async function check() {
    setResult(null)
    try {
      const data = await verifyTicket(token.trim())
      // setResult({ type: 'ok', text: 'VALID ticket. Seat ' + data.seat + ', booking #' + data.booking })
            const pickup = data.pickup_note ? '. Pickup spot: ' + data.pickup_note : ''
      setResult({
        type: 'ok',
        text: 'VALID ticket. Seat ' + data.seat + ', booking #' + data.booking + '. Boarding stop: ' + data.boarding + pickup,
      })
    } catch (err) {
      const status = err.response && err.response.status
      const data = err.response && err.response.data
      if (status === 409) setResult({ type: 'used', text: 'ALREADY USED. This ticket was scanned before.' })
      else if (status === 403) setResult({ type: 'bad', text: 'You are not allowed to verify tickets.' })
      else if (Array.isArray(data)) setResult({ type: 'bad', text: 'REJECTED: ' + data[0] })
      else setResult({ type: 'bad', text: 'REJECTED' })
    }
  }

  const colors = {
    ok: 'bg-green-100 text-green-800',
    used: 'bg-yellow-100 text-yellow-800',
    bad: 'bg-red-100 text-red-800',
  }

  return (
    <div className="max-w-md mx-auto px-4 py-8">
      <div className="bg-white border border-line rounded-xl p-5 flex flex-col gap-3">
        <h2 className="text-xl font-semibold">Verify Ticket</h2>
        <p className="text-sm text-gray-500">Paste the ticket token (from the QR) below.</p>
        <textarea
          className="border border-line rounded-lg p-2 h-28 text-xs"
          value={token}
          onChange={(e) => setToken(e.target.value)}
          placeholder="Ticket token"
        />
        <button onClick={check} disabled={!token} className="bg-brand text-white rounded-lg py-2 font-medium disabled:opacity-40">
          Verify
        </button>
        {result && <p className={'rounded-lg p-3 text-sm font-medium ' + colors[result.type]}>{result.text}</p>}
      </div>
    </div>
  )
}