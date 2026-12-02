import React, { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { Landmark } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export default function Register() {
  const { register, user } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  if (user) return <Navigate to="/dashboard" replace />
  const submit = async e => { e.preventDefault(); setError(''); try { await register(form.name, form.email, form.password); navigate('/dashboard') } catch (err) { setError(err.message) } }
  return <div className="auth-page"><form className="auth-card" onSubmit={submit}>
    <div className="auth-brand"><span><Landmark size={24}/></span><h1>Finova AI</h1></div>
    <h2>Create account</h2><p>Start your smarter financial journey</p>
    {error && <div className="error-box">{error}</div>}
    <label>Full name<input required value={form.name} onChange={e => setForm({...form,name:e.target.value})}/></label>
    <label>Email address<input type="email" required value={form.email} onChange={e => setForm({...form,email:e.target.value})}/></label>
    <label>Password<input type="password" minLength={6} required value={form.password} onChange={e => setForm({...form,password:e.target.value})}/></label>
    <button className="primary-button" type="submit">Create account</button>
    <small className="auth-switch">Already registered? <Link to="/login">Sign in</Link></small>
  </form></div>
}
