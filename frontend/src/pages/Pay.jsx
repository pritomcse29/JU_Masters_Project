import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { getMyBookings, payBooking } from '../api'

export default function Pay() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [booking, setBooking] = useState(null)
  const [loaded, setLoaded] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    getMyBookings().then((list) => {
      setBooking(list.find((b) => b.id === Number(id)) || null)
      setLoaded(true)
    })
  }, [id])

  async function pay(outcome) {
    setError('')
    setMessage('')
    try {
      const res = await payBooking(Number(id), outcome)
      if (res.payment_status === 'success') navigate('/tickets')
      else if (res.payment_status === 'cancelled') navigate('/')
      else setMessage('Payment failed. You can try again.')
    } catch (err) {
      const data = err.response && err.response.data
      setError(data ? JSON.stringify(data) : 'Something went wrong')
    }
  }

  if (!loaded) return <p className="p-6">Loading...</p>
  if (!booking) return <p className="p-6">Booking not found.</p>

  const when = new Date(booking.departure_time).toLocaleString('en-GB')

  return (
    <div className="max-w-md mx-auto px-4 py-8">
      <div className="bg-white border border-line rounded-xl p-5 flex flex-col gap-2">
        <h2 className="text-xl font-semibold">Payment</h2>
        <p className="text-sm text-gray-500">Demo payment (no real money)</p>
        <hr className="border-line my-2" />
        <p><b>{booking.route}</b></p>
        <p className="text-sm">Departure: {when}</p>
        <p className="text-sm">From <b>{booking.boarding_name}</b> to <b>{booking.dropping_name}</b></p>
        {booking.pickup_note && <p className="text-sm">Pickup spot: <b>{booking.pickup_note}</b></p>}
        <p className="text-sm">Seat: <b>{booking.seat_number}</b></p>
        <p className="text-lg font-bold text-brand">Total: {booking.fare} Tk</p>

        {booking.status === 'pending' ? (
          <div className="flex flex-col gap-2 mt-3">
            <button onClick={() => pay('success')} className="bg-brand text-white rounded-lg py-2 font-medium">
              Pay Now (success)
            </button>
            <button onClick={() => pay('failed')} className="border border-line rounded-lg py-2">
              Simulate failed payment
            </button>
            <button onClick={() => pay('cancelled')} className="text-red-600 py-2">
              Cancel booking
            </button>
          </div>
        ) : (
          <p className="mt-3 text-sm">This booking is already <b>{booking.status}</b>.</p>
        )}
        {message && <p className="text-red-600 text-sm">{message}</p>}
        {error && <p className="text-red-600 text-sm break-words">{error}</p>}
      </div>
    </div>
  )
}