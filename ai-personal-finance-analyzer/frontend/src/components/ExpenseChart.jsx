import React from 'react'
import { Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts'
export default function ExpenseChart({ data=[] }) { return <div className="pie-height"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={data} dataKey="amount" nameKey="category" innerRadius={45} outerRadius={78}/><Tooltip/></PieChart></ResponsiveContainer></div> }
