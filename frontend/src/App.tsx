import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { Sidebar } from './components/Sidebar'
import { Dashboard } from './pages/Dashboard'
import { RulesManager } from './pages/RulesManager'
import { ScenarioSimulator } from './pages/ScenarioSimulator'
import { ScenarioComparison } from './pages/ScenarioComparison'
import { ElasticityLab } from './pages/ElasticityLab'
import { Governance } from './pages/Governance'
import { AnimatePresence } from 'framer-motion'

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-void">
        <div className="scanline-overlay" />
        <Sidebar />
        <main className="ml-64">
          <AnimatePresence mode="wait">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/rules" element={<RulesManager />} />
              <Route path="/simulate" element={<ScenarioSimulator />} />
              <Route path="/compare" element={<ScenarioComparison />} />
              <Route path="/elasticity" element={<ElasticityLab />} />
              <Route path="/governance" element={<Governance />} />
            </Routes>
          </AnimatePresence>
        </main>
      </div>
    </BrowserRouter>
  )
}

export default App
