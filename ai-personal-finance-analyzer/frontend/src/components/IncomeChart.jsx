import React from 'react'
import { Area, AreaChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
export default function IncomeChart({ data=[] }) { return <ResponsiveContainer width="100%" height="100%"><AreaChart data={data}><XAxis dataKey="month"/><YAxis/><Tooltip/><Area type="monotone" dataKey="income" stroke="#22b8a7" fill="#22b8a7" fillOpacity={.15}/></AreaChart></ResponsiveContainer> }
