import React, { useEffect,useState } from 'react'
import { Area,AreaChart,CartesianGrid,ResponsiveContainer,Tooltip,XAxis,YAxis } from 'recharts'
import { api } from '../services/api'
const money=n=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(n||0)
export default function Predictions(){
 const [data,setData]=useState(null)
 useEffect(()=>{api.get('/api/ai/predictions').then(setData).catch(()=>{})},[])
 const d=data||{}
 return <div className="page"><div className="page-heading"><div><p className="eyebrow">FORECAST</p><h1>Expense Prediction</h1></div></div>
 {d.sufficient===false?<section className="card empty-feature"><h2>More data needed</h2><p>{d.message}</p></section>:<>
 <div className="summary-grid three"><div className="metric-card"><p>Predicted next month</p><h3>{money(d.predicted_next_month)}</h3></div><div className="metric-card"><p>Estimated monthly savings</p><h3>{money(d.estimated_savings)}</h3></div><div className="metric-card"><p>Confidence</p><h3>{d.confidence||'—'}</h3></div></div>
 <section className="card chart-card"><div className="card-heading"><h3>Actual vs predicted trend</h3></div><div className="chart-height"><ResponsiveContainer width="100%" height="100%"><AreaChart data={d.trend||[]}><CartesianGrid strokeDasharray="3 3" vertical={false}/><XAxis dataKey="month"/><YAxis/><Tooltip formatter={v=>money(v)}/><Area type="monotone" dataKey="actual" stroke="#22b8a7" fill="#22b8a7" fillOpacity={.12}/><Area type="monotone" dataKey="predicted" stroke="#6d5dfc" fill="#6d5dfc" fillOpacity={.08}/></AreaChart></ResponsiveContainer></div></section></>}
 </div>
}
