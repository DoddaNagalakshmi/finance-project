import React from 'react'
import { Pencil, Trash2 } from 'lucide-react'
const money = n => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n || 0)

export default function TransactionTable({ transactions = [], onEdit, onDelete }) {
  if (!transactions.length) return <div className="empty-state">No transactions found.</div>
  return (
    <div className="table-wrap"><table>
      <thead><tr><th>Title</th><th>Category</th><th>Method</th><th>Date</th><th>Amount</th><th></th></tr></thead>
      <tbody>{transactions.map(t => (
        <tr key={t.id}>
          <td><strong>{t.title}</strong><small>{t.description}</small></td>
          <td><span className="category-pill">{t.category}</span></td>
          <td>{t.payment_method}</td><td>{t.transaction_date}</td>
          <td className={t.transaction_type === 'income' ? 'text-green' : 'text-red'}>{t.transaction_type === 'income' ? '+' : '-'}{money(t.amount)}</td>
          <td><div className="row-actions"><button onClick={() => onEdit?.(t)}><Pencil size={15}/></button><button onClick={() => onDelete?.(t.id)}><Trash2 size={15}/></button></div></td>
        </tr>
      ))}</tbody>
    </table></div>
  )
}
