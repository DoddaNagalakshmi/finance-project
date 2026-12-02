import React, { useEffect,useState } from 'react'
import { Bell, Check } from 'lucide-react'
import { api } from '../services/api'
export default function Notifications(){
 const [items,setItems]=useState([])
 const load=()=>api.get('/api/notifications').then(d=>setItems(d.notifications||[])).catch(()=>{})
 useEffect(() => { load() }, [])
 const read=async id=>{await api.put(`/api/notifications/${id}/read`,{});load()}
 return <div className="page"><div className="page-heading"><div><p className="eyebrow">UPDATES</p><h1>Notifications</h1></div></div><section className="card"><div className="notification-list">{items.length?items.map(n=><div className={`notification-row ${n.is_read?'read':''}`} key={n.id}><span className="notification-icon"><Bell size={17}/></span><div><strong>{n.title}</strong><p>{n.message}</p><small>{new Date(n.created_at).toLocaleString()}</small></div>{!n.is_read&&<button onClick={()=>read(n.id)} title="Mark as read"><Check size={16}/></button>}</div>):<div className="empty-state">You're all caught up.</div>}</div></section></div>
}
