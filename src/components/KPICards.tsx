import React from 'react'

export default function KPICards({ kpis }:{kpis: {title:string, value:string}[]}) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
      {kpis.map((k,i)=> (
        <div key={i} className="rounded-2xl border p-4 shadow-sm bg-white">
          <div className="text-sm opacity-60">{k.title}</div>
          <div className="text-2xl font-semibold">{k.value}</div>
        </div>
      ))}
    </div>
  )
}
