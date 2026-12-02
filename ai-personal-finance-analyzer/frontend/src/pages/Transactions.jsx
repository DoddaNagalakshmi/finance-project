import React, { useEffect, useState } from 'react'
import { Plus, Search, Download } from 'lucide-react'
import TransactionTable from '../components/TransactionTable'
import { api } from '../services/api'

const initial = { title:'', amount:'', transaction_type:'expense', category:'Food', date:'', payment_method:'UPI', description:'' }
const incomeCategories=['Salary','Business','Freelancing','Investments','Gifts','Other Income']
const expenseCategories=['Food','Groceries','Shopping','Transportation','Education','Healthcare','Rent','Electricity','Entertainment','Travel','Bills','Subscriptions','Personal Care','Other Expenses']

export default function Transactions() {
  const [items,setItems]=useState([]), [open,setOpen]=useState(false), [form,setForm]=useState(initial), [editing,setEditing]=useState(null), [search,setSearch]=useState(''), [formError,setFormError]=useState('')
  const load=()=>api.get('/api/transactions').then(d=>setItems(d.transactions||[])).catch(()=>{})
  useEffect(() => { load() }, [])
  const submit=async e=>{
    e.preventDefault()
    setFormError('')
    const amount=Number(form.amount)
    if(!Number.isFinite(amount)||amount<=0){setFormError('Enter an amount greater than zero.');return}
    const payload={...form,amount,date:form.date,transaction_date:form.date}
    try { if(editing) await api.put(`/api/transactions/${editing}`,payload); else await api.post('/api/transactions',payload); setOpen(false);setEditing(null);setForm(initial);load() } catch(err){setFormError(err.message)}
  }
  const edit=t=>{setEditing(t.id);setForm({title:t.title,amount:t.amount,transaction_type:t.transaction_type,category:t.category,date:t.transaction_date,payment_method:t.payment_method,description:t.description||''});setOpen(true)}
  const remove=async id=>{if(confirm('Delete this transaction?')){await api.delete(`/api/transactions/${id}`);load()}}
  const exportCsv=async()=>{const blob=await api.download('/api/reports/export/csv');const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='transactions.csv';a.click();URL.revokeObjectURL(url)}
  const filtered=items.filter(t=>`${t.title} ${t.category}`.toLowerCase().includes(search.toLowerCase()))
  return <div className="page">
    <div className="page-heading"><div><p className="eyebrow">ACCOUNT ACTIVITY</p><h1>Transactions</h1></div><div className="heading-actions"><button className="secondary-button" onClick={exportCsv}><Download size={16}/> Export CSV</button><button className="primary-button compact" onClick={()=>{setEditing(null);setForm(initial);setFormError('');setOpen(true)}}><Plus size={16}/> Add transaction</button></div></div>
    <div className="toolbar"><div className="search-box table-search"><Search size={16}/><input placeholder="Search transactions" value={search} onChange={e=>setSearch(e.target.value)}/></div></div>
    <section className="card"><TransactionTable transactions={filtered} onEdit={edit} onDelete={remove}/></section>
    {open&&<div className="modal-backdrop" onMouseDown={()=>setOpen(false)}><form className="modal" onMouseDown={e=>e.stopPropagation()} onSubmit={submit}>
      <div className="modal-heading"><h2>{editing?'Edit transaction':'Add transaction'}</h2><button type="button" onClick={()=>setOpen(false)}>×</button></div>
      {formError&&<div className="error-box" role="alert">{formError}</div>}
      <div className="form-grid">
        <label className="span-2">Title<input required value={form.title} onChange={e=>setForm({...form,title:e.target.value})}/></label>
        <label>Amount (₹)<input required type="number" min="0.01" max="9999999999.99" step="0.01" value={form.amount} onChange={e=>{setForm({...form,amount:e.target.value});setFormError('')}}/></label>
        <label>Type<select value={form.transaction_type} onChange={e=>setForm({...form,transaction_type:e.target.value,category:e.target.value==='income'?'Salary':'Food'})}><option value="expense">Expense</option><option value="income">Income</option></select></label>
        <label>Category<select value={form.category} onChange={e=>setForm({...form,category:e.target.value})}>{(form.transaction_type==='income'?incomeCategories:expenseCategories).map(c=><option key={c}>{c}</option>)}</select></label>
        <label>Date<input required type="date" value={form.date} onChange={e=>setForm({...form,date:e.target.value})}/></label>
        <label>Payment method<select value={form.payment_method} onChange={e=>setForm({...form,payment_method:e.target.value})}><option>UPI</option><option>Cash</option><option>Credit Card</option><option>Debit Card</option><option>Net Banking</option></select></label>
        <label className="span-2">Description<textarea value={form.description} onChange={e=>setForm({...form,description:e.target.value})}/></label>
      </div>
      <div className="modal-actions"><button type="button" className="secondary-button" onClick={()=>setOpen(false)}>Cancel</button><button className="primary-button compact" type="submit">{editing?'Save changes':'Add transaction'}</button></div>
    </form></div>}
  </div>
}
