import React from 'react'
export default function SummaryCard({ label, value, icon: Icon, tone = 'blue', trend }) {
  return (
    <div className="summary-card">
      <div className={`summary-icon ${tone}`}>{Icon && <Icon size={20}/>}</div>
      <div><p>{label}</p><h3>{value}</h3>{trend && <small>{trend}</small>}</div>
    </div>
  )
}
