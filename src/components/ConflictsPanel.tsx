import React from 'react'

type Conflict = { id:string; type:string; severity:'low'|'medium'|'high'; message:string; related:any }

export default function ConflictsPanel({ items, onSelect }:{items:Conflict[], onSelect:(c:Conflict)=>void}) {
  const sev = (s:string)=> ({high:'text-red-600', medium:'text-amber-600', low:'text-slate-600'} as any)[s]
  return (
    <div className="border rounded-2xl p-3 h-full overflow-auto bg-white">
      <div className="font-semibold mb-2">Conflicts & Violations</div>
      {items.length===0? <div className="text-sm opacity-60">No conflicts</div>:
        <ul className="space-y-2">
          {items.map(c=> (
            <li key={c.id} className="text-sm">
              <button className="w-full text-left" onClick={()=>onSelect(c)}>
                <div className={`font-medium ${sev(c.severity)}`}>{c.type} • {c.severity}</div>
                <div className="opacity-70">{c.message}</div>
              </button>
            </li>
          ))}
        </ul>}
    </div>
  )
}
