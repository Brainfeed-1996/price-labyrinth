import { motion } from 'framer-motion'
import { useState, useEffect } from 'react'
import { BarChart3 } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { comparisonsApi } from '../services/api'
import type { SimulationResult } from '../types'
import { formatPercent } from '../utils/format'

export const ScenarioComparison = () => {
  const [scenarios, setScenarios] = useState<SimulationResult[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadScenarios()
  }, [])

  const loadScenarios = async () => {
    try {
      const res = await comparisonsApi.list()
      const all = res.data.flatMap((c) => c.scenarios)
      setScenarios(all)
    } catch {}
    setLoading(false)
  }

  const chartData = scenarios.map((s) => ({
    name: s.scenario_id,
    lift: s.revenue_lift_pct,
    revenue: s.generated_revenue,
  }))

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
          <h1 className="text-3xl font-display font-bold text-brilliant-white mb-2">
            Scenario Comparison
          </h1>
          <p className="text-silver">Compare pricing scenarios and identify winners</p>
        </motion.div>

        {loading ? (
          <motion.div className="text-center py-12" variants={itemVariants}>
            <div className="animate-pulse text-silver">Loading scenarios...</div>
          </motion.div>
        ) : scenarios.length === 0 ? (
          <motion.div className="glass-card p-8 text-center" variants={itemVariants}>
            <BarChart3 className="w-12 h-12 text-silver mx-auto mb-4" />
            <p className="text-silver">No scenarios to compare yet.</p>
            <p className="text-silver/60 text-sm mt-2">
              Run simulations and comparisons to see results here.
            </p>
          </motion.div>
        ) : (
          <>
            {/* Bar Chart */}
            <motion.div className="glass-card p-6" variants={itemVariants}>
              <h3 className="text-lg font-semibold text-brilliant-white mb-6">
                Revenue Lift by Scenario
              </h3>
              <ResponsiveContainer width="100%" height={400}>
                <BarChart data={chartData} margin={{ top: 20, right: 30, left: 0, bottom: 5 }}>
                  <XAxis dataKey="name" tick={{ fill: '#94A3B8', fontSize: 12 }} axisLine={{ stroke: '#1e293b' }} />
                  <YAxis tick={{ fill: '#94A3B8', fontSize: 12 }} axisLine={{ stroke: '#1e293b' }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#0E0B1E',
                      border: '1px solid rgba(255,255,255,0.06)',
                      borderRadius: '12px',
                      boxShadow: '0 4px 12px rgba(0,0,0,0.4)',
                    }}
                    labelStyle={{ color: '#F8FAFC' }}
                    formatter={(value: number) => [`${value.toFixed(2)}%`, 'Revenue Lift']}
                  />
                  <Bar dataKey="lift" radius={[8, 8, 0, 0]}>
                    {chartData.map((_, index) => (
                      <Cell
                        key={`cell-${index}`}
                        fill={chartData[index].lift >= 0 ? '#06B6D4' : '#EC4899'}
                      />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </motion.div>

            {/* Scenario detail cards */}
            <motion.div className="grid grid-cols-1 lg:grid-cols-2 gap-6" variants={itemVariants}>
              {scenarios.map((s) => (
                <motion.div
                  key={s.scenario_id}
                  className="glass-card p-6"
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  whileHover={{ y: -4 }}
                >
                  <div className="flex items-center justify-between mb-4">
                    <h4 className="font-semibold text-brilliant-white">{s.scenario_id}</h4>
                    <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                      s.revenue_lift_pct >= 0
                        ? 'bg-neon/20 text-neon'
                        : 'bg-cyber/20 text-cyber'
                    }`}>
                      {formatPercent(s.revenue_lift_pct).text}
                    </span>
                  </div>
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <p className="text-silver">Generated Revenue</p>
                      <p className="text-brilliant-white font-bold">
                        ${s.generated_revenue.toLocaleString()}
                      </p>
                    </div>
                    <div>
                      <p className="text-silver">Revenue Lift</p>
                      <p className="text-brilliant-white font-bold">
                        {s.revenue_lift_pct.toFixed(2)}%
                      </p>
                    </div>
                    <div>
                      <p className="text-silver">Simulated Units</p>
                      <p className="text-brilliant-white font-bold">{s.simulated_units.toFixed(0)}</p>
                    </div>
                    <div>
                      <p className="text-silver">Confidence</p>
                      <p className="text-brilliant-white font-bold">
                        {(s.confidence_score * 100).toFixed(1)}%
                      </p>
                    </div>
                  </div>
                  <div className="mt-4 pt-4 border-t border-white/[0.06]">
                    <p className="text-xs text-silver">Rules Applied: {s.rules_applied.join(', ') || 'None'}</p>
                  </div>
                </motion.div>
              ))}
            </motion.div>
          </>
        )}
      </motion.div>
    </div>
  )
}
