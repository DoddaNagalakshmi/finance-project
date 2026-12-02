import React, { useEffect, useState } from 'react'
import { Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { ArrowDownRight, ArrowUpRight, Landmark, PiggyBank, Wallet, ReceiptText } from 'lucide-react'
import SummaryCard from '../components/SummaryCard'
import { api } from '../services/api'

const money = n => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n || 0)
const COLORS = ['#6d5dfc','#22b8a7','#f59e0b','#ef6a77','#377cf6','#94a3b8']

export default function Dashboard() {
  const [summary, setSummary] = useState(null)
  const [charts, setCharts] = useState(null)
  const [period, setPeriod] = useState('month')
  useEffect(() => { api.get(`/api/dashboard/summary?period=${period}`).then(setSummary).catch(()=>{}); api.get(`/api/dashboard/charts?period=${period}`).then(setCharts).catch(()=>{}) }, [period])
  const s = summary || { total_income: 0, total_expenses: 0, balance: 0, savings: 0, monthly_budget: 0, remaining_budget: 0 }
  return <div className="page">
    <div className="page-heading"><div><p className="eyebrow">OVERVIEW</p><h1>Financial Dashboard</h1></div><select value={period} onChange={e=>setPeriod(e.target.value)}><option value="week">This Week</option><option value="month">This Month</option><option value="last_month">Last Month</option><option value="quarter">Last 3 Months</option><option value="year">This Year</option></select></div>
    <div className="summary-grid">
      <SummaryCard label="Total Income" value={money(s.total_income)} icon={ArrowUpRight} tone="green" trend="All-time income"/>
      <SummaryCard label="Total Expenses" value={money(s.total_expenses)} icon={ArrowDownRight} tone="red" trend="Selected period"/>
      <SummaryCard label="Available Balance" value={money(s.balance)} icon={Wallet} tone="blue"/>
      <SummaryCard label="Total Savings" value={money(s.savings)} icon={PiggyBank} tone="purple"/>
    </div>
    <div className="dashboard-grid">
      <section className="card chart-card wide"><div className="card-heading"><div><h3>Cash flow overview</h3><p>Monthly income and expenses</p></div></div>
        <div className="chart-height"><ResponsiveContainer width="100%" height="100%"><AreaChart data={charts?.monthly || []}><defs><linearGradient id="income" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#22b8a7" stopOpacity={.35}/><stop offset="95%" stopColor="#22b8a7" stopOpacity={0}/></linearGradient></defs><CartesianGrid strokeDasharray="3 3" vertical={false}/><XAxis dataKey="month"/><YAxis/><Tooltip formatter={v=>money(v)}/><Area type="monotone" dataKey="income" stroke="#22b8a7" fill="url(#income)"/><Area type="monotone" dataKey="expenses" stroke="#6d5dfc" fill="#6d5dfc" fillOpacity={.08}/></AreaChart></ResponsiveContainer></div>
      </section>
      <section className="card"><div className="card-heading"><div><h3>Spending by category</h3><p>Where your money goes</p></div></div>
        <div className="pie-height"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={charts?.categories || []} dataKey="amount" nameKey="category" innerRadius={52} outerRadius={82} paddingAngle={3}>{(charts?.categories||[]).map((_,i)=><Cell key={i} fill={COLORS[i%COLORS.length]}/>)}</Pie><Tooltip formatter={v=>money(v)}/></PieChart></ResponsiveContainer></div>
      </section>
      <section className="card"><div className="card-heading"><div><h3>Weekly spending</h3><p>Last 7 days</p></div></div>
        <div className="chart-height small"><ResponsiveContainer width="100%" height="100%"><BarChart data={charts?.weekly || []}><CartesianGrid strokeDasharray="3 3" vertical={false}/><XAxis dataKey="day"/><YAxis/><Tooltip formatter={v=>money(v)}/><Bar dataKey="amount" fill="#6d5dfc" radius={[6,6,0,0]}/></BarChart></ResponsiveContainer></div>
      </section>
      <section className="card wide"><div className="card-heading"><div><h3>Recent transactions</h3><p>Latest account activity</p></div></div>
        <div className="recent-list">{(summary?.recent_transactions || []).slice(0,5).map(t=><div className="recent-row" key={t.id}><span className="recent-icon"><ReceiptText size={17}/></span><div><strong>{t.title}</strong><small>{t.category} · {t.transaction_date}</small></div><b className={t.transaction_type==='income'?'text-green':'text-red'}>{t.transaction_type==='income'?'+':'-'}{money(t.amount)}</b></div>)}</div>
      </section>
      <section className="card ai-summary"><div className="card-heading"><div><h3>AI financial snapshot</h3><p>Based on your real transaction data</p></div></div><p>{summary?.ai_summary || 'Add transactions to generate personalized insights.'}</p></section>
    </div>
  </div>
}
