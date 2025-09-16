import React, { useState } from 'react'
import api from '../lib/api'

export default function CrewSelfService(){
  const [emp,setEmp]=useState('')
  const [rows,setRows]=useState<any[]>([])

  const search = async()=>{
    const { data } = await api.get('/api/q/roster-by-date', {
      params: { d: new Date().toISOString().slice(0,10) }
    })
    setRows(data.filter((r:any)=> r.crew && r.crew.includes(emp)))
  }

  return (
    <div className="p-4 space-y-3">
      <div className="flex gap-2">
        <input placeholder="Employee name"
          value={emp} onChange={e=>setEmp(e.target.value)}
          className="border px-2 py-1 rounded" />
        <button onClick={search} className="px-3 py-1.5 rounded bg-black text-white">My Roster (today)</button>
      </div>
      <div className="rounded border">
        {rows.map((r,i)=> (
          <div key={i} className="px-3 py-2 border-b text-sm">
            {r.flight} • {r.crew} • {r.start}
          </div>
        ))}
      </div>
    </div>
  )
}
