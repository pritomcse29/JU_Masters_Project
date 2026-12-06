import { useEffect, useState } from 'react'
import { getProfile, saveProfile } from '../api'

export default function Profile() {
  const [form, setForm] = useState({ phone: '', nid: '', emergency: '' })
  const [message, setMessage] = useState('')
  const [errors, setErrors] = useState([])

  useEffect(() => {
    getProfile().then(setForm)
  }, [])

  function change(name, value) {
    setForm((old) => ({ ...old, [name]: value }))
  }

  async function save(e) {
    e.preventDefault()
    setMessage('')
    setErrors([])
    const data = {}
    Object.entries(form).forEach(([k, v]) => {
      if (v) data[k] = v
    })
    try {
      const saved = await saveProfile(data)
      setForm(saved)
      setMessage('Profile saved. Your data is stored encrypted.')
    } catch (err) {
      const body = err.response && err.response.data
      if (body && typeof body === 'object') {
        setErrors(Object.entries(body).map(([k, v]) => k + ': ' + [].concat(v).join(' ')))
      } else {
        setErrors(['Something went wrong'])
      }
    }
  }

  const input = 'border border-line rounded-lg p-2 w-full mt-1'

  return (
    <form onSubmit={save} className="bg-white border border-line rounded-xl p-6 max-w-md mx-auto mt-10 flex flex-col gap-3">
      <h2 className="text-xl font-semibold">My Profile</h2>
      <label className="text-sm">Phone (01XXXXXXXXX)
        <input className={input} value={form.phone} onChange={(e) => change('phone', e.target.value)} />
      </label>
      <label className="text-sm">NID number
        <input className={input} value={form.nid} onChange={(e) => change('nid', e.target.value)} />
      </label>
      <label className="text-sm">Emergency contact (01XXXXXXXXX)
        <input className={input} value={form.emergency} onChange={(e) => change('emergency', e.target.value)} />
      </label>
      <button type="submit" className="bg-brand text-white rounded-lg py-2 font-medium">Save</button>
      {message && <p className="text-green-600 text-sm">{message}</p>}
      {errors.map((t) => <p key={t} className="text-red-600 text-sm">{t}</p>)}
    </form>
  )
}