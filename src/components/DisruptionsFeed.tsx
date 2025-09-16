import React from 'react'

type Item = { DisruptionID:number; Type:string; ReportedAt:string; Notes?:string }

export default function DisruptionsFeed({ items }:{items: Item[]}) {
  return (
    <div className="border rounded-2xl p-3 h-full overflow-auto bg-white">
      <div className="font-semibold mb-2">Disruptions</div>
      <ul className="space-y-2">
        {items.map(it=> (
          <li key={it.DisruptionID} className="text-sm">
            <div className="font-medium">{it.Type} <span className="opacity-60">• {new Date(it.ReportedAt).toLocaleString()}</span></div>
            {it.Notes && <div className="opacity-70">{it.Notes}</div>}
          </li>
        ))}
      </ul>
    </div>
  )
}
