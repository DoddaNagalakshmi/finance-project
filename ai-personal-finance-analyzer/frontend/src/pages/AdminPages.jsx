import React, { useEffect, useState } from 'react'
import {
  Users, UserCheck, UserPlus, ReceiptText, BrainCircuit, Upload,
  Search, Download, Activity, ShieldCheck, Server, Database
} from 'lucide-react'
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import { api } from '../services/api'

const number = value => new Intl.NumberFormat('en-US').format(value || 0)

function Metric({ icon: Icon, label, value, tone='purple' }) {
  const display = typeof value === 'number' ? number(value) : (value || '—')
  return <div className="summary-card admin-metric"><div className={`summary-icon ${tone}`}><Icon size={19}/></div><div><p>{label}</p><h3>{display}</h3></div></div>
}

function ChartCard({ title, data, dataKey, line=false }) {
  return <section className="card chart-card"><div className="card-heading"><div><h3>{title}</h3><p>Real database activity</p></div></div>
    <div className="chart-height">{data?.length ? <ResponsiveContainer width="100%" height="100%">
      {line ? <LineChart data={data}><CartesianGrid strokeDasharray="3 3" stroke="var(--border)"/><XAxis dataKey="date" hide/><YAxis allowDecimals={false}/><Tooltip/><Line type="monotone" dataKey={dataKey} stroke="#635bdb" strokeWidth={2}/></LineChart> :
      <BarChart data={data}><CartesianGrid strokeDasharray="3 3" stroke="var(--border)"/><XAxis dataKey="name" hide/><YAxis allowDecimals={false}/><Tooltip/><Bar dataKey="count" fill="#635bdb" radius={[5,5,0,0]}/></BarChart>}
    </ResponsiveContainer> : <div className="empty-state">No activity recorded yet.</div>}</div>
  </section>
}

function Overview() {
  const [data, setData] = useState(null)
  useEffect(() => { api.get('/api/admin/dashboard').then(setData).catch(() => {}) }, [])
  const c = data?.cards || {}
  return <div className="page"><div className="page-heading"><div><p className="eyebrow">SYSTEM OVERVIEW</p><h1>Admin Dashboard</h1></div></div>
    <div className="admin-summary-grid">
      <Metric icon={Users} label="Registered users" value={c.total_registered_users}/>
      <Metric icon={UserCheck} label="Active today" value={c.active_users_today} tone="green"/>
      <Metric icon={Activity} label="Active in 7 days" value={c.active_users_7_days} tone="blue"/>
      <Metric icon={Activity} label="Active in 30 days" value={c.active_users_30_days}/>
      <Metric icon={UserPlus} label="Registrations today" value={c.new_registrations_today} tone="green"/>
      <Metric icon={UserPlus} label="Registrations this week" value={c.new_registrations_week}/>
      <Metric icon={UserPlus} label="Registrations this month" value={c.new_registrations_month}/>
      <Metric icon={ReceiptText} label="Expense transactions" value={c.total_expense_transactions} tone="red"/>
      <Metric icon={BrainCircuit} label="AI analysis requests" value={c.total_ai_analysis_requests} tone="blue"/>
      <Metric icon={Upload} label="Uploaded files" value={c.total_uploaded_files}/>
    </div>
    <section className="card"><div className="card-heading"><h3>Recent admin audit activity</h3></div>
      <div className="table-wrap"><table><thead><tr><th>Action</th><th>Target</th><th>Time</th></tr></thead>
      <tbody>{(data?.recent_admin_actions || []).map(row => <tr key={row.id}><td><strong>{row.action.replaceAll('_',' ')}</strong></td><td>{row.target_type || '—'} {row.target_id || ''}</td><td>{new Date(row.created_at).toLocaleString()}</td></tr>)}</tbody></table></div>
    </section>
  </div>
}

function UsersPage() {
  const [data, setData] = useState({ users: [], total: 0, page: 1, pages: 1 })
  const [filters, setFilters] = useState({ search:'', status:'', role:'', start_date:'', end_date:'', page:1 })
  const [detail, setDetail] = useState(null)
  const load = () => api.get(`/api/admin/users?${new URLSearchParams({...filters,page:filters.page,per_page:20}).toString()}`).then(setData).catch(()=>{})
  useEffect(() => { load() }, [filters.page, filters.status, filters.role, filters.start_date, filters.end_date])
  const updateStatus = async (user, account_status) => {
    await api.patch(`/api/admin/users/${user.id}/status`, { account_status })
    load()
  }
  const exportUsers = async () => {
    const blob = await api.download('/api/admin/export/users')
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url; link.download = 'permitted-user-accounts.csv'; link.click()
    URL.revokeObjectURL(url)
  }
  const view = async user => { const result = await api.get(`/api/admin/users/${user.id}`); setDetail(result) }
  return <div className="page"><div className="page-heading"><div><p className="eyebrow">USER GOVERNANCE</p><h1>User Management</h1></div><button className="secondary-button" onClick={exportUsers}><Download size={16}/>Export permitted users</button></div>
    <div className="admin-filters"><div className="search-box"><Search size={16}/><input placeholder="Search name or email" value={filters.search} onChange={e => setFilters({...filters,search:e.target.value})}/></div>
      <select value={filters.status} onChange={e=>setFilters({...filters,status:e.target.value,page:1})}><option value="">All statuses</option><option value="active">Active</option><option value="inactive">Inactive</option><option value="deactivated">Deactivated</option></select>
      <input type="date" value={filters.start_date} onChange={e=>setFilters({...filters,start_date:e.target.value,page:1})}/>
      <input type="date" value={filters.end_date} onChange={e=>setFilters({...filters,end_date:e.target.value,page:1})}/>
      <button className="primary-button compact" onClick={() => { setFilters({...filters,page:1}); load() }}>Apply search</button>
    </div>
    <section className="card"><div className="table-wrap"><table><thead><tr><th>User</th><th>Role</th><th>Status</th><th>Created</th><th>Last login</th><th>Actions</th></tr></thead>
      <tbody>{data.users.map(user => <tr key={user.id}><td><strong>{user.name}</strong><small>{user.email}</small></td><td>{user.role}</td><td><span className={`status-pill ${user.account_status}`}>{user.account_status}</span></td><td>{new Date(user.created_at).toLocaleDateString()}</td><td>{user.last_login_at ? new Date(user.last_login_at).toLocaleString() : 'Never'}</td><td><div className="row-actions"><button title="View" onClick={()=>view(user)}>View</button><button title="Toggle status" onClick={()=>updateStatus(user,user.account_status === 'active' ? 'deactivated' : 'active')}>{user.account_status === 'active' ? 'Deactivate' : 'Activate'}</button></div></td></tr>)}</tbody></table></div>
      <div className="pagination"><span>{number(data.total)} users</span><button disabled={filters.page<=1} onClick={()=>setFilters({...filters,page:filters.page-1})}>Previous</button><span>Page {data.page} of {data.pages}</span><button disabled={filters.page>=data.pages} onClick={()=>setFilters({...filters,page:filters.page+1})}>Next</button></div>
    </section>
    {detail && <div className="modal-backdrop" onMouseDown={()=>setDetail(null)}><div className="modal" onMouseDown={e=>e.stopPropagation()}><div className="modal-heading"><h2>{detail.user.name}</h2><button onClick={()=>setDetail(null)}>×</button></div><div className="detail-grid"><span>Email<b>{detail.user.email}</b></span><span>Status<b>{detail.user.account_status}</b></span><span>Transactions<b>{detail.transaction_count}</b></span><span>AI requests<b>{detail.activity.ai_requests}</b></span><span>Total events<b>{detail.activity.total_events}</b></span></div></div></div>}
  </div>
}

function Analytics() {
  const [visitors,setVisitors]=useState(null), [registrations,setRegistrations]=useState(null), [features,setFeatures]=useState(null)
  useEffect(()=>{api.get('/api/admin/analytics/visitors').then(setVisitors).catch(()=>{});api.get('/api/admin/analytics/registrations').then(setRegistrations).catch(()=>{});api.get('/api/admin/analytics/features').then(setFeatures).catch(()=>{})},[])
  return <div className="page"><div className="page-heading"><div><p className="eyebrow">REAL-TIME INSIGHTS</p><h1>Website Analytics</h1></div></div>
    <div className="summary-grid three"><Metric icon={Activity} label="Website visits" value={visitors?.total_visits}/><Metric icon={Users} label="Unique sessions" value={visitors?.unique_sessions}/><Metric icon={UserCheck} label="Active sessions" value={visitors?.active_sessions}/></div>
    <div className="admin-chart-grid"><ChartCard title="Daily website visitors" data={visitors?.daily} dataKey="count" line/><ChartCard title="User registration trends" data={registrations?.daily} dataKey="count" line/><ChartCard title="Feature usage" data={features?.features} dataKey="count"/></div>
  </div>
}

function ActivityPage() {
  const [data,setData]=useState(null)
  useEffect(()=>{api.get('/api/admin/analytics/activity').then(setData).catch(()=>{})},[])
  return <div className="page"><div className="page-heading"><div><p className="eyebrow">ENGAGEMENT</p><h1>User Activity</h1></div></div><div className="summary-grid three"><Metric icon={UserCheck} label="Active users today" value={data?.active_users_today}/></div><div className="admin-chart-grid"><ChartCard title="Login activity trend" data={data?.login_trend} dataKey="count" line/><ChartCard title="Daily active registered users" data={data?.daily_active_users?.map(x=>({date:x.date,count:x.users}))} dataKey="count" line/></div></div>
}

function TransactionsPage() {
  const [dashboard,setDashboard]=useState(null)
  useEffect(()=>{api.get('/api/admin/dashboard').then(setDashboard).catch(()=>{})},[])
  return <div className="page"><div className="page-heading"><div><p className="eyebrow">TRANSACTION DATA</p><h1>Transaction Statistics</h1></div></div><div className="summary-grid three"><Metric icon={ReceiptText} label="Expense transactions" value={dashboard?.cards?.total_expense_transactions} tone="red"/><Metric icon={Upload} label="Uploaded expense files" value={dashboard?.cards?.total_uploaded_files}/></div></div>
}

function AIPage() {
  const [data,setData]=useState(null)
  useEffect(()=>{api.get('/api/admin/analytics/ai-usage').then(setData).catch(()=>{})},[])
  return <div className="page"><div className="page-heading"><div><p className="eyebrow">AI PERFORMANCE</p><h1>AI Usage Statistics</h1></div></div><div className="summary-grid three"><Metric icon={BrainCircuit} label="Total AI requests" value={data?.total}/><Metric icon={BrainCircuit} label="Requests in 30 days" value={data?.last_30_days} tone="blue"/></div><ChartCard title="Daily AI analysis requests" data={data?.daily} dataKey="count" line/></div>
}

function HealthPage() {
  const [data,setData]=useState(null)
  useEffect(()=>{api.get('/api/admin/system/health').then(setData).catch(()=>{})},[])
  return <div className="page"><div className="page-heading"><div><p className="eyebrow">OPERATIONS</p><h1>System Health</h1></div></div><div className="summary-grid three"><Metric icon={Server} label="Application" value={data?.status === 'healthy' ? 'Healthy' : 'Checking'}/><Metric icon={Database} label="Database" value={data?.database?.status || 'Checking'} tone="green"/></div></div>
}

function SettingsPage() {
  const [settings,setSettings]=useState([]), [json,setJson]=useState('{}'), [message,setMessage]=useState('')
  const load=()=>api.get('/api/admin/settings').then(d=>{setSettings(d.settings||[]);const object={};(d.settings||[]).forEach(x=>object[x.key]=x.value);setJson(JSON.stringify(object,null,2))}).catch(()=>{})
  useEffect(()=>{load()},[])
  const save=async()=>{setMessage('');try{await api.put('/api/admin/settings',JSON.parse(json));setMessage('Settings saved and audit logged.');load()}catch(err){setMessage(err.message)}}
  return <div className="page"><div className="page-heading"><div><p className="eyebrow">CONFIGURATION</p><h1>Admin Settings</h1></div></div><section className="card settings-card"><div className="card-heading"><h3>Application settings JSON</h3></div><textarea value={json} onChange={e=>setJson(e.target.value)} spellCheck="false"/>{message&&<p className="settings-message">{message}</p>}<button className="primary-button" onClick={save}><ShieldCheck size={16}/>Save settings</button></section></div>
}

export default function AdminPages({section}) {
  if(section==='users') return <UsersPage/>
  if(section==='analytics') return <Analytics/>
  if(section==='activity') return <ActivityPage/>
  if(section==='transactions') return <TransactionsPage/>
  if(section==='ai') return <AIPage/>
  if(section==='health') return <HealthPage/>
  if(section==='settings') return <SettingsPage/>
  return <Overview/>
}
