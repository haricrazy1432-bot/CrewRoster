import React, { useState } from 'react'
import api from '../lib/api'

export default function ManagerReports(){
  const [month,setMonth]=useState('9')
  const [year,setYear]=useState('2025')
  const [data,setData]=useState<any>(null)

  const run = async()=>{
    const res = await api.get('/api/reports/compliance', { params: { month, year } })
    setData(res.data)
  }

  return (
    <div className="p-4 space-y-3">
      <div className="flex gap-2">
        <input className="border px-2 py-1 rounded" value={month} onChange={e=>setMonth(e.target.value)} />
        <input className="border px-2 py-1 rounded" value={year} onChange={e=>setYear(e.target.value)} />
        <button onClick={run} className="px-3 py-1.5 rounded bg-black text-white">Generate Compliance</button>
      </div>
      <pre className="rounded border p-3 text-sm">{JSON.stringify(data,null,2)}</pre>
    </div>
  )
}
