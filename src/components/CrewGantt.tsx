import React from 'react'

export default function CrewGantt({ rows }:{rows: {crew:string, blocks:{label:string, start:Date, end:Date, role:string}[]}[]}) {
  return (
    <div className="space-y-3">
      {rows.map(r=> (
        <div key={r.crew}>
          <div className="text-sm font-medium mb-1">{r.crew}</div>
          <div className="w-full bg-slate-100 rounded h-8 relative">
            {r.blocks.map((b,i)=>{
              const duration = (b.end.getTime()-b.start.getTime())/ (1000*60*60)
              const left = ((b.start.getHours())/24)*100
              const width = (duration/24)*100
              return <div key={i} className="absolute top-0 h-8 rounded text-[10px] px-1 flex items-center border"
                style={{left:`${left}%`, width:`${width}%`, background:'white'}}
                title={`${b.label} (${b.role})`}>
                {b.label}
              </div>
            })}
          </div>
        </div>
      ))}
    </div>
  )
}
