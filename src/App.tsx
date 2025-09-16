import React from 'react'
import Sidebar from './components/Sidebar'
import Topbar from './components/Topbar'
import Dashboard from './pages/Dashboard'
import RosterWorkbench from './pages/RosterWorkbench'
import CrewSelfService from './pages/CrewSelfService'
import ManagerReports from './pages/ManagerReports'

export default function App(){
  const [view,setView] = React.useState('dashboard')
  return (
    <div className="h-screen w-screen flex">
      <Sidebar view={view} setView={setView} />
      <div className="flex-1 flex flex-col">
        <Topbar />
        {view==='dashboard' && <Dashboard />}
        {view==='workbench' && <RosterWorkbench />}
        {view==='crew' && <CrewSelfService />}
        {view==='reports' && <ManagerReports />}
      </div>
    </div>
  )
}
