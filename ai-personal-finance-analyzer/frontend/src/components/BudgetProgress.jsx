import React from 'react'
export default function BudgetProgress({ label, spent, budget, color = '#6d5dfc' }) {
  const percent = budget ? Math.min(100, (spent / budget) * 100) : 0
  const money = n => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n || 0)
  return (
    <div className="budget-row">
      <div className="budget-label"><span>{label}</span><strong>{money(spent)} <small>/ {money(budget)}</small></strong></div>
      <div className="progress-track"><div style={{ width: `${percent}%`, background: percent >= 100 ? '#ef4444' : percent >= 80 ? '#f59e0b' : color }}/></div>
      <div className="budget-meta"><span>{percent.toFixed(0)}% used</span><span>{money(Math.max(0, budget - spent))} left</span></div>
    </div>
  )
}
