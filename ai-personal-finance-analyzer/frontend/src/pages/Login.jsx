import React, { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { Landmark, Mail, Lock } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export default function Login() {
  const { login, user } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({ email: '', password: '' })
  const [error, setError] = useState('')
  if (user) return <Navigate to="/dashboard" replace />
  const submit = async e => { e.preventDefault(); setError(''); try { await login(form.email, form.password); navigate('/dashboard') } catch (err) { setError(err.message) } }
  return <div className="auth-page"><form className="auth-card" onSubmit={submit}>
    <div className="auth-brand"><span><Landmark size={24}/></span><h1>Finova AI</h1></div>
    <h2>Welcome back</h2><p>Sign in to manage your finances</p>
    {error && <div className="error-box">{error}</div>}
    <label>Email address<div className="field-icon"><Mail size={17}/><input type="email" required value={form.email} onChange={e => setForm({...form,email:e.target.value})}/></div></label>
    <label>Password<div className="field-icon"><Lock size={17}/><input type="password" required value={form.password} onChange={e => setForm({...form,password:e.target.value})}/></div></label>
    <button className="primary-button" type="submit">Sign in</button>
    <small className="auth-switch">New here? <Link to="/register">Create an account</Link></small>
  </form></div>
}
