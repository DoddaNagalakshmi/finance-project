import React, { useEffect,useState } from 'react'
import { Plus } from 'lucide-react'
import BudgetProgress from '../components/BudgetProgress'
import { api } from '../services/api'
const categories=['Food','Groceries','Shopping','Transportation','Education','Healthcare','Rent','Electricity','Entertainment','Travel','Bills','Subscriptions','Personal Care','Other Expenses']

export default function Budget(){
 const [items,setItems]=useState([]),[open,setOpen]=useState(false),[form,setForm]=useState({category:'Food',amount:'',month:new Date().getMonth()+1,year:new Date().getFullYear()})
 const load=()=>api.get('/api/budgets').then(d=>setItems(d.budgets||[])).catch(()=>{})
 useEffect(() => { load() }, [])
 const submit=async e=>{e.preventDefault();try{const month=`${form.year}-${String(form.month).padStart(2,'0')}`;await api.post('/api/budgets',{category:form.category,amount:Number(form.amount),month});setOpen(false);load()}catch(err){alert(err.message)}}
 return <div className="page"><div className="page-heading"><div><p className="eyebrow">SPENDING LIMITS</p><h1>Budget Management</h1></div><button className="primary-button compact" onClick={()=>setOpen(true)}><Plus size={16}/> Add budget</button></div>
 <section className="card"><div className="card-heading"><div><h3>Monthly category budgets</h3><p>Monitor spending against your limits</p></div></div><div className="budget-list">{items.length?items.map(b=><BudgetProgress key={b.id} label={b.category} spent={b.spent||0} budget={b.amount}/>):<div className="empty-state">No budgets created for this month.</div>}</div></section>
 {open&&<div className="modal-backdrop"><form className="modal" onSubmit={submit}><div className="modal-heading"><h2>Add budget</h2><button type="button" onClick={()=>setOpen(false)}>×</button></div><div className="form-grid"><label>Category<select value={form.category} onChange={e=>setForm({...form,category:e.target.value})}>{categories.map(c=><option key={c}>{c}</option>)}</select></label><label>Amount (₹)<input type="number" min="1" required value={form.amount} onChange={e=>setForm({...form,amount:e.target.value})}/></label></div><div className="modal-actions"><button type="button" className="secondary-button" onClick={()=>setOpen(false)}>Cancel</button><button className="primary-button compact">Save budget</button></div></form></div>}
 </div>
}
