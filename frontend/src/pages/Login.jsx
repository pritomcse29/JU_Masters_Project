import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { login } from '../api'

export default function Login({ onDone }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const navigate = useNavigate()
  const location = useLocation()

  async function submit(e) {
    e.preventDefault()
    try {
      await login(username, password)
      onDone()
      const back = location.state && location.state.from
      navigate(back ? back.pathname + back.search : '/')
    } catch {
      setError('Wrong username or password')
    }
  }

  return (
    <form onSubmit={submit} className="bg-white border border-line rounded-xl p-6 max-w-sm mx-auto mt-16 flex flex-col gap-3">
      <h2 className="text-xl font-semibold">Login</h2>
      <input className="border border-line rounded-lg p-2" placeholder="Username" value={username} onChange={(e) => setUsername(e.target.value)} />
      <input className="border border-line rounded-lg p-2" placeholder="Password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
      <button type="submit" className="bg-brand text-white rounded-lg py-2 font-medium">Login</button>
      {error && <p className="text-red-600 text-sm">{error}</p>}
      <p className="text-sm text-gray-500">
        New here? <Link to="/register" className="text-brand font-medium">Create account</Link>
      </p>
    </form>
  )
}