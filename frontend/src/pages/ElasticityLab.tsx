import { motion } from 'framer-motion'
import { useState, useEffect, useCallback } from 'react'
import { Zap, Plus, AlertCircle, LineChart } from 'lucide-react'
import { elasticityApi } from '../services/api'
import { ScatterChart, Scatter, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import type { ElasticityModel } from '../types'
import { format } from 'date-fns'

export const ElasticityLab = () => {
  const [models, setModels] = useState<ElasticityModel[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedModel, setSelectedModel] = useState<ElasticityModel | null>(null)
  const [showForm, setShowForm] = useState(false)
  const [formData, setFormData] = useState({
    product_id: '',
    prices: '',
    demands: '',
  })
  const [training, setTraining] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const loadModels = useCallback(async () => {
    try {
      const res = await elasticityApi.list()
      setModels(res.data)
    } catch {}
    setLoading(false)
  }, [])

  useEffect(() => {
    loadModels()
  }, [loadModels])

  const handleTrain = async () => {
    setError(null)
    setTraining(true)
    try {
      const prices = formData.prices.split(',').map((s) => parseFloat(s.trim())).filter(v => !isNaN(v))
      const demands = formData.demands.split(',').map((s) => parseFloat(s.trim())).filter(v => !isNaN(v))
      if (prices.length < 2 || demands.length < 2) {
        setError('At least two data points are required')
        setTraining(false)
        return
      }
      const res = await elasticityApi.train({
        product_id: formData.product_id,
        prices,
        demands,
      })
      setModels(prev => [res.data, ...prev])
      setShowForm(false)
      setFormData({ product_id: '', prices: '', demands: '' })
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Training failed')
    } finally {
      setTraining(false)
    }
  }

  const chartData = (selectedModel
    ? Array.from({ length: 50 }, (_, i) => {
        const price = (i + 1) * 10
        const demand = Math.exp(selectedModel.intercept + selectedModel.price_elasticity * price)
        return { price, demand }
      })
    : []
  )

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.1 } },
  }
  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: { opacity: 1, y: 0 },
  }

  return (
    <div className="min-h-screen bg-void">
      <div className="scanline-overlay" />
      <motion.div
        className="p-8 space-y-8"
        variants={containerVariants}
        initial="hidden"
        animate="visible"
      >
        <motion.div variants={itemVariants}>
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-display font-bold text-brilliant-white mb-2">
                Elasticity Lab
              </h1>
              <p className="text-silver">Train and manage price elasticity models</p>
            </div>
            <button onClick={() => setShowForm(!showForm)} className="btn-primary">
              <Plus className="w-4 h-4 inline mr-2" />
              Train Model
            </button>
          </div>
        </motion.div>

        {showForm && (
          <motion.div
            className="glass-card p-6"
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <h3 className="text-lg font-semibold text-brilliant-white mb-4">Train New Elasticity Model</h3>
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
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-silver mb-2">Product ID</label>
                <input
                  type="text"
                  value={formData.product_id}
                  onChange={(e) => setFormData({ ...formData, product_id: e.target.value })}
                  className="input-dark"
                  placeholder="product-001"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-silver mb-2">
                  Prices (comma-separated)
                </label>
                <input
                  type="text"
                  value={formData.prices}
                  onChange={(e) => setFormData({ ...formData, prices: e.target.value })}
                  className="input-dark font-mono"
                  placeholder="10, 20, 30, 40, 50"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-silver mb-2">
                  Demands (comma-separated)
                </label>
                <input
                  type="text"
                  value={formData.demands}
                  onChange={(e) => setFormData({ ...formData, demands: e.target.value })}
                  className="input-dark font-mono"
                  placeholder="200, 180, 150, 120, 90"
                />
              </div>
              <div className="flex gap-3">
                <button onClick={handleTrain} disabled={training} className="btn-primary">
                  <LineChart className="w-4 h-4 inline mr-2" />
                  {training ? 'Training...' : 'Train Model'}
                </button>
                <button onClick={() => setShowForm(false)} className="btn-cyber">
                  Cancel
                </button>
              </div>
            </div>
          </motion.div>
        )}

        {loading ? (
          <motion.div className="text-center py-12" variants={itemVariants}>
            <div className="animate-pulse text-silver">Loading models...</div>
          </motion.div>
        ) : (
          <motion.div className="space-y-6" variants={containerVariants}>
            {/* Scatter / fitted-curve chart */}
            {selectedModel && chartData.length > 0 && (
              <motion.div className="glass-card p-6" variants={itemVariants}>
                <h3 className="text-lg font-semibold text-brilliant-white mb-4">
                  Fitted Curve: {selectedModel.product_id}
                </h3>
                <ResponsiveContainer width="100%" height={300}>
                  <ScatterChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="price" name="Price" tick={{ fill: '#94A3B8' }} />
                    <YAxis dataKey="demand" name="Demand" tick={{ fill: '#94A3B8' }} />
                    <Tooltip cursor={{ strokeDasharray: '3 3' }}
                      contentStyle={{
                        backgroundColor: '#0E0B1E',
                        border: '1px solid rgba(255,255,255,0.06)',
                        borderRadius: '8px',
                      }}
                    />
                    <Scatter data={chartData} fill="#06B6D4" shape="circle" />
                  </ScatterChart>
                </ResponsiveContainer>
              </motion.div>
            )}

            {/* Model cards */}
            <motion.div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {models.map((model) => (
                <motion.div
                  key={model.id}
                  className="glass-card p-6 cursor-pointer"
                  whileHover={{ y: -4 }}
                  onClick={() => setSelectedModel(model === selectedModel ? null : model)}
                >
                  <div className="flex items-center gap-3 mb-4">
                    <Zap className={`w-6 h-6 ${model.price_elasticity < 0 ? 'text-neon' : 'text-cyber'}`} />
                    <div>
                      <h4 className="font-semibold text-brilliant-white">{model.product_id}</h4>
                      <p className="text-xs text-silver">{model.id}</p>
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-3 text-sm">
                    <div>
                      <p className="text-silver text-xs">Elasticity</p>
                      <p className={`font-bold ${model.price_elasticity < 0 ? 'text-neon' : 'text-cyber'}`}>
                        {model.price_elasticity.toFixed(3)}
                      </p>
                    </div>
                    <div>
                      <p className="text-silver text-xs">R² Score</p>
                      <p className="text-brilliant-white font-bold">{model.r2_score.toFixed(3)}</p>
                    </div>
                    <div>
                      <p className="text-silver text-xs">Data Points</p>
                      <p className="text-brilliant-white">{model.training_data_points}</p>
                    </div>
                    <div>
                      <p className="text-silver text-xs">Trained</p>
                      <p className="text-brilliant-white">{format(new Date(model.last_trained), 'MMM d, yyyy')}</p>
                    </div>
                  </div>
                  <div className="mt-4 pt-3 border-t border-white/[0.06]">
                    <span className={`text-xs px-2 py-1 rounded-full ${
                      model.price_elasticity < 0
                        ? 'bg-neon/20 text-neon'
                        : 'bg-cyber/20 text-cyber'
                    }`}>
                      {model.price_elasticity < 0 ? 'Elastic' : 'Inelastic'}
                    </span>
                  </div>
                </motion.div>
              ))}
            </motion.div>
          </motion.div>
        )}
      </motion.div>
    </div>
  )
}
