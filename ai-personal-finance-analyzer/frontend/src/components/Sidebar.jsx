import React from 'react'
import { NavLink } from 'react-router-dom'
import { LayoutDashboard, ArrowLeftRight, BrainCircuit, WalletCards, TrendingUp, Target, MessageSquareText, FileText, Bell, UserRound, Settings, LogOut, Landmark } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

const items = [
  ['/dashboard', LayoutDashboard, 'Dashboard'], ['/transactions', ArrowLeftRight, 'Transactions'],
  ['/analysis', BrainCircuit, 'AI Analysis'], ['/budget', WalletCards, 'Budgets'],
  ['/predictions', TrendingUp, 'Predictions'], ['/savings', Target, 'Savings Goals'],
  ['/chatbot', MessageSquareText, 'AI Assistant'], ['/reports', FileText, 'Reports'],
  ['/notifications', Bell, 'Notifications'], ['/profile', UserRound, 'Profile'], ['/settings', Settings, 'Settings']
]

export default function Sidebar() {
  const { logout } = useAuth()
  return (
    <aside className="sidebar">
      <div className="brand"><span className="brand-mark"><Landmark size={21} /></span><span>Finova AI</span></div>
      <nav>{items.map(([path, Icon, label]) => (
        <NavLink key={path} to={path} className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
          <Icon size={18} /><span>{label}</span>
        </NavLink>
      ))}</nav>
      <button className="nav-item logout" onClick={logout}><LogOut size={18} /><span>Logout</span></button>
    </aside>
  )
}
