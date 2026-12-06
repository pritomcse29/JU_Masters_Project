import { useEffect, useState } from 'react'
import { Routes, Route, Navigate, Link, useLocation } from 'react-router-dom'
import { logout, isLoggedIn, getMe } from './api'
import Home from './pages/Home'
import Login from './pages/Login'
import Seats from './pages/Seats'
import Pay from './pages/Pay'
import Tickets from './pages/Tickets'
import Verify from './pages/Verify'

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
            {(role === 'operator' || role === 'admin') && (
              <Link to="/verify" className="text-sm font-medium">Verify Ticket</Link>
            )}
            <button onClick={onLogout} className="text-sm font-medium text-brand">Logout</button>
          </div>
        ) : (
          <Link to="/login" className="text-sm font-medium text-brand">Login</Link>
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

  return (
    <div className="min-h-screen">
      <Navbar loggedIn={loggedIn} role={role} onLogout={handleLogout} />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/login" element={<Login onDone={() => setLoggedIn(true)} />} />
        <Route path="/schedule/:id" element={<RequireAuth loggedIn={loggedIn}><Seats /></RequireAuth>} />
        <Route path="/pay/:id" element={<RequireAuth loggedIn={loggedIn}><Pay /></RequireAuth>} />
        <Route path="/tickets" element={<RequireAuth loggedIn={loggedIn}><Tickets /></RequireAuth>} />
        <Route path="/verify" element={<RequireAuth loggedIn={loggedIn}><Verify /></RequireAuth>} />
      </Routes>
    </div>
  )
}