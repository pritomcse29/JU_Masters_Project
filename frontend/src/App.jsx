import { useEffect, useState } from 'react'
import { Routes, Route, Navigate, Link, useLocation } from 'react-router-dom'
import { logout, isLoggedIn, getMe } from './api'
import Home from './pages/Home'
import Login from './pages/Login'
import Register from './pages/Register'
import Profile from './pages/Profile'
import Seats from './pages/Seats'
import Pay from './pages/Pay'
import Tickets from './pages/Tickets'
import Verify from './pages/Verify'
import Dashboard from './pages/Dashboard'

function Logo() {
  return (
    <Link to="/" className="text-2xl font-bold">
      <span className="text-brand">Easy</span>
      <span className="text-accent">Ticket</span>
    </Link>
  )
}

function Navbar({ loggedIn, role, onLogout }) {
  return (
    <nav className="bg-white border-b border-line">
      <div className="max-w-5xl mx-auto px-4 py-3 flex justify-between items-center">
        <Logo />
        {loggedIn ? (
          <div className="flex gap-4 items-center">
            {role === 'passenger' && <Link to="/tickets" className="text-sm font-medium">My Tickets</Link>}
            {role === 'admin' && <Link to="/dashboard" className="text-sm font-medium">Dashboard</Link>}
            {(role === 'operator' || role === 'admin') && (
              <Link to="/verify" className="text-sm font-medium">Verify Ticket</Link>
            )}
            <Link to="/profile" className="text-sm font-medium">Profile</Link>
            <button onClick={onLogout} className="text-sm font-medium text-brand">Logout</button>
          </div>
        ) : (
          <div className="flex gap-4 items-center">
            <Link to="/register" className="text-sm font-medium">Register</Link>
            <Link to="/login" className="text-sm font-medium text-brand">Login</Link>
          </div>
        )}
      </div>
    </nav>
  )
}

function RequireAuth({ loggedIn, children }) {
  const location = useLocation()
  return loggedIn ? children : <Navigate to="/login" state={{ from: location }} replace />
}

export default function App() {
  const [loggedIn, setLoggedIn] = useState(isLoggedIn())
  const [role, setRole] = useState('')

  useEffect(() => {
    if (loggedIn) {
      getMe().then((me) => setRole(me.role)).catch(() => setRole(''))
    } else {
      setRole('')
    }
  }, [loggedIn])

  function handleLogout() {
    logout()
    setLoggedIn(false)
  }

  const guard = (page) => <RequireAuth loggedIn={loggedIn}>{page}</RequireAuth>

  return (
    <div className="min-h-screen">
      <Navbar loggedIn={loggedIn} role={role} onLogout={handleLogout} />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/login" element={<Login onDone={() => setLoggedIn(true)} />} />
        <Route path="/register" element={<Register onDone={() => setLoggedIn(true)} />} />
        <Route path="/profile" element={guard(<Profile />)} />
        <Route path="/schedule/:id" element={guard(<Seats />)} />
        <Route path="/pay/:id" element={guard(<Pay />)} />
        <Route path="/tickets" element={guard(<Tickets />)} />
        <Route path="/verify" element={guard(<Verify />)} />
        <Route path="/dashboard" element={guard(<Dashboard />)} />
      </Routes>
    </div>
  )
}