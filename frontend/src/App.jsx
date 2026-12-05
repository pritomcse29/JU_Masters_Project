import { useState } from 'react'
import { Routes, Route, Navigate, Link, useLocation } from 'react-router-dom'
import { logout, isLoggedIn } from './api'
import Home from './pages/Home'
import Login from './pages/Login'
import Seats from './pages/Seats'

function Logo() {
  return (
    <Link to="/" className="text-2xl font-bold">
      <span className="text-brand">Easy</span>
      <span className="text-accent">Ticket</span>
    </Link>
  )
}

function Navbar({ loggedIn, onLogout }) {
  return (
    <nav className="bg-white border-b border-line">
      <div className="max-w-5xl mx-auto px-4 py-3 flex justify-between items-center">
        <Logo />
        {loggedIn ? (
          <button onClick={onLogout} className="text-sm font-medium text-brand">Logout</button>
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

  function handleLogout() {
    logout()
    setLoggedIn(false)
  }

  return (
    <div className="min-h-screen">
      <Navbar loggedIn={loggedIn} onLogout={handleLogout} />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/login" element={<Login onDone={() => setLoggedIn(true)} />} />
        <Route
          path="/schedule/:id"
          element={<RequireAuth loggedIn={loggedIn}><Seats /></RequireAuth>}
        />
      </Routes>
    </div>
  )
}