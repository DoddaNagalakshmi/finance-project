import { Bell, Moon, Sun, Search } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import React, { useEffect, useState } from 'react'

export default function Navbar() {
  const { user } = useAuth()
  const [dark, setDark] = useState(() => localStorage.getItem('theme') === 'dark')
  useEffect(() => {
    document.documentElement.dataset.theme = dark ? 'dark' : 'light'
    localStorage.setItem('theme', dark ? 'dark' : 'light')
  }, [dark])
  return (
    <header className="topbar">
      <div className="search-box"><Search size={17} /><input placeholder="Search transactions..." /></div>
      <div className="topbar-actions">
        <span className="current-date">{new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'short', year: 'numeric' }).format(new Date())}</span>
        <button className="icon-button" onClick={() => setDark(v => !v)} aria-label="Toggle theme">{dark ? <Sun size={18}/> : <Moon size={18}/>}</button>
        <button className="icon-button notification-button" aria-label="Notifications"><Bell size={18}/><i /></button>
        <div className="avatar">{user?.name?.charAt(0)?.toUpperCase() || 'U'}</div>
      </div>
    </header>
  )
}
