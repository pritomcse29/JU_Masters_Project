import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { register, login } from '../api'

function readErrors(err) {
  const data = err.response && err.response.data
  if (data && typeof data === 'object') {
    return Object.entries(data).map(([k, v]) => k + ': ' + [].concat(v).join(' '))
  }
  return ['Something went wrong']
}

export default function Register({ onDone }) {
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [errors, setErrors] = useState([])
  const navigate = useNavigate()

  async function submit(e) {
    e.preventDefault()
    setErrors([])
    try {
      await register(username, email, password)
      await login(username, password)
      onDone()
      navigate('/profile')
    } catch (err) {
      setErrors(readErrors(err))
    }
  }

  const input = 'border border-line rounded-lg p-2'

  return (
    <form onSubmit={submit} className="bg-white border border-line rounded-xl p-6 max-w-sm mx-auto mt-16 flex flex-col gap-3">
      <h2 className="text-xl font-semibold">Create account</h2>
      <input className={input} placeholder="Username" value={username} onChange={(e) => setUsername(e.target.value)} />
      <input className={input} placeholder="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
      <input className={input} placeholder="Password (min 8 characters)" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
      <button type="submit" className="bg-brand text-white rounded-lg py-2 font-medium">Register</button>
      {errors.map((t) => <p key={t} className="text-red-600 text-sm">{t}</p>)}
      <p className="text-sm text-gray-500">
        Already have an account? <Link to="/login" className="text-brand font-medium">Login</Link>
      </p>
    </form>
  )
}