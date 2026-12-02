import React, { useEffect, useState } from 'react'
import { BrainCircuit, Sparkles, AlertTriangle, Target } from 'lucide-react'
import { api } from '../services/api'
const money=n=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(n||0)

export default function AIAnalysis(){
 const [data,setData]=useState(null)
 useEffect(()=>{api.get('/api/ai/insights').then(setData).catch(()=>{})},[])
 const d=data||{}
 return <div className="page"><div className="page-heading"><div><p className="eyebrow">SMART INSIGHTS</p><h1>AI Expense Analysis</h1></div></div>
 <div className="summary-grid four">
  <div className="metric-card"><BrainCircuit/><p>Highest category</p><h3>{d.highest_category?.category||'—'}</h3><small>{money(d.highest_category?.amount)}</small></div>
  <div className="metric-card"><Target/><p>Average monthly spend</p><h3>{money(d.average_monthly_spending)}</h3></div>
  <div className="metric-card"><Sparkles/><p>Savings rate</p><h3>{d.savings_percentage?.toFixed?.(1)||0}%</h3></div>
  <div className="metric-card"><AlertTriangle/><p>Unusual expenses</p><h3>{d.unusual_expenses?.length||0}</h3></div>
 </div>
 <div className="split-grid"><section className="card"><div className="card-heading"><h3>Personalized insights</h3></div><div className="insight-list">{(d.insights||['No insights yet. Add transactions to begin.']).map((x,i)=><div className="insight-item" key={i}><Sparkles size={17}/><p>{typeof x==='string'?x:x.message}</p></div>)}</div></section>
 <section className="card"><div className="card-heading"><h3>Saving suggestions</h3></div><div className="insight-list">{(d.suggestions||['Track spending consistently to receive recommendations.']).map((x,i)=><div className="insight-item green" key={i}><Target size={17}/><p>{x}</p></div>)}</div></section></div>
 </div>
}
