import React, { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { api } from '../services/api'
export default function Profile(){
 const {user,setUser}=useAuth(),[name,setName]=useState(user?.name||''),[message,setMessage]=useState('')
 const submit=async e=>{e.preventDefault();try{const d=await api.put('/api/auth/profile',{name});setUser(d.user);setMessage('Profile updated successfully.')}catch(err){setMessage(err.message)}}
 return <div className="page"><div className="page-heading"><div><p className="eyebrow">ACCOUNT</p><h1>Profile</h1></div></div><section className="card profile-card"><div className="profile-avatar">{user?.name?.charAt(0)?.toUpperCase()}</div><form onSubmit={submit}><label>Full name<input value={name} onChange={e=>setName(e.target.value)} required/></label><label>Email address<input value={user?.email||''} disabled/></label><button className="primary-button compact">Save profile</button>{message&&<p className="success-text">{message}</p>}</form></section></div>
}
