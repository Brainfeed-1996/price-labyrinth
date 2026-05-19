import { motion } from 'framer-motion'
import { useState } from 'react'
import { Play, AlertCircle } from 'lucide-react'
import { scenariosApi, productsApi, elasticityApi } from '../services/api'
import { DecisionExplanation } from '../components/DecisionExplanation'
import type { ScenarioInput, SimulationResult, Product, ElasticityModel } from '../types'

export const ScenarioSimulator = () => {
  const [formData, setFormData] = useState<ScenarioInput>({
    id: crypto.randomUUID(),
    name: '',
    price_overrides: {},
  })
  const [products, setProducts] = useState<Product[]>([])
  const [elasticityModels, setElasticityModels] = useState<ElasticityModel[]>([])
  const [running, setRunning] = useState(false)
  const [result, setResult] = useState<SimulationResult | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleRunSimulation = async () => {
    setRunning(true)
    setError(null)
    try {
      const response = await scenariosApi.run({
        ...formData,
        products,
      })
      setResult(response.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Simulation failed')
    } finally {
      setRunning(false)
    }
  }

  const handleProductsLoad = async () => {
    try {
      const [productsRes, elasticityRes] = await Promise.all([
        productsApi.list(),
        elasticityApi.list()
      ])
      setProducts(productsRes.data)
      setElasticityModels(elasticityRes.data)
    } catch (err) {}
  }

  return (
    <div className="min-h-screen bg-void">
      <div className="scanline-overlay" />
      
      <div className="p-8 space-y-8">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h1 className="text-3xl font-display font-bold text-brilliant-white mb-2">
            Scenario Simulator
          </h1>
          <p className="text-silver">Run pricing simulations and analyze results</p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <motion.div
            className="glass-card"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
          >
            <h3 className="text-lg font-semibold text-brilliant-white mb-4">Scenario Configuration</h3>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-silver mb-2">Scenario Name</label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  className="input-dark"
                  placeholder="Q4 Holiday Pricing"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-silver mb-2">Price Overrides (JSON)</label>
                <textarea
                  value={JSON.stringify(formData.price_overrides || {}, null, 2)}
                  onChange={(e) => {
                    try {
                      const parsed = JSON.parse(e.target.value)
                      setFormData({ ...formData, price_overrides: parsed })
                    } catch {
                      // Invalid JSON, ignore
                    }
                  }}
                  className="input-dark font-mono text-sm"
                  rows={6}
                  placeholder='{"product-1": 29.99, "product-2": 49.99}'
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-silver mb-2">Elasticity Model</label>
                <select
                  value={formData.elasticity_model_id || ''}
                  onChange={(e) => setFormData({ ...formData, elasticity_model_id: e.target.value || undefined })}
                  className="input-dark"
                  onClick={handleProductsLoad}
                >
                  <option value="">None (Static)</option>
                  {elasticityModels.map(model => (
                    <option key={model.id} value={model.id}>
                      {model.product_id} (ε={model.price_elasticity.toFixed(2)})
                    </option>
                  ))}
                </select>
              </div>

              <button
                onClick={handleRunSimulation}
                disabled={running || !formData.name}
                className="btn-primary w-full disabled:opacity-50"
              >
                <Play className="w-4 h-4 inline mr-2" />
                {running ? 'Running...' : 'Run Simulation'}
              </button>
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
          >
            {error && (
              <motion.div
                className="glass-card p-4 border-cyber/50 mb-4"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
              >
                <div className="flex items-center gap-2 text-cyber">
                  <AlertCircle className="w-5 h-5" />
                  <span>{error}</span>
                </div>
              </motion.div>
            )}

            {result && (
              <div className="space-y-6">
                <motion.div className="glass-card p-6" whileHover={{ y: -4 }}>
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-lg font-semibold text-brilliant-white">Simulation Results</h3>
                    <div className={`text-3xl font-bold ${result.revenue_lift_pct >= 0 ? 'text-neon' : 'text-cyber'}`}>
                      {result.revenue_lift_pct >= 0 ? '+' : ''}{result.revenue_lift_pct.toFixed(1)}%
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <p className="text-xs text-silver">Generated Revenue</p>
                      <p className="text-xl font-bold text-brilliant-white">
                        ${result.generated_revenue.toLocaleString()}
                      </p>
                    </div>
                    <div>
                      <p className="text-xs text-silver">Base Revenue</p>
                      <p className="text-xl font-bold text-brilliant-white">
                        ${result.base_revenue.toLocaleString()}
                      </p>
                    </div>
                  </div>
                </motion.div>

                <DecisionExplanation result={result} />
              </div>
            )}
          </motion.div>
        </div>
      </div>
    </div>
  )
}