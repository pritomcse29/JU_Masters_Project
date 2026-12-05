import { useEffect, useState } from 'react'
import { login, logout, isLoggedIn, getSchedules } from './api'
import './App.css'

function Login({ onDone }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')

  async function submit(e) {
    e.preventDefault()
    try {
      await login(username, password)
      onDone()
    } catch {
      setError('Wrong username or password')
    }
  }

  return (
    <form onSubmit={submit} className="card">
      <h2>Login</h2>
      <input placeholder="Username" value={username} onChange={(e) => setUsername(e.target.value)} />
      <input placeholder="Password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
      <button type="submit">Login</button>
      {error && <p className="error">{error}</p>}
    </form>
  )
}

function Schedules() {
  const [stop, setStop] = useState('')
  const [list, setList] = useState([])

  useEffect(() => {
    getSchedules(stop).then(setList)
  }, [stop])

  return (
    <div>
      <input
        className="search"
        placeholder="Search by stop (e.g. JU)"
        value={stop}
        onChange={(e) => setStop(e.target.value)}
      />
      {list.length === 0 && <p>No schedule found</p>}
      {list.map((s) => (
        <div key={s.id} className="card">
          <h3>{s.route}</h3>
          <p>Bus: {s.bus} | Fare: {s.fare} Tk</p>
          <p>Departure: {new Date(s.departure_time).toLocaleString()}</p>
          <ul>
            {s.stops.map((st) => (
              <li key={st.stop}>{st.stop}: {st.time}</li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  )
}

export default function App() {
  const [loggedIn, setLoggedIn] = useState(isLoggedIn())

  function handleLogout() {
    logout()
    setLoggedIn(false)
  }

  return (
    <div className="page">
      <h1>E-Ticket</h1>
      {loggedIn ? (
        <div>
          <button onClick={handleLogout}>Logout</button>
          <Schedules />
        </div>
      ) : (
        <Login onDone={() => setLoggedIn(true)} />
      )}
    </div>
  )
}