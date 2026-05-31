import { Shield, Activity, AlertTriangle } from 'lucide-react'

function App() {
  return (
    <div className="min-h-screen bg-slate-950 text-white flex items-center justify-center">
      <div className="text-center space-y-8 p-12">
        <div className="flex items-center justify-center gap-3">
          <Shield className="w-12 h-12 text-blue-400" />
          <h1 className="text-5xl font-bold tracking-tight">ATIRA</h1>
        </div>
        <p className="text-xl text-slate-400 max-w-lg mx-auto">
          Automotive Threat Intelligence & Risk Assessment Platform
        </p>
        <div className="flex items-center justify-center gap-6 text-sm text-slate-500">
          <div className="flex items-center gap-2">
            <Activity className="w-4 h-4 text-green-400" />
            <span>ISO 21434 TARA</span>
          </div>
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-amber-400" />
            <span>UNECE R155</span>
          </div>
        </div>
        <div className="pt-4">
          <span className="inline-block px-4 py-2 rounded-full bg-blue-500/10 text-blue-400 text-sm border border-blue-500/20">
            🚧 Dashboard Coming Soon — Sprint 3
          </span>
        </div>
      </div>
    </div>
  )
}

export default App
