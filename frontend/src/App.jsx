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
  const link = 'text-sm font-medium'
  return (
    <nav className="bg-white border-b border-line">
      <div className="max-w-5xl mx-auto px-4 py-3 flex flex-wrap justify-between items-center gap-2">
        <Logo />
        {loggedIn ? (
          <div className="flex flex-wrap gap-x-4 gap-y-1 items-center">
            {role === 'passenger' && <Link to="/tickets" className={link}>My Tickets</Link>}
            {role === 'admin' && <Link to="/dashboard" className={link}>Dashboard</Link>}
            {(role === 'operator' || role === 'admin') && <Link to="/verify" className={link}>Verify Ticket</Link>}
            <Link to="/profile" className={link}>Profile</Link>
            <button onClick={onLogout} className={link + ' text-brand'}>Logout</button>
          </div>
        ) : (
          <div className="flex gap-4 items-center">
            <Link to="/register" className={link}>Register</Link>
            <Link to="/login" className={link + ' text-brand'}>Login</Link>
          </div>
        )}
      </div>
    </nav>
  )
}

function Footer() {
  return (
    <footer className="bg-ink text-gray-300 mt-10">
      <div className="max-w-5xl mx-auto px-4 py-6 flex flex-col md:flex-row md:justify-between gap-2 text-sm">
        <p>
          <span className="font-bold text-white">Easy</span>
          <span className="font-bold text-accent">Ticket</span> | Book Easy. Travel Smart.
        </p>
        <p>Secure AI-Assisted E-Ticket Management System | Academic project, demo payment only</p>
      </div>
    </footer>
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
    <div className="min-h-screen flex flex-col">
      <Navbar loggedIn={loggedIn} role={role} onLogout={handleLogout} />
      <main className="flex-1">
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
      </main>
      <Footer />
    </div>
  )
}