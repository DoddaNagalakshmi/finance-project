import React, { useEffect, useState } from 'react'
import { Navigate, NavLink, Route, Routes } from 'react-router-dom'
import {
  LayoutDashboard, Users, ChartNoAxesCombined, Activity, ReceiptText,
  BrainCircuit, HeartPulse, Settings, LogOut, ShieldCheck
} from 'lucide-react'
import { api } from '../services/api'
import AdminPages from '../pages/AdminPages'

const items = [
  ['/admin', LayoutDashboard, 'Overview'],
  ['/admin/users', Users, 'User Management'],
  ['/admin/analytics', ChartNoAxesCombined, 'Website Analytics'],
  ['/admin/activity', Activity, 'User Activity'],
  ['/admin/transactions', ReceiptText, 'Transaction Statistics'],
  ['/admin/ai', BrainCircuit, 'AI Usage Statistics'],
  ['/admin/health', HeartPulse, 'System Health'],
  ['/admin/settings', Settings, 'Admin Settings'],
]

export default function AdminLayout() {
  const [authorized, setAuthorized] = useState(null)
  useEffect(() => {
    const token = localStorage.getItem('finance_admin_token')
    if (!token) { setAuthorized(false); return }
    api.get('/api/admin/dashboard').then(() => setAuthorized(true)).catch(() => setAuthorized(false))
  }, [])
  if (authorized === null) return <div className="screen-loader">Checking administrator access...</div>
  if (!authorized) return <Navigate to="/admin/login" replace />
  const logout = async () => {
    await api.post('/api/admin/auth/logout', {}).catch(() => {})
    localStorage.removeItem('finance_admin_token')
    window.location.assign('/admin/login')
  }
  return <div className="app-shell admin-shell">
    <aside className="sidebar admin-sidebar">
      <div className="brand"><span className="brand-mark"><ShieldCheck size={21}/></span><span>Finova Admin</span></div>
      <nav>{items.map(([path, Icon, label]) => <NavLink key={path} to={path} end={path === '/admin'} className={({isActive}) => `nav-item ${isActive ? 'active' : ''}`}><Icon size={18}/><span>{label}</span></NavLink>)}</nav>
      <button className="nav-item logout" onClick={logout}><LogOut size={18}/><span>Logout</span></button>
    </aside>
    <div className="main-shell"><header className="topbar"><strong>Administration Console</strong><span className="admin-live"><i/> Live database</span></header>
      <main className="page-content">
        <Routes>
          <Route index element={<AdminPages section="overview"/>}/>
          <Route path="users" element={<AdminPages section="users"/>}/>
          <Route path="analytics" element={<AdminPages section="analytics"/>}/>
          <Route path="activity" element={<AdminPages section="activity"/>}/>
          <Route path="transactions" element={<AdminPages section="transactions"/>}/>
          <Route path="ai" element={<AdminPages section="ai"/>}/>
          <Route path="health" element={<AdminPages section="health"/>}/>
          <Route path="settings" element={<AdminPages section="settings"/>}/>
        </Routes>
      </main>
    </div>
  </div>
}
