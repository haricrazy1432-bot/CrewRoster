import React from 'react'
import KPICards from '../components/KPICards'

export default function Dashboard(){
  const kpis = [
    {title:'Crew Utilization (wk)', value:'—'},
    {title:'Uncovered Flights', value:'—'},
    {title:'Recovery Time (avg)', value:'—'},
    {title:'Standby Today', value:'—'},
  ]
  return (
    <div className="p-4 space-y-4">
      <KPICards kpis={kpis} />
    </div>
  )
}
