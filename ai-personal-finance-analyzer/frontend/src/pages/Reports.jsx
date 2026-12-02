import React, { useState } from 'react'
import { Download, Printer, FileText } from 'lucide-react'
import { api } from '../services/api'
const money=n=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(n||0)
export default function Reports(){
 const [summary,setSummary]=useState(null),[period,setPeriod]=useState('month')
 const load=()=>api.get(`/api/reports/summary?period=${period}`).then(setSummary).catch(()=>{})
 const download=async type=>{const blob=await api.download(`/api/reports/export/${type}?period=${period}`);const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=`finance-report.${type==='pdf'?'pdf':'csv'}`;a.click();URL.revokeObjectURL(url)}
 return <div className="page"><div className="page-heading"><div><p className="eyebrow">DOCUMENTS</p><h1>Financial Reports</h1></div><div className="heading-actions"><select value={period} onChange={e=>setPeriod(e.target.value)}><option value="week">This Week</option><option value="month">This Month</option><option value="year">This Year</option></select></div></div>
 <div className="report-tools"><button className="report-action" onClick={load}><FileText/><span><strong>Generate summary</strong><small>View report data</small></span></button><button className="report-action" onClick={()=>download('pdf')}><Download/><span><strong>Download PDF</strong><small>Professional report</small></span></button><button className="report-action" onClick={()=>download('csv')}><Download/><span><strong>Export CSV</strong><small>Spreadsheet format</small></span></button><button className="report-action" onClick={()=>window.print()}><Printer/><span><strong>Print report</strong><small>Print current view</small></span></button></div>
 {summary&&<section className="card report-summary"><h2>Financial summary</h2><div className="summary-grid three"><div><span>Total income</span><strong>{money(summary.total_income)}</strong></div><div><span>Total expenses</span><strong>{money(summary.total_expenses)}</strong></div><div><span>Available balance</span><strong>{money(summary.balance)}</strong></div></div>{summary.insights&&<div className="insight-list">{summary.insights.map((x,i)=><div className="insight-item" key={i}>{x}</div>)}</div>}</section>}
 </div>
}
