import React from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './context/AuthContext'
import Sidebar from './components/Sidebar'
import Navbar from './components/Navbar'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import Transactions from './pages/Transactions'
import AIAnalysis from './pages/AIAnalysis'
import Budget from './pages/Budget'
import Predictions from './pages/Predictions'
import SavingsGoals from './pages/SavingsGoals'
import Reports from './pages/Reports'
import Notifications from './pages/Notifications'
import Profile from './pages/Profile'
import Settings from './pages/Settings'
import Chatbot from './pages/Chatbot'
import AdminLogin from './pages/AdminLogin'
import AdminLayout from './components/AdminLayout'

function ProtectedLayout() {
  const { user, loading } = useAuth()
  if (loading) return <div className="screen-loader">Loading your workspace...</div>
  if (!user) return <Navigate to="/login" replace />
  return (
    <div className="app-shell">
      <Sidebar />
      <div className="main-shell">
        <Navbar />
        <main className="page-content">
          <Routes>
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/transactions" element={<Transactions />} />
            <Route path="/analysis" element={<AIAnalysis />} />
            <Route path="/budget" element={<Budget />} />
            <Route path="/predictions" element={<Predictions />} />
            <Route path="/savings" element={<SavingsGoals />} />
            <Route path="/chatbot" element={<Chatbot />} />
            <Route path="/reports" element={<Reports />} />
            <Route path="/notifications" element={<Notifications />} />
            <Route path="/profile" element={<Profile />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/admin/login" element={<AdminLogin />} />
      <Route path="/admin/*" element={<AdminLayout />} />
      <Route path="/*" element={<ProtectedLayout />} />
    </Routes>
  )
}
