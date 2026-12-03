import React, { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { ShieldCheck, Mail, Lock } from 'lucide-react'
import { api } from '../services/api'

export default function AdminLogin() {
  const navigate = useNavigate()
  const [form, setForm] = useState({ email: '', password: '' })
  const [error, setError] = useState('')
  if (localStorage.getItem('finance_admin_token')) return <Navigate to="/admin" replace />
  const submit = async event => {
    event.preventDefault()
    setError('')
    try {
      const data = await api.post('/api/admin/auth/login', form)
      localStorage.setItem('finance_admin_token', data.access_token)
      navigate('/admin', { replace: true })
    } catch (err) {
      setError(err.message)
    }
  }
  return <div className="auth-page admin-auth">
    <form className="auth-card" onSubmit={submit}>
      <div className="auth-brand"><span><ShieldCheck size={24}/></span><h1>Finova Admin</h1></div>
      <h2>Secure administrator sign in</h2>
      <p>Authorized staff access only</p>
      {error && <div className="error-box" role="alert">{error}</div>}
      <label>Email address<div className="field-icon"><Mail size={17}/><input type="email" required value={form.email} onChange={e => setForm({...form,email:e.target.value})}/></div></label>
      <label>Password<div className="field-icon"><Lock size={17}/><input type="password" required value={form.password} onChange={e => setForm({...form,password:e.target.value})}/></div></label>
      <button className="primary-button" type="submit">Sign in to admin</button>
    </form>
  </div>
}
