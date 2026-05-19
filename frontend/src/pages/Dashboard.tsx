import { motion } from 'framer-motion'
import { useEffect, useState } from 'react'
import { Settings, FlaskConical, BarChart3, Zap } from 'lucide-react'
import { StatsCard } from '../components/StatsCard'
import { RevenueChart } from '../components/RevenueChart'
import { useRules } from '../hooks/useRules'
import { comparisonsApi, elasticityApi } from '../services/api'
import type { SimulationResult, ElasticityModel } from '../types'

const snowflakes = Array.from({ length: 20 }).map((_, i) => ({
  id: i,
  left: `${Math.random() * 100}%`,
  animationDelay: `${Math.random() * 5}s`,
  animationDuration: `${5 + Math.random() * 10}s`,
}))

export const Dashboard = () => {
  const { rules } = useRules()
  const [scenarios, setScenarios] = useState<SimulationResult[]>([])
  const [elasticityModels, setElasticityModels] = useState<ElasticityModel[]>([])

  useEffect(() => {
    comparisonsApi.list().then(res => {
      const allScenarios = res.data.flatMap(c => c.scenarios)
      setScenarios(allScenarios)
    }).catch(() => {})
    
    elasticityApi.list().then(res => {
      setElasticityModels(res.data)
    }).catch(() => {})
  }, [])

  const totalRules = rules.length
  const activeRules = rules.filter(r => r.enabled).length
  const avgRevenueLift = scenarios.length > 0
    ? scenarios.reduce((sum, s) => sum + s.revenue_lift_pct, 0) / scenarios.length
    : 0

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: { staggerChildren: 0.1 }
    }
  }

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: { opacity: 1, y: 0 }
  }

  return (
    <div className="min-h-screen bg-void relative">
      {/* Scanline overlay */}
      <div className="scanline-overlay" />
      
      {/* Snowflake animation */}
      {snowflakes.map(flake => (
        <div
          key={flake.id}
          className="snowflake"
          style={{
            left: flake.left,
            animationDelay: flake.animationDelay,
            animationDuration: flake.animationDuration,
          }}
        />
      ))}

      <motion.div
        className="p-8 space-y-8"
        variants={containerVariants}
        initial="hidden"
        animate="visible"
      >
        <motion.div variants={itemVariants}>
          <h1 className="text-3xl font-display font-bold text-brilliant-white mb-2">
            Pricing Command Center
          </h1>
          <p className="text-silver">Monitor your pricing performance and insights</p>
        </motion.div>

        <motion.div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6" variants={itemVariants}>
          <StatsCard
            title="Total Rules"
            value={totalRules.toString()}
            icon={<Settings className="w-6 h-6" />}
            trend={activeRules > 0 ? (activeRules / totalRules) * 100 : 0}
          />
          <StatsCard
            title="Active Scenarios"
            value={scenarios.length.toString()}
            icon={<FlaskConical className="w-6 h-6" />}
          />
          <StatsCard
            title="Avg Revenue Lift"
            value={`${avgRevenueLift.toFixed(1)}%`}
            icon={<BarChart3 className="w-6 h-6" />}
            trend={avgRevenueLift}
          />
          <StatsCard
            title="Elasticity Models"
            value={elasticityModels.length.toString()}
            icon={<Zap className="w-6 h-6" />}
          />
        </motion.div>

        {scenarios.length > 0 && (
          <motion.div variants={itemVariants}>
            <RevenueChart data={scenarios} />
          </motion.div>
        )}

        <motion.div className="glass-card" variants={itemVariants}>
          <h3 className="text-lg font-semibold text-brilliant-white mb-4">Recent Activity</h3>
          <div className="space-y-3">
            {rules.slice(0, 5).map((rule) => (
              <div key={rule.id} className="flex items-center justify-between p-3 rounded-lg bg-white/[0.03]">
                <div>
                  <p className="font-medium text-brilliant-white">{rule.name}</p>
                  <p className="text-sm text-silver">Priority: {rule.priority}</p>
                </div>
                <div className={`px-3 py-1 rounded-full text-xs ${rule.enabled ? 'bg-neon/20 text-neon' : 'bg-silver/20 text-silver'}`}>
                  {rule.enabled ? 'Active' : 'Disabled'}
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      </motion.div>
    </div>
  )
}